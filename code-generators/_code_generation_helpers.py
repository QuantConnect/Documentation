from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from json import dumps, loads
from os import environ
from re import findall, finditer
from time import time
from typing import List
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, available_timezones

WRITING_ALGORITHMS = '03 Writing Algorithms'
INDICATORS = f'{WRITING_ALGORITHMS}/28 Indicators/01 Supported Indicators'
API_REFERENCE = f'{WRITING_ALGORITHMS}/98 API Reference/'
MHDB = "https://raw.githubusercontent.com/QuantConnect/Lean/master/Data/market-hours/market-hours.json"
# The MHDB in the format that had no version, which LEAN reads if the file above doesn't exist
MHDB_V1 = "https://raw.githubusercontent.com/QuantConnect/Lean/master/Data/market-hours/market-hours-database.json"
SPDB = "https://raw.githubusercontent.com/QuantConnect/Lean/master/Data/symbol-properties/symbol-properties-database.csv"
KNOWN_MISSING_INDICATORS = ["ValueAtRisk"]

class MARKET_HOUR:
    INTRODUCTION = "introduction"
    PRE_MARKET = "pre-market-hours"
    REGULAR = "regular-trading-hours"
    POST_MARKET = "post-market-hours"
    HOLIDAY = "holidays"
    EARLY_CLOSE = "early-closes"
    LATE_OPEN = "late-opens"
    TIME_ZONE = "time-zone"
    
def get_all_indicators() -> list[str]:
    methods = get_type("QuantConnect.Algorithm.QCAlgorithm")["methods"]
    selected = set(x["method-return-type-short-name"] for x in methods
                if x["documentation-attributes"] and len(x["documentation-attributes"]) == 1 and x["documentation-attributes"][0]["tag"] == "Indicators" and x["method-return-type-full-name"].split('.')[0] != "System")
    return list(selected) + KNOWN_MISSING_INDICATORS

def get_text_content(url: str) -> str:
    return urlopen(url).read().decode('utf-8')

LEAN_CLI_README = 'https://raw.githubusercontent.com/QuantConnect/lean-cli/master/README.md'

def get_lean_cli_command_names() -> set:
    """Fetch the set of LEAN CLI command names from the repository README."""
    return set(get_lean_cli_commands().keys())

def get_lean_cli_commands() -> dict:
    """Fetch LEAN CLI commands and their descriptions from the repository README.
    Returns a dict mapping command name to its short description."""
    source = get_text_content(LEAN_CLI_README)
    commands = {}
    lines = source.split('\n')
    for i, line in enumerate(lines):
        if line.startswith('### '):
            name = line[5:-1]
            desc = lines[i + 2] if i + 2 < len(lines) else ''
            commands[name] = desc.rstrip('.')
    return commands

QC_API = 'https://www.quantconnect.com/api/v2'
SECTION_GROUPS = ('about', 'documentation', 'examples')

def get_api_credentials() -> tuple:
    """User id and API token from the environment."""
    user_id, api_token = environ.get('QUANTCONNECT_USER_ID'), environ.get('QUANTCONNECT_API_TOKEN')
    if not user_id or not api_token:
        raise RuntimeError('Set QUANTCONNECT_USER_ID and QUANTCONNECT_API_TOKEN. In Actions '
                           'they are empty on a pull request from a fork.')
    return str(user_id), api_token

def api_post(endpoint: str, payload: dict = None) -> dict:
    """POST to the QuantConnect API v2 and return the envelope. Raises on failure."""
    user_id, api_token = get_api_credentials()
    timestamp = str(int(time()))
    hashed_token = sha256(f'{api_token}:{timestamp}'.encode('utf-8')).hexdigest()
    auth = b64encode(f'{user_id}:{hashed_token}'.encode('utf-8')).decode('ascii')
    request = Request(f'{QC_API}{endpoint}', data=dumps(payload or {}).encode('utf-8'),
                      headers={'Authorization': f'Basic {auth}', 'Timestamp': timestamp,
                               'Content-Type': 'application/json'})
    body = loads(urlopen(request, timeout=120).read())
    if not body.get('success'):
        raise RuntimeError(f'{endpoint} failed: {body.get("errors")}')
    return body

