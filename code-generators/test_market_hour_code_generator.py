"""Tests for the market hours resolution used by market-hour-code-generator.py.

Usage:
    python -m unittest discover -s code-generators -p "test_market_hour*.py"
"""

import io
import unittest
from datetime import date
from json import dumps
from unittest import mock
from urllib.error import HTTPError

from _code_generation_helpers import MHDB, MHDB_V1, get_market_hours, resolve_market_hours, resolve_market_hours_exceptions


def entry(time_zone, holidays=None, early_closes=None, late_opens=None):
    return {
        'exchangeTimeZone': time_zone,
        'holidays': holidays or [],
        'earlyCloses': early_closes or {},
        'lateOpens': late_opens or {},
    }


class ResolveMarketHoursExceptionsTests(unittest.TestCase):
    def test_named_entry_inherits_wildcard_in_its_time_zone(self):
        # Regresses #2894: Index-usa-NDX showed no early closes.
        resolved = resolve_market_hours_exceptions({
            'Index-usa-[*]': entry('America/Chicago', ['11/27/2025'], {'11/28/2025': '12:00:00'}, {'12/26/2025': '8:15:00'}),
            'Index-usa-NDX': entry('America/New_York'),
        })
        self.assertEqual(resolved['Index-usa-NDX'], {
            'holidays': ['11/27/2025'],
            'earlyCloses': {'11/28/2025': '13:00:00'},
            'lateOpens': {'12/26/2025': '09:15:00'},
        })
        self.assertEqual(resolved['Index-usa-[*]']['earlyCloses'], {'11/28/2025': '12:00:00'})

    def test_named_entry_overrides_wildcard(self):
        resolved = resolve_market_hours_exceptions({
            'Future-cme-[*]': entry('America/Chicago', ['1/20/2025', '12/25/2025'], {'11/28/2025': '12:00:00', '12/24/2025': '12:00:00'}),
            'Future-cme-ES': entry('America/Chicago', ['7/4/2025'], {'1/20/2025': '12:00:00', '11/28/2025': '12:15:00'}),
        })
        es = resolved['Future-cme-ES']
        # A wildcard holiday the entry trades on becomes a bank holiday, which the pages don't show
        self.assertCountEqual(es['holidays'], ['7/4/2025', '12/25/2025'])
        self.assertEqual(es['earlyCloses'], {'1/20/2025': '12:00:00', '11/28/2025': '12:15:00', '12/24/2025': '12:00:00'})

    def test_named_entry_can_ignore_wildcard(self):
        wildcard = entry('America/New_York', ['11/27/2025'], {'11/28/2025': '13:00:00'}, {'12/26/2025': '10:00:00'})
        ibde40 = entry('UTC', ['12/25/2025'])
        ibde40['ignoreMarketWideCalendar'] = True
        resolved = resolve_market_hours_exceptions({
            'Cfd-interactivebrokers-[*]': wildcard,
            'Cfd-interactivebrokers-IBDE40': ibde40,
        })
        self.assertEqual(resolved['Cfd-interactivebrokers-IBDE40'], {
            'holidays': ['12/25/2025'],
            'earlyCloses': {},
            'lateOpens': {},
        })

    def test_option_inherits_underlying_in_its_time_zone(self):
        # Options are listed first to check they resolve after their underlying.
        resolved = resolve_market_hours_exceptions({
            'IndexOption-usa-[*]': entry('America/Chicago'),
            'IndexOption-usa-NDXP': entry('America/Chicago'),
            'Option-usa-[*]': entry('America/Chicago'),
            'Equity-usa-[*]': entry('America/New_York', ['12/25/2025'], {'12/24/2025': '13:00:00'}),
            'Index-usa-[*]': entry('America/New_York'),
            'Index-usa-NDX': entry('America/New_York', ['11/27/2025'], {'11/28/2025': '13:00:00'}),
        })
        self.assertEqual(resolved['IndexOption-usa-NDXP'], {
            'holidays': ['11/27/2025'],
            'earlyCloses': {'11/28/2025': '12:00:00'},
            'lateOpens': {},
        })
        self.assertEqual(resolved['Option-usa-[*]'], {
            'holidays': ['12/25/2025'],
            'earlyCloses': {'12/24/2025': '12:00:00'},
            'lateOpens': {},
        })

    def test_wildcard_listed_after_named_entry_is_not_inherited(self):
        # Matches LEAN, which resolves non-option entries in file order.
        resolved = resolve_market_hours_exceptions({
            'Index-eurex-DAX': entry('Europe/Berlin'),
            'Index-eurex-[*]': entry('Europe/Berlin', ['12/25/2025']),
        })
        self.assertEqual(resolved['Index-eurex-DAX']['holidays'], [])


