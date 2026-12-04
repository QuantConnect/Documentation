<?
$cCode = "AddEquity(\"SPY\", extendedMarketHours: true);";
$pyCode = "self.add_equity(\"SPY\", extended_market_hours=True)";
$extendedSessions = "the pre-market, post-market, and overnight sessions";
$supportedIntradayData = true;
$marketHoursLink = "/docs/v2/writing-algorithms/securities/asset-classes/us-equity/market-hours";
include(DOCS_RESOURCES."/securities/extended-market-hours.php");
// The single-page build renders every section in one scope, so later includes mustn't inherit it
unset($extendedSessions);
?>
