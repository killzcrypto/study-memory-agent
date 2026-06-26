from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services.llm_service import chat_with_llm

app = FastAPI(title="StudyMemoryAgent")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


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


app.mount("/static", StaticFiles(directory="static"), name="static")