def get_organization_id() -> str:
    """The organization id that market/sections/read requires on every call.

    Any organization the account belongs to works; it need not own the dataset. Omitting
    it fails with the unhelpful 'Organization not found. '.
    """
    if environ.get('QUANTCONNECT_ORGANIZATION_ID'):
        return environ['QUANTCONNECT_ORGANIZATION_ID']
    organizations = api_post('/organizations/list').get('organizations', [])
    if not organizations:
        raise RuntimeError('The account belongs to no organizations.')
    print(f'note: QUANTCONNECT_ORGANIZATION_ID unset, using {organizations[0]["id"]} '
          f'({organizations[0].get("name")})')
    return organizations[0]['id']

DATASET_DUMP = 'https://s3.amazonaws.com/cdn.quantconnect.com/web/docs/alternative-data-dump-v2024-01-02.json'

def get_public_dataset_slugs() -> set:
    """Which datasets are public, per the dump. Nothing in the API records this."""
    return {d['url'].rsplit('/', 1)[-1] for d in loads(get_text_content(DATASET_DUMP))}

def get_dataset_listings() -> List[dict]:
    """Every public dataset listing, with its page sections read live from the API.

    The dump says which datasets are public; the API says what each page holds, so edits
    to a listing reach the docs without waiting for a dump re-upload. Each record carries
    what the dataset generators use:

        {"name": ..., "vendorName": ..., "url": "/datasets/<slug>",
         "shortDescription": ..., "history": ..., "reach": ...,
         "about": [{"title": ..., "content": ...}, ...], "documentation": [...],
         "examples": [...]}

    Records keep the order of the API's list, which is the order of the /datasets page.

    Drift between the two sources is reported, not applied -- either direction needs a
    person to decide.
    """
    organization_id = get_organization_id()
    public = get_public_dataset_slugs()
    masters = {m['url']: m for m in api_post('/market/data/list')['list'] if not m.get('pending')}

    for slug in sorted(set(masters) - public):
        print(f'note: {slug} is a live listing but is not in the dump, so it gets no docs '
              f'page. Refresh the dump if it should be public.')
    for slug in sorted(public - set(masters)):
        print(f'note: {slug} is in the dump but no longer a listing; it has been retired.')

    def read(master):
        sections = api_post('/market/sections/read',
                            {'id': master['id'], 'organizationId': organization_id})['sections']
        listing = {'name': master.get('name'), 'vendorName': master.get('vendorName'),
                   'url': f'/datasets/{master.get("url")}',
                   'shortDescription': master.get('shortDescription'),
                   'history': master.get('history'), 'reach': master.get('reach')}
        for group in SECTION_GROUPS:
            # Sort by position: the generators index into `about` for the vendor landing
            # page, so reading order is load-bearing, not cosmetic.
            listing[group] = [{'title': s.get('title'), 'content': s.get('content')}
                              for s in sorted(sections.get(group) or [],
                                              key=lambda s: s.get('position') or 0)]
        return listing

    masters = [m for slug, m in masters.items() if slug in public]
    with ThreadPoolExecutor(8) as executor:
        return list(executor.map(read, masters))

def get_json_content(url: str) -> List:
    content = get_text_content(url) \
        .replace("null", "None").replace("true", "True").replace("false", "False")
    return eval(content)

_type_cache = {}

def get_type(_type: str, language: str = None) -> List:
    cache_key = (_type, language)
    if cache_key in _type_cache:
        return _type_cache[cache_key]
    url = f'https://www.quantconnect.com/services/inspector?type=T:{_type}'
    if language:
        url += f'&language={language}'
    result = get_json_content(url)
    _type_cache[cache_key] = result
    return result

