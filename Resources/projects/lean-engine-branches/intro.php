<? if ($cloudPlatform) { ?>
<p>The master branch on the LEAN GitHub repository is the default engine branch that runs the backtesting, research, and live trading nodes in QuantConnect Cloud. We roll out new releases of the master branch in stages. The following table shows how many public releases behind the newest one your projects run, based on the <a href='/docs/v2/cloud-platform/organizations/tier-features'>tier of your organization</a>:</p>

<table class="table qc-table">
    <thead>
        <tr>
            <th>Tier</th>
            <th>Releases Behind</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>Free</td>
            <td>0</td>
        </tr>
        <tr>
            <td>Quant Researcher</td>
            <td>1</td>
        </tr>
        <tr>
            <td>Team</td>
            <td>2</td>
        </tr>
        <tr>
            <td>Trading Firm</td>
            <td>2 by default. The organization owner can change it.</td>
        </tr>
        <tr>
            <td>Institution</td>
            <td>2 by default. The organization owner can change it.</td>
        </tr>
    </tbody>
</table>

<p>When you compile a project, the compile log displays the <code>Lean Version</code>. The backtests and live algorithms you deploy from that compile run on the same version.</p>
  
<p>Trading Firm or Institution tier users concerned for stability can elect to use older or custom versions of LEAN in the IDE. These are powered by the <a rel="nofollow" target="_blank" href='https://github.com/QuantConnect/Lean/branches'>QuantConnect/LEAN Github Branches</a>. We use a continuous deployment process to ship custom branches to production for trading. To create a custom version of LEAN, make a pull request to LEAN which will be reviewed by our team.</p>
<? } if ($localPlatform) { ?>
<p>The latest master branch on the LEAN GitHub repository is the default engine branch that runs backtests, research notebooks, and live trading algorithms. The latest version of LEAN is generally the safest as it includes all bug fixes.</p>
<? } ?>
