# Open Source Roadmap

## Positioning

China Legal All-in-One should be published as a local, auditable Chinese legal
AI workbench first:

- Codex skill for day-to-day use.
- Python CLI/package for deterministic helper commands.
- Future agent runtime boundary for provider-neutral LLM and legal-source
  connectors.

The public repository's first job is direct skill installation: users should be
able to clone it into `.codex/skills/china-legal-all-in-one`, fetch optional
source modules, run `doctor`, and start using `$china-legal-all-in-one`.

It should not claim to replace lawyers, provide complete law-database coverage,
or produce court-ready conclusions without current-law verification.

## Quality Bar

A public release should satisfy these standards:

- Clear product boundary: skill, CLI, and future agent runtime are separate.
- Reproducible install: documented Python version, dependencies, and smoke tests.
- Source transparency: upstream repositories, license status, and modifications
  are disclosed.
- Verification discipline: current law and citations are checked against primary
  or authoritative sources.
- Minimal runtime surprise: the CLI should return structured JSON for machine
  consumption and avoid hidden network calls unless a command explicitly opts in.
- Contribution path: issues, pull requests, roadmap, and release checks are easy
  for outside maintainers to follow.

## Phase 1: Publishable Skill Repository

Keep the current scope narrow and reliable:

- Preserve the root `SKILL.md` entrypoint.
- Keep routing and stable helper commands in `src/china_legal_all_in_one/`.
- Keep wrapper scripts thin.
- Treat bundled upstream code as a source layer, not as this project's own code.
- Keep tests green with local source snapshots.
- Add open-source governance files before public release.

Exit criteria:

- `python -m unittest discover -s tests` passes.
- `python scripts/china_legal.py doctor` has no missing runtime files.
- Third-party source policy is documented.
- Legal-source connector strategy is documented.
- License and source-vendoring decisions are explicit.

## Phase 2: Legal-Source and Agent Runtime Foundations

Do this before a GUI:

- Add typed output schemas for route, checklist, update, contract review, and
  citation-verification results.
- Add a `SourceConnector` interface for official and commercial legal sources.
- Expand the optional PKULaw MCP/CLI scaffold into real execution behind
  user-provided credentials.
- Expand official-source verification from structured manual-review targets to
  documented retrieval where terms and stability permit.
- Add provider-neutral LLM adapter boundaries for DeepSeek, OpenAI, local models,
  and future model providers.
- Add evaluation fixtures for citation correctness, refusal boundaries, and
  legal-source traceability.

## Phase 3: Agent Product Surface

Only after Phase 2 is stable:

- Matter workspace and document store.
- Draft, review, citation-check, and export workflows.
- Optional GUI or local web app.
- Optional hosted or enterprise deployment.
- Role-based audit logs and data-retention settings.

## Non-Goals

For now, avoid:

- Bundling private credentials or paid legal-source data.
- Scraping official or commercial sites where terms do not permit it.
- Generating final legal opinions without human review.
- Claiming full coverage of current Chinese law.
- Turning context-only upstream modules into runtime adapters without tests.
