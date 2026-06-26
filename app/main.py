from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.llm_service import chat_with_llm
from app.services.embedding_service import embed_text
from app.services.milvus_service import search_similar_text, store_embedding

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

    if not references:
        return AskResponse(
            answer="No relevant info found in knowledge base.",
            references=[],
        )

    context = "\n---\n".join(references)
    prompt = (
        "You are a knowledge base Q&A assistant. "
        "Answer the user's question based ONLY on the reference materials below.\n"
        "If the reference materials do not contain relevant information, "
        "say 'No relevant info found in knowledge base.' Do NOT make up answers.\n\n"
        f"Reference materials:\n{context}\n\n"
        f"User question: {req.question}\n\n"
        "Answer:"
    )

    answer = chat_with_llm(prompt)
    return AskResponse(answer=answer, references=references)


app.mount("/static", StaticFiles(directory="static"), name="static")
