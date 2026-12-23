# AI阅读助手后端

FastAPI 服务，提供页面识别和阅读问答接口。

## 启动

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn openai python-dotenv python-multipart pydantic
cp .env.example .env
# 编辑 .env，填入 QWEN_API_KEY
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

未配置 `QWEN_API_KEY` 时，健康检查仍可用；云端识别和问答会返回 503。前端在这种情况下会改用本地文字识别，问答会提示需要配置密钥。

## 接口

- `GET /api/health`：服务状态
- `POST /api/ocr/recognize`：上传图片识别文字，字段名 `image` 或 `file`
- `POST /api/ocr/upload`：与上一接口相同，兼容旧路径
- `POST /api/chat`：基于当前页面内容回答问题
