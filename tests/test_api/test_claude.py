from unittest.mock import MagicMock, patch

import pytest


class TestEnhanceCommunication:
    def test_missing_api_key(self, client):
        resp = client.post(
            "/claude/enhance",
            json={"text": "Test text"},
        )
        assert resp.status_code == 400
        assert "API key required" in resp.json()["detail"]

    @patch("api.routers.claude.claude_service")
    def test_enhance_success(self, mock_service, client):
        mock_service.enhance.return_value = "Enhanced legal text"
        resp = client.post(
            "/claude/enhance",
            json={"text": "Original text", "tone": "formal"},
            headers={"X-Anthropic-Key": "test-key-123"},
        )
        assert resp.status_code == 200
        assert resp.json()["enhanced_text"] == "Enhanced legal text"
        mock_service.enhance.assert_called_once_with(
            text="Original text",
            api_key="test-key-123",
            tone="formal",
            jurisdiction=None,
        )

    @patch("api.routers.claude.claude_service")
    def test_enhance_with_jurisdiction(self, mock_service, client):
        mock_service.enhance.return_value = "Adapted text"
        resp = client.post(
            "/claude/enhance",
            json={"text": "Some text", "jurisdiction": "California"},
            headers={"X-Anthropic-Key": "test-key"},
        )
        assert resp.status_code == 200
        mock_service.enhance.assert_called_once_with(
            text="Some text",
            api_key="test-key",
            tone=None,
            jurisdiction="California",
        )

    @patch("api.routers.claude.claude_service")
    def test_invalid_api_key(self, mock_service, client):
        from api.services.claude_service import ClaudeServiceError

        mock_service.enhance.side_effect = ClaudeServiceError("Invalid Anthropic API key")
        resp = client.post(
            "/claude/enhance",
            json={"text": "Test"},
            headers={"X-Anthropic-Key": "bad-key"},
        )
        assert resp.status_code == 401

    def test_empty_text(self, client):
        resp = client.post(
            "/claude/enhance",
            json={"text": ""},
            headers={"X-Anthropic-Key": "test-key"},
        )
        assert resp.status_code == 422

    def test_invalid_tone(self, client):
        resp = client.post(
            "/claude/enhance",
            json={"text": "Test", "tone": "angry"},
            headers={"X-Anthropic-Key": "test-key"},
        )
        assert resp.status_code == 422
