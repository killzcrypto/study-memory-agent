import os

from dotenv import load_dotenv
import httpx
from openai import OpenAI

load_dotenv()

_http_client = httpx.Client(timeout=60.0, trust_env=False)

_client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    http_client=_http_client,
    timeout=60.0,
    max_retries=1,
)

EMBEDDING_MODEL = os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v3")


def embed_text(text: str) -> list[float]:
    response = _client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding
