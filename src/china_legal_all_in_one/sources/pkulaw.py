"""Optional PKULaw / Beida Fabao MCP connector scaffold."""

from __future__ import annotations

import os
import shutil

from .base import CaseSourceHit, CitationCheck, LegalSourceHit, SourceConnector, SourceUnavailable, retrieved_now


TOKEN_ENV_NAMES = ("PKULAW_MCP_TOKEN", "PKULAW_TOKEN")


class PKULawMCPConnector(SourceConnector):
    name = "pkulaw"
    authority_tier = "commercial-professional"

    def _executable(self) -> str | None:
        return shutil.which("pkulaw-mcp")

    def _has_token(self) -> bool:
        return any(os.environ.get(name) for name in TOKEN_ENV_NAMES)

    def status(self) -> dict:
        executable = self._executable()
        has_token = self._has_token()
        if executable and has_token:
            status = "configured"
        elif executable:
            status = "missing-token"
        else:
            status = "missing-cli"
        return {
            "provider": self.name,
            "authority_tier": self.authority_tier,
            "status": status,
            "cli": "pkulaw-mcp",
            "executable_path": executable,
            "token_env_names": TOKEN_ENV_NAMES,
            "has_token": has_token,
            "docs": "https://mcp.pkulaw.com/",
        }

    def _ensure_available(self) -> None:
        status = self.status()
        if status["status"] != "configured":
            raise SourceUnavailable(
                "PKULaw MCP is optional and not configured. Install @pkulaw/mcp-cli "
                "and set PKULAW_MCP_TOKEN or PKULAW_TOKEN before using this provider."
            )

    def search_law(self, query: str, *, jurisdiction: str | None = None) -> list[LegalSourceHit]:
        self._ensure_available()
        return [
            LegalSourceHit(
                source="PKULaw MCP",
                authority_tier=self.authority_tier,
                title=f"PKULaw law search not executed by scaffold: {query}",
                url="https://mcp.pkulaw.com/",
                retrieved_at=retrieved_now(),
                matched_text="Connector scaffold is configured; execution adapter is pending.",
                confidence="adapter_pending",
                raw={"query": query, "jurisdiction": jurisdiction},
            )
        ]

    def get_article(self, law_title: str, article: str) -> LegalSourceHit:
        self._ensure_available()
        return LegalSourceHit(
            source="PKULaw MCP",
            authority_tier=self.authority_tier,
            title=law_title,
            url="https://mcp.pkulaw.com/",
            retrieved_at=retrieved_now(),
            matched_text="Connector scaffold is configured; article lookup execution adapter is pending.",
            citation=f"{law_title} Article {article}",
            confidence="adapter_pending",
            raw={"law_title": law_title, "article": article},
        )

    def verify_citation(self, citation: str) -> CitationCheck:
        self._ensure_available()
        return CitationCheck(
            source="PKULaw MCP",
            authority_tier=self.authority_tier,
            citation=citation,
            status="adapter_pending",
            retrieved_at=retrieved_now(),
            message="PKULaw CLI/token are configured; citation execution adapter is pending.",
            url="https://mcp.pkulaw.com/",
            confidence="adapter_pending",
        )

    def search_case(self, query: str, *, court: str | None = None) -> list[CaseSourceHit]:
        self._ensure_available()
        return [
            CaseSourceHit(
                source="PKULaw MCP",
                authority_tier=self.authority_tier,
                title=f"PKULaw case search not executed by scaffold: {query}",
                url="https://mcp.pkulaw.com/",
                retrieved_at=retrieved_now(),
                court=court,
                matched_text="Connector scaffold is configured; case search execution adapter is pending.",
                confidence="adapter_pending",
                raw={"query": query, "court": court},
            )
        ]
