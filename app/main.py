from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.llm_service import chat_with_llm
from app.services.embedding_service import embed_text
from app.services.memory_service import format_history, load_history, save_round
from app.services.milvus_service import search_similar_text, store_embedding
from app.services.summary_service import format_summary, load_summary, save_summary

app = FastAPI(title="StudyMemoryAgent")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


class EmbedRequest(BaseModel):
    text: str


class EmbedResponse(BaseModel):
    dimension: int
    embedding_preview: list[float]


class StoreTextRequest(BaseModel):
    text: str


class StoreTextResponse(BaseModel):
    message: str
    text: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 3


class SearchResponse(BaseModel):
    results: list[str]


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    references: list[str]


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "message": "StudyMemoryAgent is running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    answer = chat_with_llm(req.message)
    return ChatResponse(answer=answer)


@app.post("/embed", response_model=EmbedResponse)
async def embed(req: EmbedRequest):
    vector = embed_text(req.text)
    return EmbedResponse(
        dimension=len(vector),
        embedding_preview=vector[:5],
    )


@app.post("/store_text", response_model=StoreTextResponse)
async def store_text(req: StoreTextRequest):
    vector = embed_text(req.text)
    store_embedding(req.text, vector)
    preview = req.text[:50]
    return StoreTextResponse(message="stored successfully", text=preview)


@app.post("/search", response_model=SearchResponse)
async def search(req: SearchRequest):
    vector = embed_text(req.query)
    texts = search_similar_text(vector, req.top_k)
    return SearchResponse(results=texts)


@app.post("/ask", response_model=AskResponse)
async def ask(req: AskRequest):
    vector = embed_text(req.question)
    references = search_similar_text(vector, top_k=3)
    history = format_history()
    summary = format_summary()
    context = "\n---\n".join(references) if references else "No relevant reference found."

    parts = [
        "You are a knowledge base Q&A assistant.",
        "Answer the user's question based on conversation history, project context, and reference materials.",
        "If reference materials do not contain relevant information, say so. Do NOT make up answers.",
        "",
    ]
    if history:
        parts.append(history)
        parts.append("")
    parts.append(summary)
    parts.append("")
    parts.append(f"Reference materials:\n{context}")
    parts.append("")
    parts.append(f"User question: {req.question}")
    parts.append("")
    parts.append("Answer:")

    prompt = "\n".join(parts)
    answer = chat_with_llm(prompt)
    save_round(req.question, answer)
    return AskResponse(answer=answer, references=references)


@app.get("/status")
async def status():
    checks = {}

    # backend
    checks["backend"] = {"ok": True, "msg": "FastAPI is running"}

    # llm
    try:
        test = chat_with_llm("ping")
        if test:
            checks["llm"] = {"ok": True, "msg": "DashScope chat model is working"}
        else:
            checks["llm"] = {"ok": False, "msg": "DashScope chat returned empty"}
    except Exception as e:
        checks["llm"] = {"ok": False, "msg": str(e)}

    # embedding
    try:
        vec = embed_text("test")
        if vec and len(vec) > 0:
            checks["embedding"] = {"ok": True, "msg": f"DashScope embedding is working (dim={len(vec)})"}
        else:
            checks["embedding"] = {"ok": False, "msg": "Embedding returned empty"}
    except Exception as e:
        checks["embedding"] = {"ok": False, "msg": str(e)}

    # milvus
    try:
        from pymilvus import connections, utility
        connections.connect(host="localhost", port="19530", timeout=3)
        ok = utility.list_collections() is not None
        checks["milvus"] = {"ok": ok, "msg": "Milvus is connected"}
    except Exception as e:
        checks["milvus"] = {"ok": False, "msg": str(e)}

    # memory
    try:
        _ = load_history()
        checks["memory"] = {"ok": True, "msg": "Memory file is readable"}
    except Exception as e:
        checks["memory"] = {"ok": False, "msg": str(e)}

    return checks


@app.get("/summary")
async def get_summary():
    return load_summary()


class SummaryUpdateRequest(BaseModel):
    project_name: str = ""
    goal: str = ""
    tech_stack: str = ""
    current_progress: str = ""
    known_issues: str = ""
    next_steps: str = ""


@app.post("/summary/update")
async def update_summary(req: SummaryUpdateRequest):
    data = load_summary()
    for field in ["project_name", "goal", "tech_stack", "current_progress", "known_issues", "next_steps"]:
        val = getattr(req, field)
        if val:
            data[field] = val
    save_summary(data)
    return {"message": "Summary updated", "summary": data}


app.mount("/static", StaticFiles(directory="static"), name="static")