def segment(start, end, state='market'):
    return {'start': start, 'end': end, 'state': state}


EQUITY_DATABASE = {
    'calendars': {
        'equity-usa': {'days': {'closed': ['2026-11-26', '2026-12-25'], 'earlyclose': ['2026-11-27', '2026-12-24']}},
    },
    'schedules': {
        'equity-usa': [
            {
                'monday-friday': [segment('04:00:00', '09:30:00', 'premarket'), segment('09:30:00', '16:00:00'), segment('16:00:00', '20:00:00', 'postmarket')],
                'earlyclose': [segment('04:00:00', '09:30:00', 'premarket'), segment('09:30:00', '13:00:00')],
            },
            {
                'from': '2026-12-07',
                'monday-friday': [segment('-03:00:00', '04:00:00', 'overnight'), segment('04:00:00', '09:30:00', 'premarket'),
                                  segment('09:30:00', '16:00:00'), segment('16:00:00', '20:00:00', 'postmarket')],
                'earlyclose': [segment('-03:00:00', '04:00:00', 'overnight'), segment('04:00:00', '09:30:00', 'premarket'),
                               segment('09:30:00', '13:00:00'), segment('13:00:00', '17:00:00', 'postmarket')],
            },
        ],
    },
    'entries': {
        'equity': [{
            'market': 'usa',
            'tickers': ['[*]'],
            'dataTimeZone': 'America/New_York',
            'exchangeTimeZone': 'America/New_York',
            'calendars': ['equity-usa'],
            'schedule': 'equity-usa',
        }],
    },
}


