import json
import requests
import os
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()


SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
KNOWLEDGE_BASE_NAME = "recruitment-room-kb"
API_VERSION = "2026-11-01-preview"

token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

def ask(question: str):
    url = f"{SEARCH_ENDPOINT}/knowledgebases('{KNOWLEDGE_BASE_NAME}')/retrieve?api-version={API_VERSION}"
    payload = {
        "messages": [
            {
                "role": "user",
                "content": [{"type": "text", "text": question}],
            }
        ],
        "includeActivity": True,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    print(f"\n=== QUESTION: {question} ===")
    print("Status Code:", resp.status_code)
    data = resp.json()

    # Print the synthesized answer
    for item in data.get("response", []):
        for part in item.get("content", []):
            if part.get("type") == "text":
                print("\nANSWER:\n", part["text"])

    # Print how Foundry IQ planned the query (look for graph queries here!)
    print("\nACTIVITY LOG:")
    print(json.dumps(data.get("activity", []), indent=2))

# Start with Q1 and Q2 from your ground-truth fact sheet
ask("Which players scouted more than twice were rejected because of principle RP-02?")
ask("Which agent represents players we've targeted at three or more different clubs?")
ask("Which squad needs are still unfilled after the summer window?")
ask("Trace why we signed Mateo Alvarez: squad need, scouting reports, flagged risks, and the transfer decision with cited principles.")
ask("Which players had a flagged risk record and were still approved for signing?")
ask("Which clubs have more than one player that we evaluated, and who are they?")