<p>
	Agent nodes are the servers that run your agents—a harness for quant finance that wraps your AI models in the tools, data, and context they need to be productive.
	Agent nodes enable you to deploy agent tasks and connect to the <a href='/docs/v2/ai-assistance/mcp-server/key-concepts'>remote MCP server</a>.
	The more agent nodes your organization has, the more concurrent agent tasks that you can run.
	More powerful agent nodes have more cores and RAM to handle larger, more demanding tasks.
	The following table shows the specifications of the agent node models:
</p>

<? include(DOCS_RESOURCES."/specs/agent-nodes.html"); ?>

<p>
	Refer to the <a href="/pricing">Pricing</a> page to see the price of each agent node model.
	Your first organization includes one free A-MICRO agent node, which has a token allowance over a weekly rolling window.
	The node is replaced when you <a href='/docs/v2/cloud-platform/organizations/billing#07-Change-Organization-Tiers'>upgrade your organization to a paid tier</a> and <a href='/docs/v2/cloud-platform/organizations/resources#15-Add-Nodes'>add a new agent node</a>.
	Paid agent nodes have a larger fair use token allowance over the same weekly rolling window.
	If you use tokens beyond the weekly quota, upgrade to the next agent node model or, on a paid agent node, <a href='/docs/v2/ai-assistance/bring-your-own-key'>bring your own key</a>.
</p>

<p>
	The free A-MICRO agent node can't connect to the remote MCP server.
	To use the remote MCP server, <a href='/docs/v2/cloud-platform/organizations/resources#15-Add-Nodes'>add a paid agent node</a>.
</p>

<p>
	The free A-MICRO agent node runs one deployment at a time per user, and each conversation stops 10 minutes after it starts.
	Until then, the deployment stays active after each response, so you can send more prompts without waiting for a new server.
	During that time, you can't start a new conversation on the A-MICRO node.
	To start a new conversation sooner, <a href='/docs/v2/cloud-platform/organizations/resources#18-Stop-Nodes'>stop the node</a>.
	When the conversation reaches the time limit, the deployment stops.
	Once it stops, you can start a new conversation if your weekly token allowance isn't used up.
	To run longer conversations, <a href='/docs/v2/cloud-platform/organizations/resources#15-Add-Nodes'>add a paid agent node</a>.
</p>

<p>
	A conversation on a paid agent node keeps the node in use for about 30 minutes after the last response.
	During that time, you can send more prompts without waiting for a new server.
	If all of your organization's agent nodes are in use, you can't start a new conversation until one of them is free.
	To free a node sooner, <a href='/docs/v2/cloud-platform/organizations/resources#18-Stop-Nodes'>stop the node</a>.
</p>

<p>
	To view the status of all of your organization's nodes, see the <a href='/docs/v2/cloud-platform/projects/ide#08-Manage-Nodes'>Resources panel</a> of the IDE.
	When you launch an agent task, it uses the best-performing resource by default, but you can <a href='/docs/v2/cloud-platform/projects/ide#08-Manage-Nodes'>select a specific resource to use</a>.
</p>
