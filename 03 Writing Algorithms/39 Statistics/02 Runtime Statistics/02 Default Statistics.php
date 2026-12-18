<? include(DOCS_RESOURCES."/algorithm-results/runtime-statistics-table.php"); ?>

<p>In backtests, LEAN also sets the following runtime statistics:</p>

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
    <td>The <a href='/docs/v2/writing-algorithms/key-concepts/glossary#24-Pearson-correlation'>Pearson correlation</a> between the daily returns of the algorithm and the benchmark.</td>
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
    <td><?=getGlossaryDefinition('Sortino ratio')?></td>
  </tr>
</tbody>
</table>
