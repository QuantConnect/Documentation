<?php
$faqSchema = <<<'JSON'
{
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
            "name": "How often does a fundamental universe run?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Fundamental universes run once per day by default. To change the cadence, set <code class=\"csharp\">UniverseSettings.Schedule</code><code class=\"python\">universe_settings.schedule</code> before adding the universe. See <a href=\"/docs/v2/writing-algorithms/universes/settings#10-Schedule\">Schedule</a>."
            }
        },
        {
            "@type": "Question",
            "name": "Why do some Fundamental properties return NaN?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Not every company reports every Morningstar field, so unreported values come back as NaN. Filter the <code>Fundamental</code> objects to exclude NaN values for the property you use before you sort or rank by it."
            }
        },
        {
            "@type": "Question",
            "name": "Does the fundamental universe include delisted companies?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Yes. The <a href=\"/datasets/morning-star-us-fundamentals\">Morningstar US Fundamentals</a> dataset includes delisted tickers so your backtests are free of survivorship bias. The universe excludes ETFs, ADRs, and OTC securities."
            }
        },
        {
            "@type": "Question",
            "name": "Can I use the security reference fields to check whether a company was listed on a past date?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "No. The financial statement and earnings values are as originally reported. The reference and classification fields hold Morningstar's current values on every past date. These fields include <code class=\"csharp\">SecurityReference.ShareClassStatus</code><code class=\"python\">security_reference.share_class_status</code>, <code class=\"csharp\">IPODate</code><code class=\"python\">ipo_date</code>, <code class=\"csharp\">DelistingDate</code><code class=\"python\">delisting_date</code>, <code class=\"csharp\">DelistingReason</code><code class=\"python\">delisting_reason</code>, <code class=\"csharp\">IsPrimaryShare</code><code class=\"python\">is_primary_share</code>, <code class=\"csharp\">ExchangeId</code><code class=\"python\">exchange_id</code>, <code class=\"csharp\">CompanyReference.CompanyStatus</code><code class=\"python\">company_reference.company_status</code>, and the <code class=\"csharp\">AssetClassification</code><code class=\"python\">asset_classification</code> sector and industry codes. For example, a company that delisted in 2019 reads <code>D</code> (deactive) with its 2019 delisting date on its 2005 rows. For the date a security first traded, use <code class=\"csharp\">Symbol.ID.Date</code><code class=\"python\">symbol.id.date</code>, which comes from the US Equity Security Master. For securities that listed before 1998, it's January 2, 1998, the start of the US Equity data. For point-in-time membership, use the companies your filter function receives on each date. They include companies that delisted later. For listing, delisting, and ticker history, use the <a href=\"/docs/v2/writing-algorithms/datasets/quantconnect/us-equity-security-master\">US Equity Security Master</a> through <a href=\"/docs/v2/writing-algorithms/securities/asset-classes/us-equity/corporate-actions#05-Delistings\"><code>Delisting</code> events</a> and <a href=\"/docs/v2/writing-algorithms/securities/asset-classes/us-equity/corporate-actions#04-Symbol-Changes\"><code>SymbolChangedEvent</code> objects</a>."
            }
        },
        {
            "@type": "Question",
            "name": "Can I call AddEquity inside the universe filter function?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "No. Return a list of <code>Symbol</code> objects from the filter function and LEAN subscribes to them automatically. Calling <code class=\"csharp\">AddEquity</code><code class=\"python\">add_equity</code> inside the filter creates duplicate subscriptions and unexpected behavior."
            }
        },
        {
            "@type": "Question",
            "name": "Can I combine technical indicators with fundamental selection?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Yes. Keep a per-symbol <code>SelectionData</code> helper that updates a <a href=\"/docs/v2/writing-algorithms/indicators/manual-indicators\">manual indicator</a> from the daily price and volume on the <code>Fundamental</code> object, then filter or rank by the indicator value. You cannot attach custom attributes to <code>Fundamental</code> objects, so use a separate dictionary keyed by <code>Symbol</code>. For more information, see <a href=\"/docs/v2/writing-algorithms/indicators/indicator-universes\">Indicator Universes</a>."
            }
        },
        {
            "@type": "Question",
            "name": "Why is my algorithm running out of memory with a fundamental universe?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Each asset in the universe consumes about 5 MB of RAM, so selecting thousands of stocks quickly exhausts the node memory. Tighten the filter so it returns only the assets you trade, and check the RAM capacity of your <a href=\"/docs/v2/cloud-platform/organizations/resources#02-Backtesting-Nodes\">backtesting</a> and <a href=\"/docs/v2/cloud-platform/organizations/resources#04-Live-Trading-Nodes\">live trading nodes</a>."
            }
        }
    ]
}
JSON;
include(DOCS_RESOURCES."/faq.php");
?>