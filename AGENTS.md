# AGENTS.md — 项目长期记忆

> 每次完成重要改动后更新此文件。下次打开项目时，Codex 会先读取此文件了解进度。

---

## 项目目标

StudyMemoryAgent — 基于 RAG 的智能学习助手。用户可以上传学习资料，系统会把资料切分、转向量、写入 Milvus；提问时自动检索相关片段，再结合大模型生成有来源依据的回答。

---

## 当前进度

- **会话开始时间**：2026-06-26
- **当前状态**：核心功能完成，可本地演示，可整理上传 GitHub。
- **项目定位**：简历项目 + 面试讲解项目，不建议现阶段部署公网。
- **运行方式**：本地 Docker 启动 Milvus，FastAPI 启动后端，浏览器打开 8000。

---

## 已完成

- [x] FastAPI 后端骨架
- [x] DashScope / Qwen 普通聊天
- [x] SSE / ReadableStream 流式输出
- [x] DashScope Embedding 文本转向量
- [x] Milvus 向量入库
- [x] Milvus 相似文本检索
- [x] RAG 问答：检索资料 + 大模型回答
- [x] RAG 引用来源展示：文件名、片段编号、相似度、原文片段
- [x] `.txt` / `.md` / `.pdf` 文件上传
- [x] 文本切分 chunking
- [x] 本地文档来源索引：`data/documents.json`
- [x] 短期对话记忆：`data/chat_memory.json`
- [x] 项目摘要记忆：`data/project_summary.json`
- [x] 系统状态面板：Backend / LLM / Embedding / Milvus / Memory
- [x] 前端聊天界面：普通模式 + RAG 模式
- [x] 左侧栏独立滚动 + 可折叠
- [x] 开发者测试面板：`/dev`
- [x] Docker + Milvus 本地运行
- [x] 处理 DashScope 请求超时问题：OpenAI client 使用 `httpx.Client(trust_env=False)`
- [x] README 整理为 GitHub 展示版

---

## 项目结构

```text
agent/
├── app/
│   ├── main.py                    # FastAPI 入口，所有路由
│   └── services/
│       ├── document_service.py     # 文件解析、文本切分、来源记录
│       ├── embedding_service.py    # DashScope Embedding
│       ├── llm_service.py          # DashScope 聊天 + 流式输出
│       ├── memory_service.py       # 短期对话记忆
│       ├── milvus_service.py       # Milvus 连接 / 入库 / 检索
│       └── summary_service.py      # 项目摘要记忆
├── static/
│   ├── index.html                  # 主聊天界面
│   └── dev.html                    # 开发者测试面板
├── data/
│   ├── chat_memory.json            # 本地对话记忆
│   ├── documents.json              # 上传资料来源索引
│   └── project_summary.json        # 项目摘要
├── .env                            # 环境变量，含 API Key，不提交
├── .env.example                    # 环境变量模板
├── requirements.txt
├── README.md
└── AGENTS.md
```

---

## 全部接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/` | 聊天页面 |
| GET | `/dev` | 开发者测试面板 |
| GET | `/health` | 健康检查 |
| GET | `/status` | 检查 backend / llm / embedding / milvus / memory |
| GET | `/summary` | 查看项目摘要 |
| GET | `/documents` | 查看已上传资料索引 |
| POST | `/chat` | 普通聊天，流式输出 |
| POST | `/embed` | 文本转向量 |
| POST | `/store_text` | 手动文本入库 |
| POST | `/upload_document` | 上传文档并写入知识库 |
| POST | `/search` | 相似文本检索 |
| POST | `/ask` | RAG 问答，返回 references |
| POST | `/summary/update` | 更新项目摘要 |

---

## 启动方式

先打开 Docker Desktop，并启动 Milvus 相关容器。

```bash
cd C:\Users\曾礼凯\OneDrive\Desktop\agent
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

打开：

- 主页面：`http://127.0.0.1:8000/`
- 开发者页面：`http://127.0.0.1:8000/dev`

---

## 技术栈

- **语言**：Python
- **后端**：FastAPI + Uvicorn
- **LLM**：DashScope / Qwen，OpenAI 兼容接口
- **Embedding**：DashScope text-embedding-v4
- **向量数据库**：Milvus，本地 Docker 运行
- **前端**：HTML + CSS + JavaScript
- **文件处理**：pypdf + 普通文本 / Markdown 解析
- **本地存储**：JSON 文件保存对话记忆、项目摘要、文档来源索引

---

## 面试讲解主线

一句话：这是一个完整的 RAG 学习助手，核心链路是“上传资料 → 文本切分 → Embedding → Milvus 入库 → 相似检索 → LLM 基于资料回答 → 展示引用来源”。

可以重点讲：

- 为什么要做文本切分：长文档不能直接整篇检索，切成 chunk 后更容易找到相关内容。
- 为什么用向量数据库：普通关键词搜索只能看字面，向量搜索能找语义相似内容。
- 为什么要展示引用来源：RAG 回答必须可追溯，能降低胡说风险。
- 为什么做流式输出：让用户先看到生成过程，体验更接近真实 AI 产品。
- 为什么暂不公网部署：项目依赖 API Key、本地 Milvus、上传资料和本地数据，当前更适合作为本地演示项目。

---

## 用户偏好

- 用户是计算机初学者，解释要用大白话。
- 重要改动后主动 git commit。
- Git 存档名用中文，简洁描述做了什么。
- 用户希望项目能写进简历，并能在面试中讲清楚底层原理。
- 项目根目录：`C:\Users\曾礼凯\OneDrive\Desktop\agent`
