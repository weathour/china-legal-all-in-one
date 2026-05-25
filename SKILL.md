---
name: china-legal-all-in-one
description: All-in-one orchestration skill for mainland China legal work across CSlawyer1985 repositories. Use for PRC legal analysis, case-type and element checklist generation, contract review, litigation and judgment-document drafting, legal knowledge-base ingestion from PDFs or WeChat articles, and choosing between china-lawyer-analyst, case-type-guide, contract-review-pro, excellent-judgment-doc-skill, claude-for-legal-ZH, mineru-converter-skill, and wechat-article-exporter.
---

# China Legal All-in-One

Use this skill as the top-level router for Chinese legal work. It coordinates the downloaded CSlawyer1985 projects instead of merging them into one opaque prompt.

This is an attorney-assist workflow. For current law, official citations, court-ready conclusions, or high-stakes advice, verify with official sources and state assumptions.

## Source Modules

The local source modules are expected under `source-repos/` inside this skill, near this skill workspace, or at `CHINA_LEGAL_SUITE_ROOT`.

- `china-lawyer-analyst`: general PRC legal analysis, claim-basis analysis, domain modules, judicial interpretation indexes, legal update checks.
- `case-type-guide`: upstream 45-case-type source, six-part adjudication framework, review points, evidence checklists. Runtime is deduped through `china-lawyer-analyst`.
- `contract-review-pro`: contract review workflow, risk tags, gate checks, clause review, legal opinion outputs.
- `excellent-judgment-doc-skill`: judgment-document method, reasoning quality, litigation writing,裁判文书 quality checks.
- `claude-for-legal-ZH`: broader Chinese legal agent/plugin architecture and practice-area workflows.
- `mineru-converter-skill`: PDF-to-Markdown ingestion for legal books, cases, rules, and knowledge-base building.
- `wechat-article-exporter`: WeChat legal article export and knowledge collection.

Read `references/architecture.md` for the integration architecture and routing rules.
Read `references/phase-one-requirements.md` when changing repository scope, release readiness, deduplication policy, or Phase 1 acceptance criteria.
Read `references/modules.json` for bundled module source URLs and runtime roles.
Read `references/capabilities.json` when deciding whether a module is executable runtime, partial runtime, context-only, ingestion, or reference.
Read `references/agent-release-roadmap.md` when working on repository structure or future agent/API publishing.
Read `references/deduplication.md` when deciding whether to remove or re-enable overlapping modules.
Read `docs/legal-source-integration.md` when a task involves official citations, current-law verification, PKULaw MCP, Beida Fabao, or legal-source connectors.
Read `docs/third-party-policy.md` when changing public-release packaging, source vendoring, or upstream redistribution strategy.
Read `docs/source-modules.md` when setting up, fetching, submoduling, or publishing upstream source modules.
Read `docs/install-as-skill.md` when explaining how another user should install this repository as a Codex skill.

## Router Tool

Use `scripts/china_legal.py` to inspect module paths and route a task. `scripts/china_legal_router.py` is kept as a backward-compatible wrapper.

```powershell
python scripts/china_legal.py list
python scripts/china_legal.py route "审查一份股权转让合同并提出修改意见"
python scripts/china_legal.py paths china-lawyer-analyst
```

Useful delegated operations:

```powershell
# Uses china-lawyer-analyst tools
python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"
python scripts/china_legal.py checklist --case-id 7 --role neutral --format markdown
python scripts/china_legal.py update "保证方式" "2020"
python scripts/china_legal.py contract-types
python scripts/china_legal.py contract-guide "股权转让"
python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同" --party "受让方" --focus "股权瑕疵、优先购买权"
python scripts/china_legal.py source status
python scripts/china_legal.py source verify-citation "民法典第一千二百五十八条"
python scripts/china_legal.py source-modules status
python scripts/china_legal.py capabilities
python scripts/china_legal.py doctor
```

The router only chooses and delegates; Codex still reads the selected module files and performs legal reasoning.

## Workflow

1. Route first.
   - Run `route` or apply the routing table in `references/architecture.md`.
   - Run `doctor` first when the user asks about installation, repository readiness, or publishing.
   - Use one primary module and at most two supporting modules for ordinary tasks.

2. Load narrow context.
   - Read each chosen repository's `README.md` or `SKILL.md` only as needed.
   - For `china-lawyer-analyst`, load domain modules and interpretation indexes progressively.
   - For `claude-for-legal-ZH`, prefer the relevant practice-area folder rather than the whole repo.

3. Execute deterministic helpers when useful.
   - Case facts: run `identify`.
   - Concrete litigation/case handling: run `checklist`.
   - Legal update questions: run `update`, then verify official sources if the user asks for current law.
   - Current-law or citation questions: run `source status` and `source verify-citation`; use local modules for issue spotting, then verify against official or primary sources. For PKULaw MCP strategy, read `docs/legal-source-integration.md`.
   - Source setup or publication questions: run `source-modules status`; use `setup_sources.py fetch all` or `source-modules fetch all` only when the user wants to download upstream modules.
   - Contract review intake: run `contract-types` or `contract-guide`.
   - Full contract review: run `contract-review` with `--file` or `--text`; treat generated Markdown files as AI-assisted draft work product requiring lawyer review.

4. Synthesize in a lawyer-facing structure.
   - Facts and assumptions
   - Legal relationship and claim/defense paths
   - Applicable law and verification status
   - Evidence and burden of proof
   - Risks, strategy, and next actions

5. Preserve source boundaries.
   - Do not present method-only repositories as legal authority.
   - Treat `excellent-judgment-doc-skill` as writing/reasoning guidance, not a law source.
   - Treat `wechat-article-exporter` outputs as secondary commentary unless independently verified.

## Output Mode

For user-facing answers, say which module(s) were used and why when it matters. Keep legal conclusions separate from evidence gaps and current-law verification gaps.
