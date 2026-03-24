import os
import json
import requests
from pydantic import ValidationError
from dotenv import load_dotenv

from models import ResumeReviewResult
from prompt import SYSTEM_PROMPT, build_user_prompt

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# Using a model confirmed to be free and available:
MODEL = "nvidia/nemotron-3-super-120b-a12b:free"

if not OPENROUTER_API_KEY:
    raise ValueError("Missing OPENROUTER_API_KEY. Please set it in your .env file.")

def review_resume(resume_text: str) -> ResumeReviewResult:
    """
    Takes raw resume text, sends it to the LLM via OpenRouter,
    validates the response with Pydantic, and returns a ResumeReviewResult.
    """

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "HTTP-Referer": "http://localhost:8000",
            "X-OpenRouter-Title": "Resume Reviewer",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(resume_text)},
            ],
        },
        timeout=60
    )

    if response.status_code != 200:
        print(f"\nAPI Error: {response.status_code}")
        try:
            # Try to pretty-print the JSON error
            error_body = response.json()
            print("Response Body:")
            print(json.dumps(error_body, indent=2))
            
            # Check for specific data policy error affecting free models
            if "data policy" in str(error_body).lower():
                print("\n\033[91mError: OPENROUTER DATA POLICY RESTRICTION\033[0m")
                print("Your OpenRouter settings are blocking free models.")
                print("Visit: https://openrouter.ai/settings/privacy\n")
        except json.JSONDecodeError:
            # Fallback for non-JSON errors
            print(f"Response Body: {response.text}")
            
        response.raise_for_status()

    raw_content = response.json()["choices"][0]["message"]["content"]

    # Robust JSON extraction
    cleaned = raw_content.strip()
    
    # Try to find the first '{' and last '}' to handle any conversational wrapper text
    start_idx = cleaned.find("{")
    end_idx = cleaned.rfind("}")

    if start_idx != -1 and end_idx != -1:
        cleaned = cleaned[start_idx : end_idx + 1]
    
    try:
        parsed_json = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM returned invalid JSON: {e}\n\nRaw output:\n{raw_content}")

    try:
        result = ResumeReviewResult(**parsed_json)
    except ValidationError as e:
        raise ValueError(f"LLM output failed Pydantic validation:\n{e}")

    return result