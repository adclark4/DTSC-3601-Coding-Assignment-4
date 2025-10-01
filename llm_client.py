import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()

ENDPOINT = os.getenv("OPENAI_BASE_URL")
API_KEY = os.getenv("OPENAI_API_KEY")
DEPLOYMENT_NAME = os.getenv("OPENAI_DEPLOYMENT", "gpt-4o")

# Make sure api_key=API_KEY is passed here
client = OpenAI(
    base_url=ENDPOINT,
    api_key=API_KEY
)

def chat(messages):
    """
    Tiny wrapper so other scripts can call the model safely.
    Returns the assistant text.
    """
    resp = client.chat.completions.create(
        model=DEPLOYMENT_NAME,
        messages=messages,
        temperature=0.2,
    )
    return resp.choices[0].message.content
