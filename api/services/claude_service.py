import anthropic


class ClaudeServiceError(Exception):
    pass


SYSTEM_PROMPT = """You are a legal communications specialist. Your role is to refine \
legal communications for tone, clarity, and jurisdiction-specific requirements. \
You must:
- Preserve all factual content and legal terms of art
- Never add fabricated facts, dates, or names
- Maintain the document's legal enforceability
- Adapt language to the specified jurisdiction's conventions if provided
- Return only the refined text, no explanations or metadata"""


class ClaudeService:
    """Handles Claude API interactions. Stateless — creates a client per call."""

    def enhance(
        self,
        text: str,
        api_key: str,
        tone: str | None = None,
        jurisdiction: str | None = None,
    ) -> str:
        """Enhance legal text using Claude for tone and jurisdiction adaptation."""
        user_prompt_parts = [f"Refine the following legal communication:\n\n{text}"]

        if tone:
            user_prompt_parts.append(f"\nAdjust the tone to be: {tone}")
        if jurisdiction:
            user_prompt_parts.append(
                f"\nAdapt language and conventions for the jurisdiction: {jurisdiction}"
            )

        try:
            client = anthropic.Anthropic(api_key=api_key)
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": "\n".join(user_prompt_parts)}],
            )
            return message.content[0].text
        except anthropic.AuthenticationError as e:
            raise ClaudeServiceError("Invalid Anthropic API key") from e
        except anthropic.APIError as e:
            raise ClaudeServiceError(f"Anthropic API error: {e}") from e
