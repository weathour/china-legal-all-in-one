"""Official public-source verification scaffold.

This connector intentionally does not scrape official websites yet. It returns
structured verification targets so Codex or a future browser/MCP adapter can
perform current-law checks without inventing citations.
"""

from __future__ import annotations

from .base import CaseSourceHit, CitationCheck, LegalSourceHit, SourceConnector, retrieved_now


OFFICIAL_SOURCES = [
    {
        "id": "national-laws-regulations",
        "name": "National Laws and Regulations Database",
        "url": "https://flk.npc.gov.cn/",
        "scope": "Constitution, laws, administrative regulations, supervision regulations, local regulations, judicial interpretations.",
    },
    {
        "id": "national-rules",
        "name": "National Rules Database",
        "url": "https://www.gov.cn/zhengce/xxgk/gjgzk/",
        "scope": "Currently effective departmental rules and local government rules.",
    },
    {
        "id": "administrative-regulations",
        "name": "State Council Administrative Regulations Database",
        "url": "https://www.gov.cn/zhengce/xzfgk/",
        "scope": "Administrative regulations.",
    },
]

OFFICIAL_CASE_SOURCES = [
    {
        "id": "supreme-peoples-court",
        "name": "Supreme People's Court",
        "url": "https://www.court.gov.cn/",
        "scope": "Supreme People's Court releases and guidance.",
    },
    {
        "id": "people-court-case-library",
        "name": "People's Court Case Library",
        "url": "https://rmfyalk.court.gov.cn/",
        "scope": "Guiding cases, reference cases, and selected authoritative cases.",
    },
]


class OfficialPublicSourceConnector(SourceConnector):
    name = "official"
    authority_tier = "official-public"

    def status(self) -> dict:
        return {
            "provider": self.name,
            "authority_tier": self.authority_tier,
            "status": "manual-verification",
            "network_access": "not-used-by-scaffold",
            "sources": OFFICIAL_SOURCES + OFFICIAL_CASE_SOURCES,
        }

    def search_law(self, query: str, *, jurisdiction: str | None = None) -> list[LegalSourceHit]:
        retrieved_at = retrieved_now()
        return [
            LegalSourceHit(
                source=source["name"],
                authority_tier=self.authority_tier,
                title=f"Manual law search target: {query}",
                url=source["url"],
                retrieved_at=retrieved_at,
                matched_text="Manual verification required against this official source.",
                confidence="manual_review_needed",
                raw={
                    "source_id": source["id"],
                    "scope": source["scope"],
                    "query": query,
                    "jurisdiction": jurisdiction,
                },
            )
            for source in OFFICIAL_SOURCES
        ]

    def get_article(self, law_title: str, article: str) -> LegalSourceHit:
        retrieved_at = retrieved_now()
        return LegalSourceHit(
            source=OFFICIAL_SOURCES[0]["name"],
            authority_tier=self.authority_tier,
            title=law_title,
            url=OFFICIAL_SOURCES[0]["url"],
            retrieved_at=retrieved_at,
            matched_text=f"Verify article {article} manually in the official database.",
            citation=f"{law_title} Article {article}",
            confidence="manual_review_needed",
            raw={
                "law_title": law_title,
                "article": article,
                "source_scope": OFFICIAL_SOURCES[0]["scope"],
            },
        )

    def verify_citation(self, citation: str) -> CitationCheck:
        retrieved_at = retrieved_now()
        return CitationCheck(
            source="official-public-sources",
            authority_tier=self.authority_tier,
            citation=citation,
            status="manual_review_needed",
            retrieved_at=retrieved_at,
            message="Verify the citation against official public sources before relying on it.",
            raw={"candidate_sources": OFFICIAL_SOURCES + OFFICIAL_CASE_SOURCES},
        )

    def search_case(self, query: str, *, court: str | None = None) -> list[CaseSourceHit]:
        retrieved_at = retrieved_now()
        return [
            CaseSourceHit(
                source=source["name"],
                authority_tier=self.authority_tier,
                title=f"Manual case search target: {query}",
                url=source["url"],
                retrieved_at=retrieved_at,
                court=court,
                matched_text="Manual verification required against this official case source.",
                confidence="manual_review_needed",
                raw={
                    "source_id": source["id"],
                    "scope": source["scope"],
                    "query": query,
                },
            )
            for source in OFFICIAL_CASE_SOURCES
        ]