def prefetch_types(type_language_pairs: list) -> None:
    """Fetch multiple types in parallel and cache the results."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    to_fetch = [(t, l) for t, l in type_language_pairs if (t, l) not in _type_cache]
    if not to_fetch:
        return
    def fetch(pair):
        _type, language = pair
        url = f'https://www.quantconnect.com/services/inspector?type=T:{_type}'
        if language:
            url += f'&language={language}'
        return pair, get_json_content(url)
    with ThreadPoolExecutor(max_workers=16) as executor:
        futures = {executor.submit(fetch, pair): pair for pair in to_fetch}
        for future in as_completed(futures):
            pair, result = future.result()
            _type_cache[pair] = result

def to_key(name: str) -> str:
    key = name
    if not key.isupper():
        key = '-'.join(findall('[a-zA-Z][^A-Z]*', name))
    return key.lower()

def _type_conversion(type, language):
    if language == "csharp":
        return type.replace('<', '&lt;').replace('>', '&gt;')

    type_replacement = {
        "IEnumerable<KeyValuePair": "Dict",
        "ConcurrentDictionary": "Dict",
        "IExtendedDictionary": "Dict",
        "IReadOnlyDict": "Dict",
        "IDictionary": "Dict",
        "ConcurrentQueue": "List",
        "IReadOnlyList": "List",
        "IEnumerable": "List",
        "ICollection": "List",
        "Nullable": "Optional",
        "Func": "Callable",
        "Array": "List",
        "KeyValuePair": "Dict",
        "DataDictionary": "Dict",
        "Dictionary": "Dict",
        "<": "[",
        ">": "]",
        "String": "str",
        "Decimal": "float",
        "Double": "float",
        "Single": "float",
        "Int8": "int",
        "Int16": "int",
        "Int32": "int",
        "Int64": "int",
        "Uint": "int",
        "Long": "int",
        "Short": "int",
        "Boolean": "bool",
        "DateTime": "datetime",
        "TimeSpan": "timedelta",
        "Void": "None",
    }

    for i, (t, py_t) in enumerate(type_replacement.items()):
        if t in type or t.lower() in type:
            type = type.replace(t, py_t).replace(t.lower(), py_t)
            if i == 0:
                type = type[:-1]
    
    return type

def extract_xml_content(xml_string, patterns):
    output = xml_string
    
    for pattern, replacement in patterns.items():
        for content in finditer(pattern, xml_string):
            output = output.replace(content.group(0), replacement % ((content.group(1).split('.')[-1].split('`')[0], ) * replacement.count("%s")))
    
    return output

def title_to_dash_linked_lower_case(title):
    if title.isupper():
        return title.lower()
    
    lower_case = ""
    for i, char in enumerate(title):
        if i > 0 and char.isupper():
            lower_case += "-"
        lower_case += char.lower()
    return lower_case

def generate_landing_page(start: int, stop: int, path: str, heading: str, content:str) -> None:
    landing = {
        'type' : 'landing',
        'heading' : heading,
        'subHeading' : '',
        'content' : content,
        'alsoLinks' : [],
        'featureShortDescription': {f'{n:02}': '' for n in range(start, stop)}
    }
    with open(f'{path}/00.json', 'w', encoding='utf-8') as fp:
        fp.write(dumps(landing, indent=4))


# LEAN's FutureOption mapping is omitted because the MHDB has no FutureOption entries
_OPTION_UNDERLYING_TYPES = {'option': 'equity', 'indexoption': 'index'}
_INDEX_OPTION_TO_INDEX = {'rutw': 'rut', 'spxw': 'spx', 'vixw': 'vix', 'ndxp': 'ndx', 'nqx': 'ndx'}

def _convert_time_zone(times: dict, source: str, target: str) -> dict:
    if source == target:
        return times
    result = {}
    for day, (_, time) in times.items():
        hours, minutes, seconds = map(int, time.split(':'))
        local = datetime(day.year, day.month, day.day) + timedelta(hours=hours, minutes=minutes, seconds=seconds)
        # fold=1 matches LEAN's lenient resolver, which takes the later offset for ambiguous times
        converted = local.replace(tzinfo=ZoneInfo(source), fold=1).astimezone(timezone.utc).astimezone(ZoneInfo(target))
        result[converted.date()] = (f'{converted.month}/{converted.day}/{converted.year}', converted.strftime('%H:%M:%S'))
    return result

_DAYS_OF_WEEK = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
_ONE_DAY = timedelta(days=1)
_TIME_ZONE_IDS = {}

def _lower_names(value):
    """Lower the names of a JSON value. LEAN doesn't read the names of the MHDB case sensitive,
    and when a name is defined more than once it uses the first definition."""
    if isinstance(value, dict):
        result = {}
        for name, item in value.items():
            result.setdefault(name.lower(), _lower_names(item))
        return result
    if isinstance(value, list):
        return [_lower_names(x) for x in value]
    return value

def _parse_date(text: str) -> date:
    """Parse a date of the MHDB, yyyyMMdd, which LEAN also reads with dashes."""
    return datetime.strptime(str(text).strip().replace('-', ''), '%Y%m%d').date()

def _parse_calendar(calendar: dict) -> dict:
    """Parse a calendar of the MHDB: its override level, its time zone and what it says of each of its dates, which is
    the name of its kind of day, its open and/or close time, or the segments of its session.

    A calendar holds the dates of each kind of day in 'days', and the dates with their own hours, grouped by them, in 'hours'.
    As in LEAN, a kind of day that is defined more than once has the dates of all its definitions, and the first definition
    of a date is the one used. A calendar can set 'noticeDays', which is how many days before its last date LEAN starts to log
    that it ends: 0 is never, for dates that are not known ahead of time, like the ones a market closed because of an outage,
    and a negative number is that many days after its last date. It is parsed like the rest."""
    properties = {}
    for name, value in calendar.items():
        properties.setdefault(name.lower(), value)

    days = {}
    for kind, dates in (properties.get('days') or {}).items():
        for text in dates:
            days.setdefault(_parse_date(text), kind.lower())
    for hours in properties.get('hours') or []:
        hours = _lower_names(hours)
        value = hours['session'] if 'session' in hours else {name: hours[name] for name in ('open', 'close') if name in hours}
        for text in hours.get('dates') or []:
            days.setdefault(_parse_date(text), value)
    return {
        'overrideLevel': properties.get('overridelevel', 0),
        'timeZone': _get_time_zone_id(properties['timezone']) if properties.get('timezone') else None,
        'days': days}

def _get_time_zone_id(name: str) -> str:
    """Get the id of a time zone of the MHDB, which LEAN doesn't read case sensitive."""
    if not _TIME_ZONE_IDS:
        _TIME_ZONE_IDS.update({x.lower(): x for x in available_timezones()})
    name = name.strip()
    # Fixed offsets, like UTC-05, are not in the list of ids
    return _TIME_ZONE_IDS.get(name.lower(), name.upper() if name.lower().startswith('utc') else name)

