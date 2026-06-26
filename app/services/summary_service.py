import json
from pathlib import Path

SUMMARY_FILE = Path("data/project_summary.json")

DEFAULT_SUMMARY = {
    "project_name": "StudyMemory Agent",
    "goal": "A RAG-based learning assistant that stores study materials and answers questions via knowledge base retrieval.",
    "tech_stack": "FastAPI, DashScope (Qwen), Milvus, pymilvus, OpenAI SDK",
    "current_progress": "Chat, Embedding, Milvus storage, similarity search, RAG Q&A, conversation memory, status panel, frontend UI.",
    "known_issues": "",
    "next_steps": "",
}


def _ensure_file():
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SUMMARY_FILE.exists():
        with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_SUMMARY, f, ensure_ascii=False, indent=2)


def load_summary() -> dict:
    _ensure_file()
    with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_summary(data: dict):
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def format_summary() -> str:
    s = load_summary()
    lines = [
        "Project Summary:",
        f"- Name: {s.get('project_name', '')}",
        f"- Goal: {s.get('goal', '')}",
        f"- Tech Stack: {s.get('tech_stack', '')}",
        f"- Current Progress: {s.get('current_progress', '')}",
        f"- Known Issues: {s.get('known_issues', '')}",
        f"- Next Steps: {s.get('next_steps', '')}",
    ]
    return "\n".join(lines)
