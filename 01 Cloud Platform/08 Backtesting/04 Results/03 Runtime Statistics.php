<p>The banner at the top of the backtest results page displays the runtime statistics of your backtest.</p>

<img class='docs-image' src="https://cdn.quantconnect.com/i/tu/runtime-statistics-backtest-1.png" alt="Backtest runtime statistics">

<p>The following table describes the statistics in the banner:</p>
<?php include(DOCS_RESOURCES."/glossary.php"); ?>

<table class='qc-table table'>
  <thead>
    <tr>
      <th style='width: 25%'>Statistic</th>
      <th style='width: 75%'>Description</th>
    </tr>
  </thead>
  <tbody>
  <tr>
    <td>Equity</td>
    <td><?=getGlossaryDefinition('equity')?></td>
  </tr>
  <tr>
    <td>CAGR</td>
    <td><?=getGlossaryDefinition('compounding annual return')?></td>
  </tr>
  <tr>
    <td>Volatility (annualized)</td>
    <td>The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#03-annual-standard-deviation'>annual standard deviation</a> of the algorithm returns.</td>
  </tr>
  <tr>
    <td>Sharpe ratio</td>
    <td><?=getGlossaryDefinition('Sharpe ratio')?></td>
  </tr>
  <tr>
    <td>Maximum drawdown</td>
    <td><?=getGlossaryDefinition('drawdown')?></td>
  </tr>
  <tr>
    <td>Sortino ratio</td>
    <td>A measure of the risk-adjusted return, like the <a href='/docs/v2/writing-algorithms/key-concepts/glossary#30-Sharpe-ratio'>Sharpe ratio</a>. The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#31-Sortino-ratio'>Sortino ratio</a> only counts negative returns as risk.</td>
  </tr>
  <tr>
    <td>Total Return</td>
    <td><?=getGlossaryDefinition('net profit', 'Percent')?></td>
  </tr>
  <tr>
    <td>Benchmark correlation</td>
    <td>The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#24-Pearson-correlation'>Pearson correlation</a> between the daily returns of the algorithm and the benchmark. The value is 0 when either return series is constant or has fewer than two values.</td>
  </tr>
</tbody>
</table>

<p>The backtest results also contain the other <a href='/docs/v2/writing-algorithms/statistics/runtime-statistics#02-Default-Statistics'>default runtime statistics</a>. To see the resources of the node that runs the algorithm, see <a href='/docs/v2/writing-algorithms/statistics/server-statistics'>Server Statistics</a>.</p>

<p>To add your own runtime statistics, see <a href='/docs/v2/writing-algorithms/statistics/runtime-statistics#03-Add-Statistics'>Add Statistics</a>. Custom statistics appear in the banner, and you can <a href='/docs/v2/cloud-platform/backtesting/results#17-Download-Results'>download</a> them with the rest of the results. LEAN keeps at most 50 runtime statistics, truncates names and values to 200 characters, and ignores encoded values such as base64 or hexadecimal strings. When it ignores a statistic, it sends one debug message to the algorithm.</p>
