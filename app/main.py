import json

from fastapi import FastAPI, HTTPException
from fastapi import File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from app.services.llm_service import chat_with_llm, stream_chat_with_llm
from app.services.embedding_service import embed_text
from app.services.document_service import (
    chunk_text,
    extract_text_from_upload,
    find_chunk_source,
    list_documents,
    register_document,
    register_manual_text,
)
from app.services.memory_service import format_history, load_history, save_round
from app.services.milvus_service import search_similar_records, search_similar_text, store_embedding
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


class UploadDocumentResponse(BaseModel):
    message: str
    filename: str
    chunk_count: int


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    references: list[str]


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.get("/dev")
async def dev_panel():
    return FileResponse("static/dev.html")


@app.get("/health")
async def health():
    return {"status": "ok", "message": "StudyMemoryAgent is running"}


def _sse_event(event: str, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _stream_answer(token_stream, references: list[str] | None = None, on_complete=None):
    if references is not None:
        yield _sse_event("references", references)

    answer_parts = []
    try:
        for token in token_stream:
            answer_parts.append(token)
            yield _sse_event("delta", token)
    except Exception as exc:
        yield _sse_event("error", str(exc))
        return

    answer = "".join(answer_parts)
    if on_complete:
        try:
            on_complete(answer)
        except Exception as exc:
            yield _sse_event("warning", str(exc))
    yield _sse_event("done", {"answer": answer})


def _streaming_response(token_stream, references: list[str] | None = None, on_complete=None):
    return StreamingResponse(
        _stream_answer(token_stream, references=references, on_complete=on_complete),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


def _stream_error(message: str):
    yield _sse_event("error", message)


def _streaming_error_response(message: str):
    return StreamingResponse(
        _stream_error(message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


def _friendly_error(exc: Exception, action: str) -> str:
    raw = str(exc)
    lowered = raw.lower()
    if "milvus" in lowered or "fail connecting to server" in lowered:
        return f"{action}失败：Milvus 没有连接成功，请确认 Docker 里的 Milvus 容器已经启动。"
    if "timed out" in lowered or "timeout" in lowered:
        return f"{action}失败：模型/Embedding API 请求超时，请检查网络或稍后重试。"
    if "ssl" in lowered or "connection error" in lowered:
        return f"{action}失败：模型/Embedding API 网络连接异常，请检查网络、代理或 DashScope 服务状态。"
    return f"{action}失败：{raw}"


@app.post("/chat")
def chat(req: ChatRequest):
    return _streaming_response(stream_chat_with_llm(req.message))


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
    register_manual_text(req.text)
    preview = req.text[:50]
    return StoreTextResponse(message="stored successfully", text=preview)


@app.post("/search", response_model=SearchResponse)
async def search(req: SearchRequest):
    vector = embed_text(req.query)
    texts = search_similar_text(vector, req.top_k)
    return SearchResponse(results=texts)


@app.post("/upload_document", response_model=UploadDocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    content = await file.read()
    try:
        text = extract_text_from_upload(file.filename or "document", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    chunks = chunk_text(text)
    if not chunks:
        return UploadDocumentResponse(
            message="No readable text found in the uploaded file.",
            filename=file.filename or "document",
            chunk_count=0,
        )

    try:
        for chunk in chunks:
            vector = embed_text(chunk)
            store_embedding(chunk, vector)
        register_document(file.filename or "document", chunks)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=_friendly_error(exc, "文档入库"),
        ) from exc

    return UploadDocumentResponse(
        message="uploaded and indexed successfully",
        filename=file.filename or "document",
        chunk_count=len(chunks),
    )


@app.get("/documents")
async def documents():
    return {"documents": list_documents()}


@app.post("/ask")
def ask(req: AskRequest):
    try:
        vector = embed_text(req.question)
        hits = search_similar_records(vector, top_k=3)
    except Exception as exc:
        return _streaming_error_response(_friendly_error(exc, "RAG 问答"))

    references = []
    for hit in hits:
        reference = find_chunk_source(hit["text"])
        reference["score"] = hit["score"]
        references.append(reference)
    history = format_history()
    summary = format_summary()
    context_parts = []
    for i, ref in enumerate(references, start=1):
        chunk_label = ""
        if ref.get("chunk_index") is not None:
            chunk_label = f", chunk {ref['chunk_index'] + 1}"
        context_parts.append(f"[{i}] Source: {ref['source']}{chunk_label}\n{ref['text']}")
    context = "\n---\n".join(context_parts) if context_parts else "No relevant reference found."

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
    return _streaming_response(
        stream_chat_with_llm(prompt),
        references=references,
        on_complete=lambda answer: save_round(req.question, answer),
    )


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
