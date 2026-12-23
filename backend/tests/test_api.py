import io
import os
import sys
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from main import app

client = TestClient(app)


def test_health_reports_configuration_flag():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "ai_configured" in data


def test_ocr_without_file_returns_400_when_configured():
    with patch("ocr_api.is_ai_configured", return_value=True):
        response = client.post("/api/ocr/recognize")
    assert response.status_code == 400


def test_ocr_without_key_returns_503():
    with patch("ocr_api.is_ai_configured", return_value=False):
        response = client.post(
            "/api/ocr/recognize",
            files={"image": ("page.jpg", io.BytesIO(b"fake-image"), "image/jpeg")},
        )
    assert response.status_code == 503
    assert response.json()["code"] == "AI_NOT_CONFIGURED"


def test_ocr_success_with_mocked_client():
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="第一章 认识世界"))
    ]
    with patch("ocr_api.is_ai_configured", return_value=True), patch(
        "ocr_api.get_client", return_value=mock_client
    ):
        response = client.post(
            "/api/ocr/recognize",
            files={"image": ("page.jpg", io.BytesIO(b"fake-image"), "image/jpeg")},
        )
    assert response.status_code == 200
    assert response.json()["text"] == "第一章 认识世界"


def test_chat_without_key_returns_503():
    with patch("chat_api.is_ai_configured", return_value=False):
        response = client.post("/api/chat", json={"message": "这一页在讲什么？"})
    assert response.status_code == 503
    assert response.json()["code"] == "AI_NOT_CONFIGURED"


def test_chat_success_with_mocked_client():
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="这一页介绍了深度学习的基本概念。"))
    ]
    with patch("chat_api.is_ai_configured", return_value=True), patch(
        "chat_api.get_client", return_value=mock_client
    ):
        response = client.post(
            "/api/chat",
            json={
                "message": "这一页在讲什么？",
                "page_content": "深度学习是机器学习的一个分支。",
                "page_number": 1,
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert "深度学习" in data["content"]
    assert data["references"][0]["pageNumber"] == 1
