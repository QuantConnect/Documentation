<p>
	Backtesting nodes enable you to run backtests. The more backtesting nodes your organization has, the more concurrent backtests that you can run. Several models of backtesting nodes are available. 
	Backtesting nodes that are more powerful can run faster backtests and backtest nodes with more RAM can handle more memory-intensive operations like training machine learning models, processing Options data, and managing large universes. 
	The following table shows the specifications of the backtesting node models:
</p>

<? include(DOCS_RESOURCES."/specs/backtest-nodes.html"); ?>

<p>
	Refer to the <a href="/pricing">Pricing</a> page for the price of each backtesting node model.
	B2-8 nodes are subsidized, so your organization can have at most two B2-8 nodes per organization seat.
	For more backtesting nodes, add B4-12 or larger models, or add more seats.
	Your first organization includes one free B-MICRO backtesting node.
	Each backtest on the B-MICRO node costs 25 <a href='/docs/v2/cloud-platform/organizations/credit'>QCC</a> ($0.25), which is deducted from your organization's balance when the backtest launches, whatever its result.
	If your organization has less than 25 QCC, the backtest doesn't start.
	For more information about this charge and the introductory credit that covers it, see <a href='/docs/v2/cloud-platform/organizations/tier-features#02-Free-Tier'>Free Tier</a>.
	This node introduces a 20-second delay when launching backtests and caps usage to 200 backtests per day. These restrictions are lifted and the node is replaced when you <a href='/docs/v2/cloud-platform/organizations/billing#07-Change-Organization-Tiers'>upgrade your organization to a paid tier</a> and <a href='/docs/v2/cloud-platform/organizations/resources#15-Add-Nodes'>add a new backtesting node</a>.
</p>

<p>
	To view the status of all of your organization's nodes, see the <a href='/docs/v2/cloud-platform/projects/ide#08-Manage-Nodes'>Resources panel</a> of the IDE. 
	When you run a backtest, it uses the best-performing resource by default, but you can <a href='/docs/v2/cloud-platform/projects/ide#08-Manage-Nodes'>select a specific resource to use</a>.
</p>

<p>	
	The CPU nodes are available on a fair usage basis while the GPU nodes can be shared with a maximum of three members. 
	Depending on the server load, you may use all of the GPU's processing power.
	GPU nodes perform best on repetitive and highly-parallel tasks like training machine learning models. 
	It takes time to transfer the data to the GPU for computation, so if your algorithm doesn't train machine learning models, the extra time it takes to transfer the data can make it appear that GPU nodes run slower than CPU nodes.
</p>
