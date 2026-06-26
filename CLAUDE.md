# CLAUDE.md — 项目长期记忆

> 每次完成重要改动后更新此文件。下次打开项目时，Claude 会先读取此文件了解进度。

---

## 项目目标

StudyMemoryAgent — 学习记忆代理，帮助管理学习过程中的知识点记忆和复习。

---

## 当前进度

<!-- 最近一次在做什么？做到哪了？ -->

- **会话开始时间**：2026-06-26
- **当前状态**：FastAPI 骨架完成，已接入 DashScope 聊天（POST /chat）、Embedding（POST /embed）、Milvus 入库（POST /store_text），带前端聊天页面。

---

## 已完成

<!-- 已完成的重要里程碑 -->

- [x] 创建 CLAUDE.md 作为项目长期记忆文件
- [x] 配置用户级记忆（`read-claude-md`），确保每次新会话自动读取 CLAUDE.md
- [x] 约定：重要改动后 Claude 主动更新 CLAUDE.md，无需用户提醒
- [x] 初始化 StudyMemoryAgent：app/main.py、requirements.txt、.env.example、README.md
- [x] 接入 DashScope 聊天：app/services/llm_service.py、POST /chat
- [x] 前端聊天页面：static/index.html、GET /
- [x] 接入 DashScope Embedding：app/services/embedding_service.py、POST /embed
- [x] 接入 Milvus 向量库与文本入库：app/services/milvus_service.py、POST /store_text
- [x] Milvus 相似文本检索：POST /search
- [x] RAG 问答：POST /ask（检索 + 大模型回答）
- [x] 短期对话记忆：app/services/memory_service.py（最近 3 轮）

---

## 遇到的问题

<!-- 阻塞问题、技术难点、待解决的疑问 -->

暂无。

---

## 下一步计划

<!-- 接下来准备做什么？优先级排序 -->

1. 设计记忆存储方案（暂不接 Milvus，可先用内存/JSON）
2. 实现基本的"记一条 / 搜一条" API

---

## 技术栈 & 偏好

- **语言**：Python 3.11+
- **Web 框架**：FastAPI + Uvicorn
- **LLM**：DashScope（通义千问）— 通过 OpenAI 兼容接口调用
- **向量存储**：Milvus（暂未接入）
- **环境变量**：python-dotenv

---

## 备注

<!-- 其他需要记住的信息 -->

- 用户使用 DeepSeek API 作为后端。
- 项目根目录：`C:\Users\曾礼凯\OneDrive\Desktop\agent`
