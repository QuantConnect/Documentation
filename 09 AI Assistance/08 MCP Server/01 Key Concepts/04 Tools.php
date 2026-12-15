<p>The server provides the following tools:</p>

<?
// Missing from the snapshot, but the server provides them.
$extraTools = [
    'create_project' => 'Creates a project in the authorized organization with the given files. The files must include the algorithm entry point: main.py for Py projects, main.cs for C# projects.',
    'list_projects' => 'Lists the projects of the authorized organization, most recently modified first, 50 per page, optionally filtered by a text query. Use it to find the projectId the other tools require.',
    'read_project' => 'Reads a project by projectId: its name, language and files.',
];
$toolSections = [
    'Projects' => '/project/',
    'Files' => '/file/',
    'Compile' => '/compile/',
    'Backtests' => '/backtest/',
    'Optimization' => '/optimization/',
    'Live Trading' => '/_live_/',
    'Research' => '/^jupyter_/',
    'Object Store' => '/^object_store_/',
    'Datasets and Environment' => '/dataset|environment/',
    'Skills' => '/skill/',
    'Documentation' => '/docs|lean_api/',
    'Notifications' => '/_notification$/',
    'Other Tools' => null,
];
$sectionIntros = [
    'Research' => "<p>The following tools operate on a Jupyter notebook in the QuantConnect Cloud Research environment:</p>\n",
    'Notifications' => "<p>\n  The following tools send messages from QuantConnect Cloud to you using the <a href='/docs/v2/writing-algorithms/live-trading/notifications'>Live Trading Notifications</a> system:\n</p>\n",
];
include(DOCS_RESOURCES."/mcp/tools.php");
?>
