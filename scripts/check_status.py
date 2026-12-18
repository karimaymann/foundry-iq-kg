import json
import requests
from azure.identity import DefaultAzureCredential
import os
from dotenv import load_dotenv

load_dotenv()

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
KNOWLEDGE_SOURCE_NAME = os.getenv("KNOWLEDGE_SOURCE_NAME")
API_VERSION = os.getenv("API_VERSION")

token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
url = f"{SEARCH_ENDPOINT}/knowledgesources('{KNOWLEDGE_SOURCE_NAME}')/status?api-version={API_VERSION}"

resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=30)
print("Status Code:", resp.status_code)
print(json.dumps(resp.json(), indent=2))