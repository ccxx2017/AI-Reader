from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_client import CHAT_MODEL, OCR_MODEL, is_ai_configured
from chat_api import router as chat_router
from ocr_api import router as ocr_router

app = FastAPI(title="AI阅读助手后端")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ocr_router)
app.include_router(chat_router)


@app.get("/")
def root():
    return {"message": "AI阅读助手后端已启动"}


@app.get("/api/health")
def health():
    configured = is_ai_configured()
    return {
        "status": "ok",
        "ai_configured": configured,
        "ocr_model": OCR_MODEL,
        "chat_model": CHAT_MODEL,
        "ocr_fallback": "frontend-tesseract",
    }


# 启动命令：uvicorn main:app --reload --host 0.0.0.0 --port 8000
