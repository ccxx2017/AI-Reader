import base64

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from ai_client import OCR_MODEL, get_client, is_ai_configured

router = APIRouter()


async def _read_upload(file: UploadFile | None, image: UploadFile | None) -> tuple[bytes, str]:
    upload = file or image
    if upload is None:
        raise ValueError("缺少图片文件")
    img_bytes = await upload.read()
    if not img_bytes:
        raise ValueError("图片内容为空")
    content_type = upload.content_type or "image/jpeg"
    return img_bytes, content_type


async def _recognize(file: UploadFile | None, image: UploadFile | None):
    if not is_ai_configured():
        return JSONResponse(
            {
                "text": "",
                "error": "未配置 QWEN_API_KEY，无法使用云端识别。",
                "code": "AI_NOT_CONFIGURED",
            },
            status_code=503,
        )

    try:
        img_bytes, content_type = await _read_upload(file, image)
    except ValueError as exc:
        return JSONResponse({"text": "", "error": str(exc)}, status_code=400)

    img_base64 = base64.b64encode(img_bytes).decode()
    try:
        completion = get_client().chat.completions.create(
            model=OCR_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": f"data:{content_type};base64,{img_base64}",
                            "min_pixels": 28 * 28 * 4,
                            "max_pixels": 28 * 28 * 1280,
                        },
                        {"type": "text", "text": "Read all the text in the image."},
                    ],
                }
            ],
        )
        result_text = completion.choices[0].message.content or ""
        return JSONResponse({"text": result_text, "source": "qwen"})
    except Exception as exc:
        return JSONResponse(
            {"text": "", "error": f"识别失败: {exc}", "code": "OCR_FAILED"},
            status_code=500,
        )


@router.post("/api/ocr/upload")
async def ocr_upload(
    file: UploadFile | None = File(None),
    image: UploadFile | None = File(None),
):
    return await _recognize(file, image)


@router.post("/api/ocr/recognize")
async def ocr_recognize(
    file: UploadFile | None = File(None),
    image: UploadFile | None = File(None),
):
    return await _recognize(file, image)
