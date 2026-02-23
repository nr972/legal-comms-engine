from typing import Any

import httpx


class APIClient:
    """HTTP client wrapper for calling the FastAPI backend."""

    def __init__(self, base_url: str = "http://localhost:8000") -> None:
        self.base_url = base_url.rstrip("/")

    def _headers(self, api_key: str | None = None) -> dict[str, str]:
        headers: dict[str, str] = {}
        if api_key:
            headers["X-Anthropic-Key"] = api_key
        return headers

    def health_check(self) -> bool:
        try:
            resp = httpx.get(f"{self.base_url}/health", timeout=5.0)
            return resp.status_code == 200
        except httpx.ConnectError:
            return False

    def list_templates(self) -> list[dict]:
        resp = httpx.get(f"{self.base_url}/templates", timeout=10.0)
        resp.raise_for_status()
        return resp.json()

    def get_template_schema(self, type_key: str) -> dict:
        resp = httpx.get(f"{self.base_url}/templates/{type_key}/schema", timeout=10.0)
        resp.raise_for_status()
        return resp.json()

    def generate_communication(
        self,
        communication_type: str,
        fields: dict[str, Any],
        author: str,
        recipient: str | None = None,
    ) -> dict:
        resp = httpx.post(
            f"{self.base_url}/communications/generate",
            json={
                "communication_type": communication_type,
                "fields": fields,
                "author": author,
                "recipient": recipient,
            },
            timeout=30.0,
        )
        resp.raise_for_status()
        return resp.json()

    def download_communication(self, comm_id: str) -> tuple[bytes, str]:
        """Download a generated document. Returns (file_bytes, filename)."""
        resp = httpx.get(
            f"{self.base_url}/communications/{comm_id}/download",
            timeout=30.0,
        )
        resp.raise_for_status()
        filename = "document.docx"
        cd = resp.headers.get("content-disposition", "")
        if "filename=" in cd:
            filename = cd.split("filename=")[1].strip('"')
        return resp.content, filename

    def list_communications(self, **filters) -> dict:
        params = {k: v for k, v in filters.items() if v is not None}
        resp = httpx.get(
            f"{self.base_url}/communications",
            params=params,
            timeout=10.0,
        )
        resp.raise_for_status()
        return resp.json()

    def update_status(self, comm_id: str, status: str) -> dict:
        resp = httpx.patch(
            f"{self.base_url}/communications/{comm_id}/status",
            params={"status": status},
            timeout=10.0,
        )
        resp.raise_for_status()
        return resp.json()

    def enhance_text(
        self,
        text: str,
        api_key: str,
        tone: str | None = None,
        jurisdiction: str | None = None,
    ) -> str:
        resp = httpx.post(
            f"{self.base_url}/claude/enhance",
            json={"text": text, "tone": tone, "jurisdiction": jurisdiction},
            headers=self._headers(api_key),
            timeout=60.0,
        )
        resp.raise_for_status()
        return resp.json()["enhanced_text"]
