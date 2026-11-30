<p>The following example demonstrates reading, updating, and stopping the nodes of a project through the cloud API.</p>

<div class="section-example-container">
    <pre><? include(DOCS_RESOURCES."/qc-api/get_headers.py"); ?>

# The project ID of the project to manage
project_id = 12345678

### Read Project Nodes
# Prepare data payload to read project nodes
payload = {
    "projectId": project_id  # ID of the project
}
# Send a POST request to the /projects/nodes/read endpoint to get node details
response = post(f'{BASE_URL}/projects/nodes/read', headers=get_headers(), json=payload)
# Parse the JSON response into python managable dict
result = response.json()
# Check if the request was successful and print the node details
if result['success']:
    print("Project Nodes:")
    print(result)

### Update Project Nodes
# Define a list of node Ids to update (replace with actual node Ids)
nodes = ["node_id_1", "node_id_2"]
# Prepare data payload to update project nodes
payload = {
    "projectId": project_id,  # ID of the project
    "nodes": nodes  # List of node Ids to associate with the project
}
# Send a POST request to the /projects/nodes/update endpoint to update nodes
response = post(f'{BASE_URL}/projects/nodes/update', headers=get_headers(), json=payload)
# Parse the JSON response into python managable dict
result = response.json()
# Check if the request was successful and print the result
if result['success']:
    print("Project Nodes Updated Successfully:")
    print(result)

### Stop Project Nodes
# Read the project nodes to find the ones the project is using
response = post(f'{BASE_URL}/projects/nodes/read', headers=get_headers(), json={
    "projectId": project_id  # ID of the project
})
nodes = response.json()['nodes']
# Stop the research and agent nodes that are busy with this project
# (remove a list to stop only one type of node)
for node in nodes['research'] + nodes['agent']:
    if not node['busy'] or node['projectId'] != project_id:
        continue
    # Send a POST request to the /nodes/stop endpoint to stop the node
    response = post(f'{BASE_URL}/nodes/stop', headers=get_headers(), json={
        "organizationId": ORGANIZATION_ID,  # ID of the organization that owns the node
        "nodeId": node['id']  # ID of the node to stop
    })
    # Parse the JSON response into python managable dict
    result = response.json()
    # Check if the request was successful and print the result
    if result['success']:
        print(f"Node {node['name']} Stopped Successfully")
    else:
        print(f"Node {node['name']} Not Stopped:", result['errors'])</pre>
</div>