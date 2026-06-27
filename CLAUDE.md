# CLAUDE.md — 项目长期记忆

> 每次完成重要改动后更新此文件。下次打开项目时，Claude 会先读取此文件了解进度。

---

## 项目目标

StudyMemoryAgent — 基于 RAG 的智能学习助手。用户存入学习资料，提问时自动检索相关知识，结合大模型生成有据可查的回答。

---

## 当前进度

- **会话开始时间**：2026-06-26
- **当前状态**：全功能完成，包含前端聊天界面、开发者测试面板、7 个后端接口、Milvus 向量库、Docker 运行中。
- **Git 存档**：10 个提交点，可随时回退。

---

## 已完成

- [x] FastAPI 骨架：app/main.py、requirements.txt、.env.example、README.md
- [x] 普通聊天：POST /chat（DashScope 通义千问）
- [x] Embedding：POST /embed（文本转向量，维度 1024）
- [x] Milvus 文本入库：POST /store_text（文本→向量→存入 Milvus）
- [x] 相似文本检索：POST /search（向量相似度搜索）
- [x] RAG 问答：POST /ask（检索 + 大模型基于资料回答，含 references）
- [x] 短期对话记忆：最近 3 轮，存 data/chat_memory.json
- [x] 系统状态面板：GET /status（检测 backend/llm/embedding/milvus/memory）
- [x] 项目摘要记忆：GET /summary + POST /summary/update
- [x] 前端聊天界面：static/index.html（左侧状态栏 + 右侧聊天区，普通/RAG 双模式）
- [x] 开发者测试面板：static/dev.html（GET /dev，7 个接口可视化测试）
- [x] Docker + Milvus 本地运行
- [x] Git 版本管理
- [x] CLAUDE.md 自动更新机制

---

## 项目结构

```
agent/
├── app/
│   ├── main.py                    # FastAPI 入口，所有路由
│   └── services/
│       ├── llm_service.py          # DashScope 聊天
│       ├── embedding_service.py   # DashScope 嵌入
│       ├── milvus_service.py      # Milvus 连接/入库/检索
│       ├── memory_service.py      # 短期对话记忆（最近3轮）
│       └── summary_service.py     # 项目摘要记忆
├── static/
│   ├── index.html                 # 前端聊天界面
│   └── dev.html                   # 开发者测试面板
├── data/
│   ├── chat_memory.json           # 对话记忆文件
│   └── project_summary.json       # 项目摘要文件
├── .env                           # 环境变量（含 API Key，不提交）
├── .env.example                   # 环境变量模板
├── requirements.txt               # 依赖
├── .gitignore                     # 排除 .venv .env 等
└── CLAUDE.md                      # 本文件
```

## 全部接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | / | 聊天页面 |
| GET | /dev | 开发者测试面板 |
| GET | /health | 健康检查 |
| GET | /status | 5 项服务状态 |
| GET | /summary | 查看项目摘要 |
| POST | /chat | 普通聊天 |
| POST | /embed | 文本转向量 |
| POST | /store_text | 文本入库 |
| POST | /search | 相似检索 |
| POST | /ask | RAG 问答 |
| POST | /summary/update | 更新项目摘要 |

## 启动方式

```bash
cd C:\Users\曾礼凯\OneDrive\Desktop\agent
.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

需要先启动 Docker（Milvus 依赖）。

---

## 技术栈

- **语言**：Python 3.13
- **Web 框架**：FastAPI + Uvicorn
- **LLM**：DashScope（通义千问 qwen-turbo）— OpenAI 兼容接口
- **Embedding**：DashScope text-embedding-v4（维度 1024）
- **向量存储**：Milvus（Docker 本地运行，端口 19530）
- **前端**：纯 HTML + CSS + JS，无框架

---

## 用户偏好

- 用户是计算机初学者，解释要用大白话
- 重要改动后主动存档（git commit）
- Git 存档名用中文，简洁描述做了什么
- 用户用 DeepSeek API 作为 Claude 后端
- 项目根目录：`C:\Users\曾礼凯\OneDrive\Desktop\agent`