def _parse_time(text: str) -> timedelta:
    """Parse a time of the MHDB, [-][d.]hh:mm:ss: an offset from midnight, which can be negative or above a day."""
    sign = -1 if text.startswith('-') else 1
    *days, hours, minutes, seconds = map(int, text.lstrip('-').replace('.', ':').split(':'))
    return sign * timedelta(days=sum(days), hours=hours, minutes=minutes, seconds=seconds)

def _format_time(time: timedelta) -> str:
    """Format a time of day as the MHDB does, where the end of the day is 1.00:00:00."""
    if time == _ONE_DAY:
        return '1.00:00:00'
    seconds = int(time.total_seconds())
    return f'{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}'

def _parse_session(segments: list) -> list:
    return [(_parse_time(x['start']), _parse_time(x['end']), x['state'].lower()) for x in segments]

def _parse_schedule(schedule: dict) -> dict:
    """Split an item of a schedule into the date it starts, the session of each day of the week and the session of each kind of day."""
    result = {'from': date.min, 'sessions': {}, 'kinds': {}}
    for name, value in schedule.items():
        if name == 'from':
            result['from'] = _parse_date(value)
            continue
        days = name.split('-')
        if len(days) > 2 or any(x not in _DAYS_OF_WEEK for x in days):
            result['kinds'][name] = _parse_session(value)
            continue
        # A day of the week, or an inclusive range of them like 'monday-friday'. As in LEAN, the first session of a day is used
        first, last = _DAYS_OF_WEEK.index(days[0]), _DAYS_OF_WEEK.index(days[-1])
        for i in range((last - first) % 7 + 1):
            result['sessions'].setdefault((first + i) % 7, _parse_session(value))
    return result

