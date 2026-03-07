from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

MODEL_PROVIDER = os.getenv("MODEL_PROVIDER")
MODEL_NAME = os.getenv("MODEL_NAME")

_client = None


def get_client():
    global _client
    if _client is None:
        if MODEL_PROVIDER == "google":
            _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        else:
            raise ValueError(f"Invalid model provider: {MODEL_PROVIDER}")
    return _client
