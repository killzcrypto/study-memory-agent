# StudyMemoryAgent

StudyMemoryAgent is a local RAG-based learning assistant. It allows users to upload study materials, convert text into embeddings, store vectors in Milvus, retrieve relevant chunks, and generate answers with source references.

中文简单说：这是一个“能记资料、能查资料、能根据资料回答问题”的 AI 学习助手。

## Features

- AI chat powered by DashScope / Qwen through an OpenAI-compatible API
- Streaming response output for a ChatGPT-like user experience
- Document upload for `.txt`, `.md`, and `.pdf`
- Text chunking before vector storage
- Embedding generation with DashScope text embedding model
- Vector storage and similarity search with Milvus
- RAG question answering with source references
- Short-term chat memory stored locally
- Project summary memory stored locally
- System status panel for backend, LLM, embedding, Milvus, and memory checks
- Developer test page for API debugging
- Collapsible and scrollable sidebar UI

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| LLM | DashScope Qwen, OpenAI-compatible SDK |
| Embedding | DashScope text-embedding model |
| Vector Database | Milvus running locally with Docker |
| Frontend | HTML, CSS, JavaScript |
| Document Parsing | pypdf, plain text / Markdown parsing |
| Storage | Milvus vectors + local JSON metadata |

## Architecture

```text
User Question / Uploaded File
        |
        v
FastAPI Backend
        |
        +--> DashScope Embedding API
        |         |
        |         v
        |     Milvus Vector Database
        |
        +--> Retrieve similar text chunks
        |
        +--> DashScope Qwen LLM
        |
        v
Streaming answer + source references
```

## Project Structure

```text
agent/
├── app/
│   ├── main.py                    # FastAPI routes
│   └── services/
│       ├── document_service.py     # File reading, text chunking, source metadata
│       ├── embedding_service.py    # DashScope embedding client
│       ├── llm_service.py          # DashScope chat + streaming client
│       ├── memory_service.py       # Short-term chat memory
│       ├── milvus_service.py       # Milvus insert/search logic
│       └── summary_service.py      # Project summary memory
├── static/
│   ├── index.html                  # Main chat UI
│   └── dev.html                    # Developer API test page
├── data/                           # Local runtime data, not for public upload
├── .env.example                    # Environment variable template
├── requirements.txt
└── README.md
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Main chat page |
| GET | `/dev` | Developer test page |
| GET | `/health` | Backend health check |
| GET | `/status` | Service status check |
| GET | `/summary` | Read project summary |
| GET | `/documents` | List uploaded document metadata |
| POST | `/chat` | Normal AI chat with streaming output |
| POST | `/embed` | Convert text to embedding |
| POST | `/store_text` | Store manual text into Milvus |
| POST | `/upload_document` | Upload `.txt`, `.md`, `.pdf` into the knowledge base |
| POST | `/search` | Similarity search |
| POST | `/ask` | RAG question answering with references |
| POST | `/summary/update` | Update project summary |

## Local Setup

### 1. Clone the project

```bash
git clone <your-repository-url>
cd agent
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the template:

```bash
copy .env.example .env
```

Then fill in your DashScope API key:

```env
DASHSCOPE_API_KEY=your_api_key_here
```

### 5. Start Docker and Milvus

Milvus must be running before using document upload, vector search, or RAG.

If Milvus is already configured in Docker Desktop, just start the related containers.

Default connection:

```env
MILVUS_HOST=localhost
MILVUS_PORT=19530
MILVUS_COLLECTION=study_memory
```

### 6. Start the backend

```bash
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. Open the app

- Main app: <http://127.0.0.1:8000/>
- Developer page: <http://127.0.0.1:8000/dev>

## How to Demo

1. Start Docker Desktop and make sure Milvus is running.
2. Start FastAPI with the command above.
3. Open <http://127.0.0.1:8000/>.
4. Upload a `.txt`, `.md`, or `.pdf` file.
5. Switch to RAG mode.
6. Ask a question related to the uploaded material.
7. Check the answer and the source references.

## What I Learned

- How a RAG pipeline works end to end
- How text is split into chunks before embedding
- How embeddings are stored and searched in a vector database
- How FastAPI connects frontend, LLM API, embedding API, and Milvus
- How streaming output improves user experience
- How to design basic observability with a system status panel

## Resume Version

Built a RAG-based learning assistant with FastAPI, DashScope Qwen, DashScope Embedding, and Milvus. Implemented document upload, text chunking, vector storage, similarity search, streaming AI responses, source references, and a local system status dashboard.
