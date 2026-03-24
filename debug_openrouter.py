import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

print(f"API Key present: {bool(api_key)}")
if api_key:
    print(f"API Key start: {api_key[:4]}...")

print("\n1. Checking available FREE models via API list...")
try:
    resp = requests.get("https://openrouter.ai/api/v1/models")
    if resp.status_code == 200:
        data = resp.json()
        print(f"Total models found: {len(data['data'])}")
        free_models = [m['id'] for m in data['data'] if 'free' in m['id']]
        print("Found free models:", free_models[:5]) # Print first 5
    else:
        print(f"Failed to list models: {resp.status_code} - {resp.text}")
except Exception as e:
    print(f"Error listing models: {e}")

print("\n2. Testing simple chat completion...")
model = "meta-llama/llama-3-8b-instruct:free"
print(f"Target Model: {model}")

try:
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "http://localhost:8000",
            "X-OpenRouter-Title": "Debug Script",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": "Hi"}],
        },
        timeout=10
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print("Response Headers:", json.dumps(dict(response.headers), indent=2))
    print("Response Body:", response.text)

except Exception as e:
    print(f"Request failed: {e}")
