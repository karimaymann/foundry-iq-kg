import json
import requests
from azure.identity import DefaultAzureCredential
import os
from dotenv import load_dotenv

load_dotenv()

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
GRAPH_INDEX_NAME = "recruitment-room-ks-graph-index"
API_VERSION = os.getenv("API_VERSION")

token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

# Example GQL: Count how many scouting reports assessed each player
gql_query = """
MATCH (r:ScoutingReport)-[e]->(p:Player)
WHERE e.predicate = 'assesses'
RETURN p.name AS player, count(DISTINCT r) AS report_count
GROUP BY p.name
ORDER BY report_count DESC
"""

url = f"{SEARCH_ENDPOINT}/indexes('{GRAPH_INDEX_NAME}')/docs/search.graph?api-version={API_VERSION}"
resp = requests.post(url, headers=headers, json={"gql": gql_query}, timeout=60)

print("Status Code:", resp.status_code)
print(json.dumps(resp.json(), indent=2))