class ResolveMarketHoursTests(unittest.TestCase):
    def test_shows_the_schedule_that_applies_today(self):
        resolved = resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 6))['Equity-usa-[*]']
        self.assertNotIn('sunday', resolved)
        self.assertNotIn('saturday', resolved)
        for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
            self.assertEqual(resolved[day], [
                segment('04:00:00', '09:30:00', 'premarket'), segment('09:30:00', '16:00:00'), segment('16:00:00', '20:00:00', 'postmarket')])

    def test_session_that_starts_the_evening_before_is_split_at_midnight(self):
        resolved = resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7))['Equity-usa-[*]']
        day_hours = [segment('00:00:00', '04:00:00', 'overnight'), segment('04:00:00', '09:30:00', 'premarket'),
                     segment('09:30:00', '16:00:00'), segment('16:00:00', '20:00:00', 'postmarket')]
        evening = segment('21:00:00', '1.00:00:00', 'overnight')
        self.assertEqual(resolved['sunday'], [evening])
        for day in ['monday', 'tuesday', 'wednesday', 'thursday']:
            self.assertEqual(resolved[day], day_hours + [evening])
        self.assertEqual(resolved['friday'], day_hours)
        self.assertNotIn('saturday', resolved)
        self.assertEqual(list(resolved)[:7], ['exchangeTimeZone', 'sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday'])

    def test_kind_of_day_with_shorter_regular_hours_is_an_early_close(self):
        for today in [date(2026, 12, 6), date(2026, 12, 7)]:
            resolved = resolve_market_hours(EQUITY_DATABASE, today)['Equity-usa-[*]']
            self.assertEqual(resolved['exchangeTimeZone'], 'America/New_York')
            self.assertEqual(resolved['holidays'], ['11/26/2026', '12/25/2026'])
            self.assertEqual(resolved['earlyCloses'], {'11/27/2026': '13:00:00', '12/24/2026': '13:00:00'})
            self.assertEqual(resolved['lateOpens'], {})

    def test_calendar_times_are_converted_to_the_time_zone_of_the_entry(self):
        resolved = resolve_market_hours({
            'calendars': {
                'chicago': {'timeZone': 'America/Chicago', 'hours': [
                    {'close': '12:00:00', 'dates': ['2025-11-28']}, {'open': '08:15:00', 'dates': ['2025-12-26']},
                    {'open': '23:30:00', 'close': '23:45:00', 'dates': ['2025-12-31']}]},
            },
            # The times of a schedule are the ones of the time zone of each entry that names it
            'schedules': {'always-open': [{'sunday-saturday': [segment('00:00:00', '1.00:00:00')]}]},
            'entries': {'index': [
                {'market': 'usa', 'tickers': ['[*]'], 'exchangeTimeZone': 'America/Chicago', 'calendars': ['chicago'], 'schedule': 'always-open'},
                {'market': 'usa', 'tickers': ['ndx'], 'exchangeTimeZone': 'America/New_York', 'calendars': ['chicago'], 'schedule': 'always-open'},
            ]},
        }, date(2025, 1, 1))
        self.assertEqual(resolved['Index-usa-[*]']['earlyCloses'], {'11/28/2025': '12:00:00', '12/31/2025': '23:45:00'})
        self.assertEqual(resolved['Index-usa-[*]']['lateOpens'], {'12/26/2025': '08:15:00', '12/31/2025': '23:30:00'})
        self.assertEqual(resolved['Index-usa-NDX']['earlyCloses'], {'11/28/2025': '13:00:00', '1/1/2026': '00:45:00'})
        self.assertEqual(resolved['Index-usa-NDX']['lateOpens'], {'12/26/2025': '09:15:00', '1/1/2026': '00:30:00'})

    def test_reads_dates_with_and_without_dashes(self):
        database = {
            'calendars': {'equity-usa': {'days': {'closed': ['20261126', '2026-12-25'], 'earlyclose': ['2026-11-27', '20261224']}}},
            'schedules': {'equity-usa': [EQUITY_DATABASE['schedules']['equity-usa'][0], {**EQUITY_DATABASE['schedules']['equity-usa'][1], 'from': '20261207'}]},
            'entries': EQUITY_DATABASE['entries'],
        }
        for today in [date(2026, 12, 6), date(2026, 12, 7)]:
            self.assertEqual(resolve_market_hours(database, today), resolve_market_hours(EQUITY_DATABASE, today))

    def test_names_are_not_case_sensitive(self):
        # LEAN reads the names of properties, calendars, schedules, security types, markets, tickers, kinds of day, days of the week,
        # time zones and states in any case
        def change_case(value, change):
            if isinstance(value, dict):
                return {change(name): change_case(item, change) for name, item in value.items()}
            if isinstance(value, list):
                return [change_case(x, change) for x in value]
            return change(value) if isinstance(value, str) else value

        expected = resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7))['Equity-usa-[*]']
        for change in [str.upper, str.lower]:
            resolved = resolve_market_hours(change_case(EQUITY_DATABASE, change), date(2026, 12, 7))
            # The keys are the ones of LEAN whatever the case of the file
            self.assertEqual(list(resolved), ['Equity-usa-[*]'])
            self.assertEqual(resolved['Equity-usa-[*]'], expected)

    def test_keys_are_the_ones_of_lean(self):
        # The file has the names in lower case and the pages use the keys of LEAN
        entry = {'exchangeTimeZone': 'UTC', 'schedule': 'always-open'}
        resolved = resolve_market_hours({
            'calendars': {},
            'schedules': {'always-open': [{'sunday-saturday': [segment('00:00:00', '1.00:00:00')]}]},
            'entries': {
                'equity': [{'market': 'usa', 'tickers': ['[*]'], **entry}],
                'indexoption': [{'market': 'usa', 'tickers': ['spxw'], **entry}],
                'cryptofuture': [{'market': 'binance', 'tickers': ['[*]'], **entry}],
                'Future': [{'market': 'CME', 'tickers': ['es'], **entry}],
            },
        }, date(2025, 1, 1))
        self.assertEqual(list(resolved), ['Equity-usa-[*]', 'IndexOption-usa-SPXW', 'CryptoFuture-binance-[*]', 'Future-cme-ES'])

    def test_entry_can_be_for_many_tickers(self):
        # The tickers of a market that are defined the same way are written as one entry, the wildcard too
        database = {**EQUITY_DATABASE, 'entries': {'equity': [
            {**EQUITY_DATABASE['entries']['equity'][0], 'tickers': ['[*]', 'spy', 'aapl']},
            {'market': 'india', 'tickers': ['reliance', 'tcs'], 'exchangeTimeZone': 'Asia/Kolkata', 'schedule': 'equity-usa'},
        ]}}
        resolved = resolve_market_hours(database, date(2026, 12, 7))
        self.assertEqual(list(resolved), ['Equity-usa-[*]', 'Equity-usa-SPY', 'Equity-usa-AAPL', 'Equity-india-RELIANCE', 'Equity-india-TCS'])
        expected = resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7))['Equity-usa-[*]']
        for key in ['Equity-usa-[*]', 'Equity-usa-SPY', 'Equity-usa-AAPL']:
            self.assertEqual(resolved[key], expected)
        self.assertEqual(resolved['Equity-india-TCS'], resolved['Equity-india-RELIANCE'])
        self.assertEqual(resolved['Equity-india-TCS']['exchangeTimeZone'], 'Asia/Kolkata')
        self.assertEqual(resolved['Equity-india-TCS']['holidays'], [])
        # Each ticker has its own copy
        resolved['Equity-usa-SPY']['holidays'].append('1/1/2027')
        self.assertEqual(resolved['Equity-usa-AAPL'], expected)

    def test_wildcard_ticker_can_be_written_without_brackets(self):
        database = {**EQUITY_DATABASE, 'entries': {'equity': [{**EQUITY_DATABASE['entries']['equity'][0], 'tickers': ['*']}]}}
        self.assertEqual(resolve_market_hours(database, date(2026, 12, 7)), resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7)))

    def test_calendar_with_its_own_notice_is_used_like_the_rest(self):
        # It's when LEAN starts to log that the calendar ends: 0 is never, a negative number is days after its last date
        for notice_days in (0, 20, -303):
            calendars = {'equity-usa': {**EQUITY_DATABASE['calendars']['equity-usa'], 'noticeDays': notice_days}}
            database = {**EQUITY_DATABASE, 'calendars': calendars}
            self.assertEqual(resolve_market_hours(database, date(2026, 12, 7)), resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7)))

    def test_delisted_entry_is_resolved_like_the_rest(self):
        # The tickers of a delisted entry no longer trade, it is kept for their history
        database = {**EQUITY_DATABASE, 'entries': {'equity': [{**EQUITY_DATABASE['entries']['equity'][0], 'delisted': True}]}}
        self.assertEqual(resolve_market_hours(database, date(2026, 12, 7)), resolve_market_hours(EQUITY_DATABASE, date(2026, 12, 7)))

    def test_first_definition_is_used_when_a_name_is_defined_more_than_once(self):
        resolved = resolve_market_hours({
            'calendars': {
                'future-cme': {'days': {'closed': ['2025-12-25']}},
                'FUTURE-CME': {'days': {'closed': ['2025-12-26']}},
            },
            'schedules': {
                'future-cme': [
                    {'monday-friday': [segment('08:30:00', '15:00:00')], 'Friday': [segment('10:00:00', '11:00:00')]},
                    {'monday-friday': [segment('09:00:00', '10:00:00')]},
                ],
                'FUTURE-CME': [{'monday': [segment('01:00:00', '02:00:00')]}],
            },
            'entries': {
                'future': [{'market': 'cme', 'tickers': ['es', 'ES'], 'exchangeTimeZone': 'America/Chicago', 'calendars': ['future-CME'], 'schedule': 'future-CME'}],
                'Future': [{'market': 'CME', 'tickers': ['Es', 'nq'], 'exchangeTimeZone': 'UTC', 'schedule': 'FUTURE-CME'}],
            },
        }, date(2025, 1, 1))
        # The ticker that is defined twice has its first definition
        self.assertEqual(list(resolved), ['Future-cme-ES', 'Future-cme-NQ'])
        self.assertEqual(resolved['Future-cme-NQ']['exchangeTimeZone'], 'UTC')
        self.assertEqual(resolved['Future-cme-ES']['exchangeTimeZone'], 'America/Chicago')
        self.assertEqual(resolved['Future-cme-ES']['holidays'], ['12/25/2025'])
        self.assertEqual(resolved['Future-cme-ES']['friday'], [segment('08:30:00', '15:00:00')])

    def test_first_definition_of_a_date_of_a_calendar_is_used(self):
        # As in LEAN, where it's logged as an error. The kinds of day come before the dates with their own hours
        resolved = resolve_market_hours({
            'calendars': {'future-cme': {
                'timeZone': 'America/Chicago',
                'days': {'closed': ['2025-12-25', '2025-12-26'], 'CLOSED': ['2026-01-01'], 'regular': ['2025-12-26']},
                'hours': [{'close': '12:00:00', 'dates': ['2025-12-24', '2025-12-25']}, {'close': '13:00:00', 'dates': ['20251224']}]}},
            'schedules': {'future-cme': [{'monday-friday': [segment('08:30:00', '15:00:00')]}]},
            'entries': {'future': [{'market': 'cme', 'tickers': ['es'], 'exchangeTimeZone': 'America/Chicago', 'calendars': ['future-cme'], 'schedule': 'future-cme'}]},
        }, date(2025, 1, 1))
        # A kind of day that is defined more than once has the dates of all its definitions
        self.assertEqual(resolved['Future-cme-ES']['holidays'], ['12/25/2025', '12/26/2025', '1/1/2026'])
        self.assertEqual(resolved['Future-cme-ES']['earlyCloses'], {'12/24/2025': '12:00:00'})

    def test_fixed_offset_time_zone(self):
        resolved = resolve_market_hours({
            'calendars': {'cfd-fxcm': {'timeZone': 'utc-05', 'hours': [{'close': '13:00:00', 'dates': ['2025-12-24']}]}},
            'schedules': {'cfd-fxcm': [{'monday-friday': [segment('00:00:00', '1.00:00:00')]}]},
            'entries': {'cfd': [{'market': 'fxcm', 'tickers': ['[*]'], 'exchangeTimeZone': 'UTC-05', 'calendars': ['cfd-fxcm'], 'schedule': 'cfd-fxcm'}]},
        }, date(2025, 1, 1))
        self.assertEqual(resolved['Cfd-fxcm-[*]']['exchangeTimeZone'], 'UTC-05')
        self.assertEqual(resolved['Cfd-fxcm-[*]']['earlyCloses'], {'12/24/2025': '13:00:00'})

    def _resolve_calendars(self, override_level, entry_calendars):
        # The calendar of the market and the one of the product, which says something else about two of its dates
        product = {'timeZone': 'America/Chicago', 'days': {'regular': ['2025-07-04']}, 'hours': [{'close': '12:00:00', 'dates': ['2025-01-20']}]}
        if override_level:
            product['overrideLevel'] = override_level
        return resolve_market_hours({
            'calendars': {
                'future-cme': {'days': {'closed': ['2025-01-20', '2025-07-04', '2025-12-25']}},
                'future-cme-es': product,
                'banks': {'days': {'closed': ['2025-10-13']}},
            },
            'schedules': {'future-cme': [{'monday-friday': [segment('08:30:00', '15:00:00')]}]},
            'entries': {'future': [{
                'market': 'cme', 'tickers': ['es'],
                'exchangeTimeZone': 'America/Chicago', 'calendars': entry_calendars, 'bankHolidays': ['banks'], 'schedule': 'future-cme'}]},
        }, date(2025, 1, 1))['Future-cme-ES']

    def test_calendar_with_the_highest_override_level_is_used(self):
        # Whatever the order the entry lists its calendars in
        for entry_calendars in [['future-cme', 'future-cme-es'], ['future-cme-es', 'future-cme']]:
            resolved = self._resolve_calendars(1, entry_calendars)
            # The pages don't show bank holidays
            self.assertEqual(resolved['holidays'], ['12/25/2025'])
            self.assertEqual(resolved['earlyCloses'], {'1/20/2025': '12:00:00'})

    def test_first_calendar_is_used_among_the_ones_of_an_override_level(self):
        # As in LEAN, where it's logged as an error when the calendars say something different about a date
        resolved = self._resolve_calendars(0, ['future-cme', 'future-cme-es'])
        self.assertEqual(resolved['holidays'], ['1/20/2025', '7/4/2025', '12/25/2025'])
        self.assertEqual(resolved['earlyCloses'], {})

        resolved = self._resolve_calendars(0, ['future-cme-es', 'future-cme'])
        self.assertEqual(resolved['holidays'], ['12/25/2025'])
        self.assertEqual(resolved['earlyCloses'], {'1/20/2025': '12:00:00'})

    def test_calendar_session_is_compared_with_the_one_of_the_day_of_the_week(self):
        resolved = resolve_market_hours({
            'calendars': {
                'index-eurex': {'timeZone': 'Europe/Berlin', 'hours': [
                    {'session': [segment('09:00:00', '14:00:00')], 'dates': ['2025-12-24']},
                    {'session': [segment('11:00:00', '17:30:00')], 'dates': ['2025-12-29']},
                    {'session': [segment('09:00:00', '17:30:00')], 'dates': ['2025-12-30']},
                    {'session': [], 'dates': ['2025-12-31']}]},
            },
            'schedules': {'index-eurex': [{'Monday-Friday': [segment('09:00:00', '17:30:00')]}]},
            'entries': {'index': [
                {'market': 'eurex', 'tickers': ['dax'], 'exchangeTimeZone': 'Europe/Berlin', 'calendars': ['index-eurex'], 'schedule': 'index-eurex'}]},
        }, date(2025, 1, 1))
        self.assertEqual(resolved['Index-eurex-DAX']['holidays'], ['12/31/2025'])
        self.assertEqual(resolved['Index-eurex-DAX']['earlyCloses'], {'12/24/2025': '14:00:00'})
        self.assertEqual(resolved['Index-eurex-DAX']['lateOpens'], {'12/29/2025': '11:00:00'})


