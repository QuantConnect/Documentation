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
$snapshot = json_decode(file_get_contents('https://cdn.quantconnect.com/mcp/mcp-snapshot.json'), true);
if (empty($snapshot['tools'])) {
    return;
}
$tools = [];
foreach ($snapshot['tools'] as $tool) {
    $tools[$tool['name']] = $tool['description'];
}

// Agent-only tools the MCP server doesn't expose.
$tools += [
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

// First match wins, so new tools land in a section without a code change.
$sections = [
    'Backtest' => '/backtest/',
    'Optimization' => '/optimization/',
    'Research' => '/^jupyter_/',
    'Live' => '/_live_/',
    'Object Store' => '/^object_store_/',
    'Kanban' => '/kanban/',
    'Notifications' => '/_notification$/',
    'Data' => '/dataset|^financial_data_|^fetch_url$/',
    'Documentation And Skills' => '/docs|lean_api|skill/',
    'Files And Projects' => '/./',
];

$grouped = array_fill_keys(array_keys($sections), []);
foreach ($tools as $name => $description) {
    foreach ($sections as $section => $pattern) {
        if (preg_match($pattern, $name)) {
            $grouped[$section][$name] = $description;
            break;
        }
    }
}

// The catch-all section matches last but displays first.
$grouped = ['Files And Projects' => $grouped['Files And Projects']] + $grouped;

foreach ($grouped as $section => $sectionTools) {
    if (empty($sectionTools)) {
        continue;
    }
    echo "<h4>$section</h4>\n<ul>\n";
    foreach ($sectionTools as $name => $description) {
        echo "  <li><code>$name</code> - " . htmlspecialchars($description) . "</li>\n";
    }
    echo "</ul>\n\n";
}
?>
