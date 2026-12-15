<p>
  Tools are the capabilities you grant an agent.
  For example, reading project files, running notebook cells, creating backtests, fetching recent news, and sending notifications are all tools you can enable.
  Each tool you enable expands what the agent can do and what it can choose between when planning a step.
</p>
<p>
  You enable tools by granting permissions.
  The following sections describe the permissions and the tools they include.
  Be selective about which permissions to grant an agent.
  The model considers every available tool at every step, so an agent with twenty tools is slower and more likely to misroute work than one with the four tools it actually needs.
  Withholding tools matters as much as enabling them.
</p>
<p>
  When you write the system prompt, name the tools the agent should use at each step.
  This tells the model which capability you intended for which task and reduces the chance it picks a related-looking tool that isn't the right tool for the job.
</p>

<?
// Agent-only tools the MCP server doesn't expose.
$extraTools = [
    'read_project_nodes' => 'Read the available and selected nodes of a project.',
    'initialize_project' => 'Initialize a project from a template.',
    'abort_optimization' => 'Abort an optimization.',
    'object_store_get' => 'Read data from the Object Store.',
    'create_kanban_card' => 'Create a new card on the Kanban board.',
    'get_kanban_cards' => 'Get the cards on the Kanban board.',
    'update_kanban_card' => 'Update a card on the Kanban board.',
    'delete_kanban_card' => 'Delete a card from the Kanban board.',
    'get_kanban_ideas' => 'Get the ideas on the Kanban board.',
    'select_kanban_card' => 'Select a card on the Kanban board to work on.',
    'deploy_kanban_card' => 'Deploy an agent on a Kanban card.',
    'financial_data_blog_posts' => 'Fetch recent financial blog posts.',
    'financial_data_news_articles' => 'Fetch recent financial news articles.',
    'fetch_url' => 'Fetch the content of a web page given its URL.',
];
$toolSections = [
    'Files And Projects' => null,
    'Backtest' => '/backtest/',
    'Optimization' => '/optimization/',
    'Research' => '/^jupyter_/',
    'Live' => '/_live_/',
    'Object Store' => '/^object_store_/',
    'Kanban' => '/kanban/',
    'Notifications' => '/_notification$/',
    'Data' => '/dataset|^financial_data_|^fetch_url$/',
    'Documentation And Skills' => '/docs|lean_api|skill/',
];
include(DOCS_RESOURCES."/mcp/tools.php");
?>
