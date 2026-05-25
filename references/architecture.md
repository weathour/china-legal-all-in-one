# China Legal All-in-One Architecture

## Purpose

Build one local Chinese legal workbench by orchestrating related repositories rather than flattening them into one large prompt.

Phase 1 requirements live in `phase-one-requirements.md`. This file should stay focused on architecture and module boundaries.

## Layered Architecture

```text
User task
  -> SKILL.md / scripts/china_legal.py / china_legal_all_in_one package
     -> china-legal-all-in-one router
     -> analysis core
        china-lawyer-analyst
        case-type-guide (reference/provenance; runtime deduped through china-lawyer-analyst)
     -> vertical task modules
        contract-review-pro
        excellent-judgment-doc-skill
     -> platform/practice-area modules
        claude-for-legal-ZH
     -> ingestion modules
        mineru-converter-skill
        wechat-article-exporter
```

## Routing Table

| User intent | Primary module | Supporting modules |
| --- | --- | --- |
| General PRC legal question | `china-lawyer-analyst` | `claude-for-legal-ZH` for practice-area workflow |
| Case facts, liability, claim basis | `china-lawyer-analyst` | `case-type-guide` for provenance/expansion only |
| Case type, review points, evidence checklist | `china-lawyer-analyst` | `case-type-guide` as upstream reference |
| Contract review or redline | `contract-review-pro` | `china-lawyer-analyst` for law/domain checks |
| Litigation strategy, pleadings, trial analysis | `china-lawyer-analyst` | `excellent-judgment-doc-skill` for reasoning/writing quality |
| Judgment document drafting/evaluation | `excellent-judgment-doc-skill` | `china-lawyer-analyst` for current-law verification |
| Privacy, employment, corporate, product, IP workflow | `claude-for-legal-ZH` | `china-lawyer-analyst` for core law |
| PDF legal source ingestion | `mineru-converter-skill` | target knowledge module after conversion |
| WeChat legal article collection | `wechat-article-exporter` | verification with official sources |

## Repository Modes

- Codex skill mode: root-level `SKILL.md` remains the skill entrypoint, with `scripts/` and `references/` as bundled resources.
- Python CLI mode: `src/china_legal_all_in_one/` contains the package implementation and exposes the `china-legal` entrypoint through `pyproject.toml`.
- Future agent runtime mode: agents should call the package/CLI boundary, not upstream repositories directly.

## Module Boundaries

### china-lawyer-analyst

Role: legal analysis hub.

Use for:

- claim-basis/request-right analysis
- IRAC and civil-law methodology
- domain modules
- judicial interpretation indexes
- update checks

Do not treat it as a full official statute database. Verify current law when precision matters.

### case-type-guide

Role: case-type and element engine.

Use for:

- identifying one of the supported case types
- six-part court review framework
- evidence checklist and reinforcement suggestions

It is highly overlapping with `china-lawyer-analyst`; use `china-lawyer-analyst` wrappers as the active runtime because the latter already embeds the case-type database and toolchain.

Deduplication rule:

- Runtime case identification: `china-lawyer-analyst/tools/case_identifier.py`
- Runtime checklist generation: `china-lawyer-analyst/tools/checklist_generator.py`
- Runtime database: `china-lawyer-analyst/data/case_types.db`
- `case-type-guide` remains available for provenance, expansion scripts, graph/QA utilities, and future synchronization checks.

### contract-review-pro

Role: specialized contract review.

Use for:

- contract validity and party authority gate checks
- risk tags and six-dimensional risk evaluation
- clause-level review and redline/comment strategy
- legal opinion style outputs

Deterministic router helpers:

- `contract-types`: list supported contract categories from `contract-review-pro/data/contract_types.csv`.
- `contract-guide <type>`: return the matching contract type, review checklist rows, risk templates, and clause standards for intake and scoping.
- `contract-review`: run the bundled full Markdown review workflow and generate legal opinion / annotated contract drafts.

The full review wrapper uses `contract-review-pro` as a deterministic local workflow. Generated Markdown files are AI-assisted draft work product and still require current-law and lawyer review before external use.

### excellent-judgment-doc-skill

Role: legal writing and judgment reasoning method.

Use for:

- judgment-document generation guidance
- reasoning quality review
- litigation writing structure

Do not use it as a source of current law or case authority.

### claude-for-legal-ZH

Role: broader practice-area platform.

Use for:

- commercial legal workflow
- privacy/data compliance
- corporate/M&A
- employment
- IP
- regulatory and AI governance
- law student and legal clinic workflows

Prefer its practice-area folder over loading the whole repository.

### mineru-converter-skill

Role: source ingestion.

Use for PDF-to-Markdown conversion before adding legal books, cases, or rules to the knowledge base.

### wechat-article-exporter

Role: secondary commentary ingestion.

Use for exporting WeChat legal articles into Markdown/JSON. Treat outputs as commentary unless verified against official law or court sources.

## Current-Law Rule

For any request involving "latest", "current", "2026", statute validity, compensation standards, court-ready citations, medical/legal/financial stakes, or official source requirements:

1. Use local modules for structure and issue spotting.
2. Verify with official or primary sources.
3. Label local heuristics separately from verified law.

## Default Answer Shape

For legal analysis:

1. Used modules
2. Facts and assumptions
3. Legal relationship
4. Claim/defense path
5. Applicable law and verification status
6. Evidence checklist
7. Risk allocation
8. Next actions

For tool/integration tasks:

1. Selected module
2. Required inputs
3. Commands or files to use
4. Expected outputs
5. Known limitations
