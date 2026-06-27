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

CHAT_MODEL = os.getenv("DASHSCOPE_CHAT_MODEL", "qwen-plus")


def chat_with_llm(message: str) -> str:
    response = _client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": message}],
    )
    return response.choices[0].message.content


def stream_chat_with_llm(message: str):
    response = _client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": message}],
        stream=True,
    )
    for chunk in response:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        content = getattr(delta, "content", None)
        if content:
            yield content
