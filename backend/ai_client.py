import os
from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
OCR_MODEL = os.getenv("QWEN_OCR_MODEL", "qwen-vl-ocr")
CHAT_MODEL = os.getenv("QWEN_CHAT_MODEL", "qwen-plus")


def get_api_key() -> str | None:
    key = os.getenv("QWEN_API_KEY")
    if key and key.strip():
        return key.strip()
    return None


def get_base_url() -> str:
    url = os.getenv("QWEN_BASE_URL")
    if url and url.strip():
        return url.strip()
    return DEFAULT_BASE_URL


def is_ai_configured() -> bool:
    return get_api_key() is not None


@lru_cache(maxsize=1)
def get_client() -> OpenAI:
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("QWEN_API_KEY is not configured")
    return OpenAI(api_key=api_key, base_url=get_base_url())
