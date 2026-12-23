from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ai_client import CHAT_MODEL, get_client, is_ai_configured

router = APIRouter()

SYSTEM_PROMPT = """你是一名AI阅读助手。请根据读者当前正在阅读的页面内容回答问题。
要求：
1. 优先依据页面原文解释概念、段落和术语。
2. 可以补充必要的背景知识，但要区分“书中内容”和“补充说明”。
3. 如果页面内容不足以回答，请明确说明，并给出你能确定的部分。
4. 使用简体中文，条理清楚，避免空泛套话。
5. 回答时可以引用页面中的关键句子。"""


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    page_content: str = ""
    page_number: int | None = None
    selection: str = ""
    history: list[ChatMessage] = Field(default_factory=list)
    style: str = "balanced"


def _build_user_prompt(payload: ChatRequest) -> str:
    parts = []
    if payload.page_number:
        parts.append(f"当前页码：第{payload.page_number}页")
    if payload.page_content.strip():
        parts.append("当前页面内容：\n" + payload.page_content.strip()[:6000])
    else:
        parts.append("当前没有可用的页面内容。")
    if payload.selection.strip():
        parts.append("读者选中的文本：\n" + payload.selection.strip()[:1500])
    style_hint = {
        "concise": "请用更简洁的方式回答。",
        "detailed": "请给出更详细的解释，并补充例子。",
        "simple": "请用更浅显的语言解释。",
    }.get(payload.style, "请用适中的篇幅回答。")
    parts.append(style_hint)
    parts.append("读者的问题：\n" + payload.message.strip())
    return "\n\n".join(parts)


@router.post("/api/chat")
async def chat(payload: ChatRequest):
    if not is_ai_configured():
        return JSONResponse(
            {
                "content": "",
                "error": "未配置 QWEN_API_KEY，无法进行AI问答。请在后端环境变量中设置密钥后重试。",
                "code": "AI_NOT_CONFIGURED",
            },
            status_code=503,
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in payload.history[-12:]:
        role = item.role if item.role in {"user", "assistant"} else "user"
        if item.content.strip():
            messages.append({"role": role, "content": item.content.strip()[:4000]})
    messages.append({"role": "user", "content": _build_user_prompt(payload)})

    try:
        completion = get_client().chat.completions.create(
            model=CHAT_MODEL,
            messages=messages,
        )
        content = completion.choices[0].message.content or ""
        references = []
        if payload.page_content.strip():
            snippet = payload.selection.strip() or payload.page_content.strip()[:80]
            references.append(
                {
                    "pageNumber": payload.page_number or 1,
                    "text": snippet,
                    "context": "来自当前阅读页面",
                }
            )
        return {"content": content, "references": references, "source": "qwen"}
    except Exception as exc:
        return JSONResponse(
            {"content": "", "error": f"问答失败: {exc}", "code": "CHAT_FAILED"},
            status_code=500,
        )