def _get_hours_by_day(sessions: dict) -> dict:
    """Get the segments of each day of the week from midnight to midnight. A session belongs to one day
    but it can start the evening before or end after midnight, so its segments are split by day."""
    hours = {}
    for day, session in sessions.items():
        for start, end, state in session:
            shift = start // _ONE_DAY
            while shift * _ONE_DAY < end:
                midnight = shift * _ONE_DAY
                hours.setdefault((day + shift) % 7, []).append((max(start - midnight, timedelta()), min(end - midnight, _ONE_DAY), state))
                shift += 1
    return {
        _DAYS_OF_WEEK[day]: [{'start': _format_time(start), 'end': _format_time(end), 'state': state} for start, end, state in sorted(hours[day])]
        for day in sorted(hours)}

def _get_market_open(session: list) -> timedelta:
    """Get the start of the regular hours of a session, or of the session if it has no regular hours."""
    return next((start for start, _, state in session if state == 'market'), session[0][0])

def _get_market_close(session: list) -> timedelta:
    """Get the end of the regular hours of a session, or of the session if it has no regular hours."""
    return next((end for _, end, state in reversed(session) if state == 'market'), session[-1][1])

# The names of the security types of LEAN, as the keys of its entries have them
_SECURITY_TYPES = {x.lower(): x for x in [
    'Base', 'Equity', 'Option', 'Commodity', 'Forex', 'Future', 'Cfd', 'Crypto', 'FutureOption', 'Index', 'IndexOption', 'CryptoFuture']}

def _get_entry_key(security_type: str, market: str, ticker: str) -> str:
    """Get the key LEAN gives the entry of a ticker, like 'Future-cme-ES', which is the one the pages use.
    The names of the MHDB are not case sensitive and the file has them in lower case."""
    # '*' is every ticker of the market without an entry of its own, which LEAN keys as '[*]' and reads both ways
    if ticker.strip() == '*':
        ticker = '[*]'
    return f'{_SECURITY_TYPES.get(security_type.lower(), security_type)}-{market.lower()}-{ticker.upper()}'