class GetMarketHoursTests(unittest.TestCase):
    V1_DATABASE = {'entries': {'Equity-usa-[*]': {
        'dataTimeZone': 'America/New_York', 'exchangeTimeZone': 'America/New_York',
        'sunday': [], 'monday': [segment('09:30:00', '16:00:00')],
        'holidays': ['12/25/2026'], 'earlyCloses': {'12/24/2026': '13:00:00'}, 'lateOpens': {}}}}

    def get_market_hours(self, files):
        def get_text_content(url):
            if url not in files:
                raise HTTPError(url, 404, 'Not Found', None, io.BytesIO())
            return dumps(files[url])

        with mock.patch('_code_generation_helpers.get_text_content', get_text_content):
            return get_market_hours()

    def test_reads_the_market_hours_file(self):
        resolved = self.get_market_hours({MHDB: {'2': EQUITY_DATABASE}, MHDB_V1: self.V1_DATABASE})
        self.assertEqual(resolved['Equity-usa-[*]']['holidays'], ['11/26/2026', '12/25/2026'])

    def test_reads_its_version_of_the_format_and_skips_the_others(self):
        # The file holds the MHDB once per version of its format, so a new one doesn't break who reads this one
        resolved = self.get_market_hours({MHDB: {'3': {'markets': []}, '2': EQUITY_DATABASE}, MHDB_V1: self.V1_DATABASE})
        self.assertEqual(resolved['Equity-usa-[*]']['holidays'], ['11/26/2026', '12/25/2026'])

    def test_rejects_a_file_without_the_version_of_the_format_it_reads(self):
        with self.assertRaises(ValueError):
            self.get_market_hours({MHDB: {'3': EQUITY_DATABASE}, MHDB_V1: self.V1_DATABASE})

    def test_reads_the_file_without_versions_if_the_other_one_does_not_exist(self):
        resolved = self.get_market_hours({MHDB_V1: self.V1_DATABASE})
        self.assertEqual(resolved, {'Equity-usa-[*]': {
            'exchangeTimeZone': 'America/New_York', 'monday': [segment('09:30:00', '16:00:00')],
            'holidays': ['12/25/2026'], 'earlyCloses': {'12/24/2026': '13:00:00'}, 'lateOpens': {}}})


if __name__ == '__main__':
    unittest.main()
