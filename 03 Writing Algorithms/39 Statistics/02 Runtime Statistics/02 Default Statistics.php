<? include(DOCS_RESOURCES."/algorithm-results/runtime-statistics-table.php"); ?>

<p>In backtests, LEAN also adds the following runtime statistics to the results:</p>

<table class='qc-table table'>
  <thead>
    <tr>
      <th style='width: 25%'>Statistic</th>
      <th style='width: 75%'>Description</th>
    </tr>
  </thead>
  <tbody>
  <tr>
    <td>Annual Standard Deviation</td>
    <td>The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#03-annual-standard-deviation'>annual standard deviation</a> of the algorithm returns.</td>
  </tr>
  <tr>
    <td>Benchmark Correlation</td>
    <td>The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#24-Pearson-correlation'>Pearson correlation</a> between the daily returns of the algorithm and the benchmark. The value is 0 when either return series is constant or has fewer than two values.</td>
  </tr>
  <tr>
    <td>Compounding Annual Return</td>
    <td><?=getGlossaryDefinition('compounding annual return')?></td>
  </tr>
  <tr>
    <td>Drawdown</td>
    <td><?=getGlossaryDefinition('drawdown')?></td>
  </tr>
  <tr>
    <td>Sharpe Ratio</td>
    <td><?=getGlossaryDefinition('Sharpe ratio')?></td>
  </tr>
  <tr>
    <td>Sortino Ratio</td>
    <td>A measure of the risk-adjusted return, like the <a href='/docs/v2/writing-algorithms/key-concepts/glossary#30-Sharpe-ratio'>Sharpe ratio</a>. The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#31-Sortino-ratio'>Sortino ratio</a> only counts negative returns as risk.</td>
  </tr>
</tbody>
</table>