def resolve_market_hours(database: dict, today: date = None) -> dict:
    """Resolve what the market hours pages show of each entry of the MHDB: its exchange time zone, the segments
    of each day of the week, and its holidays, early closes and late opens in its exchange time zone.

    The result is keyed by the key LEAN gives the entry of each ticker, like 'Future-cme-ES'.

    The entries are grouped by security type. An entry is for a market and one or more of its tickers, where '*',
    or '[*]', stands for every ticker without an entry of its own, and it names its schedule and its calendars, which it
    shares with other entries. An entry that is 'delisted' is kept for the history of its tickers, which no longer
    trade, and is resolved like the rest. A schedule is a list where each
    item holds the session of each day of the week and kind of day, and applies from its 'from' date on. A calendar
    holds the dates of each kind of day, 'closed' or the name of a kind of day whose session the schedule defines,
    and the dates that have their own hours: an open and/or close time, or the segments of the session.
    The pages show the schedule that applies today."""
    today = today or date.today()
    # LEAN doesn't read names case sensitive: the ones of the properties, calendars, kinds of day, days of the week and time zones
    database = {name.lower(): value for name, value in database.items()}
    calendars, parsed_calendars = {}, {}
    for name, calendar in database['calendars'].items():
        # As in LEAN, the first definition of a calendar is used
        calendars.setdefault(name.lower(), calendar)

    def get_calendar(name):
        # Entries share their calendars
        name = name.lower()
        if name not in parsed_calendars:
            parsed_calendars[name] = _parse_calendar(calendars[name])
        return parsed_calendars[name]

    named_schedules, parsed_schedules = {}, {}
    for name, schedule in database['schedules'].items():
        # As in LEAN, the first definition of a schedule is used
        named_schedules.setdefault(name.lower(), schedule)

    def get_schedules(name):
        # Entries share their schedules
        name = name.lower()
        if name not in parsed_schedules:
            # As in LEAN, the first item of a schedule that starts on a date is used
            by_start_date = {}
            for item in map(_parse_schedule, _lower_names(named_schedules[name])):
                by_start_date.setdefault(item['from'], item)
            parsed_schedules[name] = [by_start_date[x] for x in sorted(by_start_date)]
        return parsed_schedules[name]

    resolved = {}
    entries = [(security_type, _lower_names(entry)) for security_type, group in database['entries'].items() for entry in group]
    for security_type, entry in entries:
        # As in LEAN, the first definition of a ticker is used
        keys = [_get_entry_key(security_type, entry['market'], ticker) for ticker in entry['tickers']]
        keys = [key for key in dict.fromkeys(keys) if key not in resolved]
        if not keys:
            continue
        time_zone = _get_time_zone_id(entry['exchangetimezone'])
        schedules = get_schedules(entry['schedule'])

        def get_schedule(day):
            # As in LEAN, the first item of the schedule also applies before its start date
            return next((x for x in reversed(schedules[1:]) if x['from'] <= day), schedules[0])

        def to_local(day, time, source_time_zone):
            # A time is an offset from the date's midnight in the source time zone
            local = datetime(day.year, day.month, day.day) + time
            if source_time_zone != time_zone:
                # fold=1 matches LEAN's lenient resolver, which takes the later offset for ambiguous times
                local = local.replace(tzinfo=ZoneInfo(source_time_zone), fold=1).astimezone(timezone.utc).astimezone(ZoneInfo(time_zone))
            return local.replace(tzinfo=None)

        def add(times, local):
            times[f'{local.month}/{local.day}/{local.year}'] = local.strftime('%H:%M:%S')

        # For a date in more than one calendar the one with the highest override level is used, whatever the order the entry lists them in,
        # where 'regular' means it's a normal day. As in LEAN, the first calendar of the entry is used among the ones of a level
        days, levels = {}, {}
        entry_calendars = [get_calendar(name) for name in entry.get('calendars', [])]
        for calendar in sorted(entry_calendars, key=lambda x: x['overrideLevel']):
            level = calendar['overrideLevel']
            for day, value in calendar['days'].items():
                if levels.get(day) != level:
                    days[day], levels[day] = (value, calendar['timeZone']), level

        holidays, early_closes, late_opens = [], {}, {}
        for day, (value, calendar_time_zone) in sorted(days.items()):
            if isinstance(value, dict):
                # The session of the day of the week, closing earlier and/or opening later
                if 'close' in value:
                    add(early_closes, to_local(day, _parse_time(value['close']), calendar_time_zone))
                if 'open' in value:
                    add(late_opens, to_local(day, _parse_time(value['open']), calendar_time_zone))
                continue
            if isinstance(value, str) and value.lower() == 'regular':
                continue

            # The date has its own session: none, the one of a kind of day, or the segments the calendar gives
            schedule = get_schedule(day)
            if isinstance(value, list):
                session, session_time_zone = _parse_session(value), calendar_time_zone
            else:
                session, session_time_zone = schedule['kinds'].get(value.lower(), []), time_zone
            if not session:
                holidays.append(f'{day.month}/{day.day}/{day.year}')
                continue

            # It's an early close or a late open if its regular hours end before or start after the ones of the day of the week
            regular = schedule['sessions'].get((day.weekday() + 1) % 7)
            if regular:
                market_close = to_local(day, _get_market_close(session), session_time_zone)
                if market_close < to_local(day, _get_market_close(regular), time_zone):
                    add(early_closes, market_close)
                market_open = to_local(day, _get_market_open(session), session_time_zone)
                if market_open > to_local(day, _get_market_open(regular), time_zone):
                    add(late_opens, market_open)

        for key in keys:
            # The tickers of an entry show the same
            resolved[key] = {
                'exchangeTimeZone': time_zone,
                **_get_hours_by_day(get_schedule(today)['sessions']),
                'holidays': list(holidays), 'earlyCloses': dict(early_closes), 'lateOpens': dict(late_opens)}
    return resolved

