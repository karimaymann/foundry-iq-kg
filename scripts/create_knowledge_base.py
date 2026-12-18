import json
import requests
from azure.identity import DefaultAzureCredential
import os           
from dotenv import load_dotenv

load_dotenv()
# ==============================================================================
# 1. FILL IN YOUR VALUES
# ==============================================================================
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
FOUNDRY_ENDPOINT = os.getenv("FOUNDRY_ENDPOINT")
CHAT_DEPLOYMENT = os.getenv("CHAT_DEPLOYMENT")
CHAT_MODEL_NAME = os.getenv("CHAT_MODEL_NAME")

KNOWLEDGE_SOURCE_NAME = os.getenv("KNOWLEDGE_SOURCE_NAME")
KNOWLEDGE_BASE_NAME = "recruitment-room-kb"
API_VERSION = "2026-11-01-preview"

# ==============================================================================
# 2. AUTHENTICATE (KEYLESS VIA `az login`)
# ==============================================================================
token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

# ==============================================================================
# 3. CREATE THE KNOWLEDGE BASE (2026-11-01-preview schema)
# ==============================================================================
payload = {
    "name": KNOWLEDGE_BASE_NAME,
    "description": "Recruitment Room knowledge base with entity graph retrieval",
    "knowledgeSources": [
        {"name": KNOWLEDGE_SOURCE_NAME}
    ],
    "models": [
        {
            "kind": "azureOpenAI",
            "azureOpenAIParameters": {
                "resourceUri": FOUNDRY_ENDPOINT,
                "deploymentId": CHAT_DEPLOYMENT,
                "modelName": CHAT_MODEL_NAME,
            },
        }
    ],
    # Tells the planning model when to use the graph vs. regular text search
    "retrievalInstructions": (
        "Use the entity graph whenever questions ask to count scouting reports, "
        "trace relationships across players, clubs, agents, risks, squad needs, "
        "transfer decisions, or recruitment principles (e.g. RP-02, PR-03)."
    ),
    "answerInstructions": "Answer concisely using exact player names and document IDs, with citations.",
    "retrievalReasoningEffort": {"kind": "medium"},
    "outputMode": "answerSynthesis",  # Returns a written answer + citations (use "extractiveData" for raw chunks)
}

url = f"{SEARCH_ENDPOINT}/knowledgebases('{KNOWLEDGE_BASE_NAME}')?api-version={API_VERSION}"
resp = requests.put(url, headers=headers, json=payload, timeout=60)

print("Status Code:", resp.status_code)
print(json.dumps(resp.json(), indent=2))