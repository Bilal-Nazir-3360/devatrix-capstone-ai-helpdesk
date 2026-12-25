# Sends the question and the policy lines to Gemini
import os

import httpx
from dotenv import load_dotenv

# Reads the settings from .env
load_dotenv()


# Raised when the model call fails
class ModelError(Exception):
    pass


# Raised when the model takes too long
class ModelTimeout(ModelError):
    pass


def ask_model(question, evidence):
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if not api_key:
        raise ModelError("API key is missing")

    prompt = (
        "Answer the question using only the policy lines below. "
        "If they do not answer it, say you do not know.\n\n"
        "Policy lines:\n" + "\n".join(evidence) + "\n\nQuestion: " + question
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    try:
        response = httpx.post(
            url,
            headers={"x-goog-api-key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=20,
        )
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        answer = "".join(part.get("text", "") for part in parts).strip()
    except httpx.TimeoutException:
        raise ModelTimeout("The model took too long")
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        raise ModelError("The model call failed")

    if not answer:
        raise ModelError("The model returned an empty answer")
    return answer
