# StudyMemoryAgent

最小 FastAPI 项目，用于后续扩展记忆和学习功能。

## 启动

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量（按需修改）
cp .env.example .env

# 5. 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 接口

| 方法 | 路径     | 说明          |
|------|---------|--------------|
| GET  | /health | 健康检查       |
| POST | /chat   | DashScope 聊天 |

### GET /health

返回 `{"status":"ok","message":"StudyMemoryAgent is running"}`

### POST /chat

请求：
```json
{"message": "你好，请介绍一下你自己"}
```

返回：
```json
{"answer": "我是通义千问..."}
```
