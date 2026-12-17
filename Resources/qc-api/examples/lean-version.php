<p>The following example demonstrates getting a list of Lean versions through the cloud API.</p>

<div class="section-example-container">
    <pre><? include(DOCS_RESOURCES."/qc-api/get_headers.py"); ?>

### Get Lean Versions
# Send a POST request to the /lean/versions/read endpoint to get Lean versions
response = post(f'{BASE_URL}/lean/versions/read', headers=get_headers())
# Parse the JSON response into python managable dict
result = response.json()
# Check if the request was successful and print the versions
if result['success']:
    print("Lean Versions:")
    print(result)

### Get the Lean Versions of a Project
project_id = 12345678
# Pass the project Id to get the master release that the project runs
response = post(f'{BASE_URL}/lean/versions/read', headers=get_headers(), json={"projectId": project_id})
# Parse the JSON response into python managable dict
result = response.json()
# Check if the request was successful and print the versions
if result['success']:
    print("Project Lean Versions:")
    print(result)</pre>
</div>