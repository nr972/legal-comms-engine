from unittest.mock import MagicMock, patch

import pytest

from api.services.claude_service import ClaudeService, ClaudeServiceError


class TestClaudeService:
    @patch("api.services.claude_service.anthropic.Anthropic")
    def test_enhance_basic(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="Enhanced text")]
        mock_client.messages.create.return_value = mock_message

        service = ClaudeService()
        result = service.enhance(text="Original text", api_key="test-key")

        assert result == "Enhanced text"
        mock_anthropic_cls.assert_called_once_with(api_key="test-key")
        call_kwargs = mock_client.messages.create.call_args[1]
        assert "Original text" in call_kwargs["messages"][0]["content"]

    @patch("api.services.claude_service.anthropic.Anthropic")
    def test_enhance_with_tone(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="Firm text")]
        mock_client.messages.create.return_value = mock_message

        service = ClaudeService()
        service.enhance(text="Some text", api_key="key", tone="firm")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert "firm" in call_kwargs["messages"][0]["content"].lower()

    @patch("api.services.claude_service.anthropic.Anthropic")
    def test_enhance_with_jurisdiction(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text="UK text")]
        mock_client.messages.create.return_value = mock_message

        service = ClaudeService()
        service.enhance(text="Some text", api_key="key", jurisdiction="United Kingdom")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert "United Kingdom" in call_kwargs["messages"][0]["content"]

    @patch("api.services.claude_service.anthropic.Anthropic")
    def test_invalid_api_key(self, mock_anthropic_cls):
        import anthropic

        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.side_effect = anthropic.AuthenticationError(
            message="Invalid API key",
            response=MagicMock(status_code=401),
            body={"error": {"message": "Invalid API key"}},
        )

        service = ClaudeService()
        with pytest.raises(ClaudeServiceError, match="Invalid Anthropic API key"):
            service.enhance(text="Test", api_key="bad-key")

    @patch("api.services.claude_service.anthropic.Anthropic")
    def test_api_error(self, mock_anthropic_cls):
        import anthropic

        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.side_effect = anthropic.APIError(
            message="Server error",
            request=MagicMock(),
            body=None,
        )

        service = ClaudeService()
        with pytest.raises(ClaudeServiceError, match="Anthropic API error"):
            service.enhance(text="Test", api_key="key")
