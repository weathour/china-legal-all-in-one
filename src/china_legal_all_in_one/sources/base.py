"""Common types for legal source connectors."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def retrieved_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class LegalSourceHit:
    source: str
    authority_tier: str
    title: str
    url: str
    retrieved_at: str
    issuing_body: str | None = None
    document_number: str | None = None
    effective_date: str | None = None
    status: str | None = None
    matched_text: str | None = None
    citation: str | None = None
    confidence: str = "manual_review_needed"
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CaseSourceHit:
    source: str
    authority_tier: str
    title: str
    url: str
    retrieved_at: str
    court: str | None = None
    case_number: str | None = None
    case_type: str | None = None
    judgment_date: str | None = None
    matched_text: str | None = None
    citation: str | None = None
    confidence: str = "manual_review_needed"
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CitationCheck:
    source: str
    authority_tier: str
    citation: str
    status: str
    retrieved_at: str
    message: str
    url: str | None = None
    title: str | None = None
    matched_text: str | None = None
    confidence: str = "manual_review_needed"
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SourceUnavailable(RuntimeError):
    """Raised when an optional legal source cannot be used locally."""


class SourceConnector:
    name = "base"
    authority_tier = "unknown"

    def status(self) -> dict[str, Any]:
        return {
            "provider": self.name,
            "authority_tier": self.authority_tier,
            "status": "unknown",
        }

    def search_law(self, query: str, *, jurisdiction: str | None = None) -> list[LegalSourceHit]:
        raise NotImplementedError

    def get_article(self, law_title: str, article: str) -> LegalSourceHit:
        raise NotImplementedError

    def verify_citation(self, citation: str) -> CitationCheck:
        raise NotImplementedError

    def search_case(self, query: str, *, court: str | None = None) -> list[CaseSourceHit]:
        raise NotImplementedError
