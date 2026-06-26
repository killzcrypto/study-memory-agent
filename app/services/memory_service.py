import json
import os
from pathlib import Path

MEMORY_FILE = Path("data/chat_memory.json")
MAX_ROUNDS = 3


def _ensure_file():
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not MEMORY_FILE.exists():
        MEMORY_FILE.write_text("[]", encoding="utf-8")


def load_history() -> list[dict]:
    _ensure_file()
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_round(user: str, assistant: str):
    _ensure_file()
    history = load_history()
    history.append({"user": user, "assistant": assistant})
    if len(history) > MAX_ROUNDS:
        history = history[-MAX_ROUNDS:]
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def format_history() -> str:
    history = load_history()
    if not history:
        return ""
    lines = ["Recent conversation history:"]
    for i, round_ in enumerate(history, 1):
        lines.append(f"Q{i}: {round_['user']}")
        lines.append(f"A{i}: {round_['assistant']}")
    return "\n".join(lines)
