<?
// Renders the MCP snapshot tools as one list per section.
// $toolSections: section => name pattern, in display order. A null pattern is the
//   catch-all, so new tools appear without a docs change.
// $extraTools (optional): name => description for tools the snapshot doesn't list.
// $sectionIntros (optional): section => HTML shown above the section's list.
$snapshot = json_decode(file_get_contents('https://cdn.quantconnect.com/mcp/mcp-snapshot.json'), true);
if (empty($snapshot['tools'])) {
    return;
}
$tools = [];
foreach ($snapshot['tools'] as $tool) {
    $tools[$tool['name']] = $tool['description'];
}
$tools += $extraTools ?? [];

$grouped = array_fill_keys(array_keys($toolSections), []);
$catchAll = array_search(null, $toolSections, true);
foreach ($tools as $name => $description) {
    $section = $catchAll;
    foreach ($toolSections as $candidate => $pattern) {
        if ($pattern !== null && preg_match($pattern, $name)) {
            $section = $candidate;
            break;
        }
    }
    $grouped[$section][$name] = $description;
}

foreach ($grouped as $section => $sectionTools) {
    if (empty($sectionTools)) {
        continue;
    }
    echo "<h4>$section</h4>\n";
    echo $sectionIntros[$section] ?? '';
    echo "<ul>\n";
    foreach ($sectionTools as $name => $description) {
        echo "  <li><code>$name</code> - " . htmlspecialchars($description) . "</li>\n";
    }
    echo "</ul>\n\n";
}
?>
