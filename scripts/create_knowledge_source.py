import json
from pathlib import Path
import requests
from azure.identity import DefaultAzureCredential
import os
from dotenv import load_dotenv

load_dotenv()

# ==============================================================================
# 1. FILL IN YOUR 5 VALUES HERE
# ==============================================================================
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
STORAGE_RESOURCE_ID = os.getenv("STORAGE_RESOURCE_ID")
CONTAINER_NAME = os.getenv("CONTAINER_NAME")

FOUNDRY_ENDPOINT = os.getenv("FOUNDRY_ENDPOINT")
CHAT_DEPLOYMENT = os.getenv("CHAT_DEPLOYMENT")
CHAT_MODEL_NAME = os.getenv("CHAT_MODEL_NAME")
EMBEDDING_DEPLOYMENT = os.getenv("EMBEDDING_DEPLOYMENT")
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME")

KNOWLEDGE_SOURCE_NAME = os.getenv("KNOWLEDGE_SOURCE_NAME")
API_VERSION = os.getenv("API_VERSION")


# ==============================================================================
# 2. LOAD YOUR ONTOLOGY FILE AS A STRING
# ==============================================================================
ontology_path = Path("ontology/recruitment-ontology.jsonld")
ontology_text = ontology_path.read_text(encoding="utf-8")

# ==============================================================================
# 3. GET A KEYLESS ENTRA ID TOKEN (USES YOUR `az login` SESSION)
# ==============================================================================
credential = DefaultAzureCredential()
token = credential.get_token("https://search.azure.com/.default").token

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

# ==============================================================================
# 4. BUILD THE KNOWLEDGE SOURCE PAYLOAD
# ==============================================================================
payload = {
    "name": KNOWLEDGE_SOURCE_NAME,
    "kind": "azureBlob",
    "description": "Recruitment Room 80-document scouting & transfer corpus with entity graph",
    "azureBlobParameters": {
        "connectionString": f"ResourceId={STORAGE_RESOURCE_ID};",
        "containerName": CONTAINER_NAME,
        "ingestionParameters": {
            "embeddingModel": {
                "kind": "azureOpenAI",
                "azureOpenAIParameters": {
                    "resourceUri": FOUNDRY_ENDPOINT,
                    "deploymentId": EMBEDDING_DEPLOYMENT,
                    "modelName": EMBEDDING_MODEL_NAME,
                },
            },
            "chatCompletionModel": {
                "kind": "azureOpenAI",
                "azureOpenAIParameters": {
                    "resourceUri": FOUNDRY_ENDPOINT,
                    "deploymentId": CHAT_DEPLOYMENT,
                    "modelName": CHAT_MODEL_NAME,
                },
            },
        },
        # <-- MOVED HERE: sibling of ingestionParameters, not inside it
        "graphExtraction": {
            "graphName": "recruitment-room",
            "ontology": {
                "kind": "inline",
                "name": "recruitment-ontology",
                "value": ontology_text,
            },
        },
    },
}

# ==============================================================================
# 5. SEND THE REQUEST TO FOUNDRY IQ
# ==============================================================================
url = f"{SEARCH_ENDPOINT}/knowledgesources('{KNOWLEDGE_SOURCE_NAME}')?api-version={API_VERSION}"
response = requests.put(url, headers=headers, json=payload, timeout=60)

print("Status Code:", response.status_code)
try:
    print(json.dumps(response.json(), indent=2))
except Exception:
    print(response.text)