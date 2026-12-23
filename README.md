# AI阅读助手

通过摄像头或上传图片识别书籍页面，再结合当前页内容进行问答。

## 启动后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn openai python-dotenv python-multipart pydantic pytest httpx
cp .env.example .env
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

在 `.env` 中填写 `QWEN_API_KEY` 后，识别和问答会走通义千问。未配置密钥时，前端会改用本地文字识别；问答会提示需要配置密钥。

## 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 `http://localhost:3000`。开发服务器会把 `/api` 代理到 `http://127.0.0.1:8000`。

## 使用方式

1. 在左侧系统状态中拍照，或上传一页书籍图片。
2. 识别完成后，中间区域会显示该页文字。
3. 在右侧向助手提问，回答会依据当前页内容。

## 测试

```bash
cd backend
pytest
```
