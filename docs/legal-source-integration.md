# Legal Source Integration

This project should use local modules for workflow structure and issue spotting,
then use authoritative sources for current law, citations, and court-ready
verification.

## Source Tiers

### Tier 1: Official public sources

Use these for authoritative verification where available:

- National Laws and Regulations Database: `https://flk.npc.gov.cn/`
  - Primary public verification source for the Constitution, laws,
    administrative regulations, supervision regulations, local regulations, and
    judicial interpretations.
  - Treat it as a verification source unless a stable documented API is
    available.
- National Rules Database: `https://www.gov.cn/zhengce/xxgk/gjgzk/`
  - Public source for currently effective departmental rules and local
    government rules.
- State Council administrative regulations database:
  `https://www.gov.cn/zhengce/xzfgk/`
  - Public source for administrative regulations.
- Supreme People's Court and People's Court Case Library:
  `https://www.court.gov.cn/` and `https://rmfyalk.court.gov.cn/`
  - Public authority for Supreme People's Court releases and selected
    authoritative cases, including guiding cases and reference cases.

Official sources should be cited with title, issuing body, document number when
available, effective date, validity status when available, URL, and retrieval
date.

### Tier 2: Commercial or professional sources

PKULaw / Beida Fabao now provides MCP and CLI integration through
`https://mcp.pkulaw.com/`.

Documented capabilities include:

- MCP access for AI clients through a bearer token.
- CLI access through `@pkulaw/mcp-cli` and the `pkulaw-mcp` command.
- Legal regulation retrieval, judicial case retrieval, law-article lookup,
  citation validation, law recognition, and case-number recognition through
  service-specific tools.

Use this source for richer retrieval, semantic search, citation checking, and
professional workflows when the user has a valid subscription and token.

### Tier 3: Secondary commentary

WeChat articles, blog posts, law-firm notes, and academic commentary can help
with issue spotting and argument development. They should not be treated as
primary authority unless independently verified.

## Connector Strategy

Initial scaffold status:

- `src/china_legal_all_in_one/sources/base.py` defines shared source result types.
- `official` returns structured manual-verification targets without hidden network calls.
- `pkulaw` checks whether optional `pkulaw-mcp` and token environment variables are configured.
- `china-legal source ...` exposes status, law search, article lookup, citation verification, and case search entrypoints.

Add connectors as optional adapters, not as hidden dependencies.

Suggested package shape:

```text
src/china_legal_all_in_one/
  sources/
    base.py
    pkulaw.py
    official_web.py
    registry.py
```

Suggested interface:

```python
class SourceConnector:
    name: str
    authority_tier: str

    def search_law(self, query: str, *, jurisdiction: str | None = None) -> list[LegalSourceHit]:
        ...

    def get_article(self, law_title: str, article: str) -> LegalSourceHit:
        ...

    def verify_citation(self, citation: str) -> CitationCheck:
        ...

    def search_case(self, query: str, *, court: str | None = None) -> list[CaseSourceHit]:
        ...
```

Minimum result fields:

- `source`
- `authority_tier`
- `title`
- `issuing_body`
- `document_number`
- `effective_date`
- `status`
- `url`
- `retrieved_at`
- `matched_text`
- `citation`
- `confidence`
- `raw`

## PKULaw MCP / CLI Plan

PKULaw should be optional and credential-driven:

1. User obtains a token from `https://mcp.pkulaw.com/`.
2. User configures the token in their MCP client or environment.
3. The project never commits tokens or paid-source results.
4. CLI wrapper checks for `pkulaw-mcp` before enabling PKULaw commands.
5. Adapter commands return structured JSON and cite source metadata.

Implemented scaffold commands:

```powershell
china-legal source status
china-legal source search-law --provider pkulaw "construction pit warning sign"
china-legal source verify-citation --provider pkulaw "Civil Code Article 1258"
china-legal source search-case --provider pkulaw "deep trench no warning fatal fall"
```

The PKULaw scaffold intentionally does not execute paid-source retrieval yet.
The next adapter step should map the actual `pkulaw-mcp` command contract to the
shared source result schema.

## Official Source Plan

Official sources should start as verification workflows:

1. Generate candidate citations from local modules or user text.
2. Search official sites manually or through documented public interfaces.
3. Normalize the result into a source record.
4. Compare title, article number, validity, date, and issuing body.
5. Report "verified", "not found", "conflict", or "manual review needed".

Avoid scraping-heavy automation until terms, robots restrictions, rate limits,
and source stability are reviewed.

## Answer Discipline

Every current-law answer should separate:

- Local reasoning or issue spotting.
- Retrieved source records.
- Verified citations.
- Unverified assumptions.
- Lawyer-review items.

Citation checks prove that a source exists and matches the retrieved text. They
do not prove the final legal conclusion is correct.