def get_market_hours() -> dict:
    """Fetch the MHDB and resolve what the market hours pages show of each of its entries."""
    try:
        # The file holds the MHDB once per version of its format, keyed by the version number
        versions = loads(get_text_content(MHDB))
        database = next((value for name, value in versions.items() if name.strip().isdigit() and int(name) == 2), None)
        if database is None:
            raise ValueError(f"The MHDB file holds the versions {', '.join(versions)} of its format, this generator reads version 2")
        return resolve_market_hours(database)
    except HTTPError as error:
        if error.code != 404:
            raise

    # LEAN's master branch only has the MHDB in the format that had no versions
    entries = get_json_content(MHDB_V1)["entries"]
    exceptions = resolve_market_hours_exceptions(entries)
    resolved = {}
    for key, entry in entries.items():
        resolved[key] = {'exchangeTimeZone': entry.get('exchangeTimeZone', '')}
        for day in _DAYS_OF_WEEK:
            if day in entry and entry[day]:
                resolved[key][day] = entry[day]
        for field, value in exceptions[key].items():
            if value or field in entry:
                resolved[key][field] = value
    return resolved

def resolve_market_hours_exceptions(entries: dict) -> dict:
    """Resolve each MHDB entry's holidays, earlyCloses and lateOpens with the inheritance rules of
    LEAN's MarketHoursDatabaseJsonConverter, in the entry's exchange time zone."""
    def parse(text):
        return datetime.strptime(text, '%m/%d/%Y').date()

    keys = [(key, *key.lower().split('-')) for key in entries]
    # LEAN also sorts wildcards first, but its keys never hold a null symbol, so only this sort applies
    keys.sort(key=lambda x: x[1] in _OPTION_UNDERLYING_TYPES)

    resolved = {}
    for key, security_type, market, symbol in keys:
        entry = entries[key]
        time_zone = entry['exchangeTimeZone']
        holidays = {parse(x): x for x in entry.get('holidays', [])}
        early_closes = {parse(k): (k, v) for k, v in entry.get('earlyCloses', {}).items()}
        late_opens = {parse(k): (k, v) for k, v in entry.get('lateOpens', {}).items()}

        underlying = None
        if security_type in _OPTION_UNDERLYING_TYPES:
            underlying_type = _OPTION_UNDERLYING_TYPES[security_type]
            underlying_symbol = _INDEX_OPTION_TO_INDEX.get(symbol, symbol) if security_type == 'indexoption' else symbol
            underlying = resolved.get((underlying_type, market, underlying_symbol))                 or resolved.get((underlying_type, market, '[*]'))
        if underlying:
            holidays = holidays or dict(underlying['holidays'])
            early_closes = early_closes or _convert_time_zone(underlying['earlyCloses'], underlying['timeZone'], time_zone)
            late_opens = late_opens or _convert_time_zone(underlying['lateOpens'], underlying['timeZone'], time_zone)

        # Only wildcards processed earlier in file order are found, as in LEAN
        common = resolved.get((security_type, market, '[*]'))
        if common and not entry.get('ignoreMarketWideCalendar'):
            for day, text in common['holidays'].items():
                # LEAN makes these bank holidays, which the pages don't show
                if day not in early_closes and day not in late_opens:
                    holidays.setdefault(day, text)
            if common['earlyCloses']:
                early_closes = {**_convert_time_zone(common['earlyCloses'], common['timeZone'], time_zone), **early_closes}
            if common['lateOpens']:
                late_opens = {**_convert_time_zone(common['lateOpens'], common['timeZone'], time_zone), **late_opens}

        resolved[(security_type, market, symbol)] = {
            'key': key, 'timeZone': time_zone,
            'holidays': holidays, 'earlyCloses': early_closes, 'lateOpens': late_opens}

    return {
        x['key']: {
            'holidays': list(x['holidays'].values()),
            'earlyCloses': dict(x['earlyCloses'].values()),
            'lateOpens': dict(x['lateOpens'].values()),
        } for x in resolved.values()}
