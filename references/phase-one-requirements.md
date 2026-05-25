# Phase 1 Requirements

## Goal

Phase 1 makes this repository a concise, installable, and testable Codex skill repository for mainland China legal work. It should be useful today inside Codex while preserving a clean path toward a future agent runtime.

## Product Position

Primary form:

- Codex skill repository.

Secondary form:

- Python CLI/package boundary for future agent development.

Not in Phase 1:

- GUI application.
- Hosted API service.
- DeepSeek/OpenAI/provider orchestration.
- Full autonomous legal agent.
- Full wrappers for every upstream repository.

## Required User Workflows

1. Install or copy the repository as a Codex skill.
2. Ask Codex to route a Chinese legal task to the right local module.
3. Run deterministic helper commands for:
   - module listing
   - task routing
   - case identification
   - checklist generation
   - legal update helper lookup
   - contract type listing
   - contract guide lookup
   - full Markdown contract review
   - capability inspection
   - repository health checks
4. Use local modules for structure and issue spotting.
5. Verify current law, official citations, compensation standards, and court-ready conclusions against official or primary sources.

## Required Architecture

```text
Repository root
  -> SKILL.md                  Codex skill entrypoint
  -> agents/openai.yaml         Codex UI metadata
  -> scripts/china_legal.py     local CLI wrapper
  -> scripts/china_legal_router.py compatibility wrapper
  -> scripts/setup_sources.py   optional upstream source setup wrapper
  -> src/china_legal_all_in_one/
       -> cli.py                shared CLI/router implementation
  -> references/
       -> phase-one-requirements.md
       -> architecture.md
       -> capabilities.json
       -> deduplication.md
       -> agent-release-roadmap.md
       -> modules.json
  -> docs/                      public release, source policy, and legal-source integration guidance
  -> .github/                   CI, issue templates, and PR template
  -> source-repos/              bounded upstream snapshots or future submodules
  -> tests/                     smoke tests
```

Implementation rule:

- Keep one implementation of routing logic in `src/china_legal_all_in_one/`.
- Keep `scripts/` as thin wrappers only.
- Keep upstream projects inside `source-repos/`; do not flatten them into the package.

## Capability Levels

Use `references/capabilities.json` as the source of truth:

- `runtime`: wrapped and tested deterministic local command.
- `runtime-partial`: stable data lookup exists, but the full workflow still needs Codex reasoning or upstream instructions.
- `context`: Codex reads the selected module; no CLI wrapper yet.
- `ingestion`: needs external tools, accounts, OCR, browser state, or service setup.
- `reference`: retained for provenance or synchronization.

## Deduplication Rules

1. Use `china-lawyer-analyst` as the only runtime source for case identification and checklist generation.
2. Keep `case-type-guide` as provenance/reference unless a tested synchronization command is added.
3. Do not duplicate routing logic between package code and wrapper scripts.
4. Do not copy long upstream README content into top-level docs.
5. Top-level docs must have separate roles:
   - `README.md`: human quick start and repository status.
   - `SKILL.md`: Codex operating instructions.
   - `phase-one-requirements.md`: Phase 1 scope and acceptance criteria.
   - `architecture.md`: module boundaries and routing.
   - `deduplication.md`: source overlap decisions.
   - `agent-release-roadmap.md`: future runtime/API/GUI path.
   - `docs/open-source-roadmap.md`: public repository quality bar.
   - `docs/legal-source-integration.md`: official and PKULaw source connector plan.
   - `docs/source-modules.md`: upstream source setup and publication policy.
6. Keep generated caches, build artifacts, virtual environments, and package metadata out of version control.

## Required Commands

```powershell
python scripts/china_legal.py list
python scripts/china_legal.py route "股权转让合同"
python scripts/china_legal.py paths china-lawyer-analyst
python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"
python scripts/china_legal.py checklist --case-id 7 --role neutral --format json
python scripts/china_legal.py update "保证方式" "2020"
python scripts/china_legal.py contract-types
python scripts/china_legal.py contract-guide "股权转让"
python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同"
python scripts/china_legal.py capabilities
python scripts/china_legal.py doctor
```

Optional package command after editable install:

```powershell
china-legal doctor
```

## Acceptance Criteria

Phase 1 is complete when:

1. `quick_validate.py <repo>` returns `Skill is valid!`.
2. `python -m unittest discover -s tests` passes.
3. `python scripts/china_legal.py doctor` reports all required source modules and key files present.
4. `doctor` may warn about missing `.git` or top-level `LICENSE` before publication, but must not report missing runtime files.
5. `route "股权转让合同"` selects `contract-review-pro`.
6. `route "建设工程施工合同纠纷的一审代理意见"` keeps `china-lawyer-analyst` first and includes `excellent-judgment-doc-skill`.
7. Invalid checklist roles are rejected by CLI argument validation.
8. Missing checklist case IDs return structured errors instead of Python tracebacks.
9. `contract-review` generates a legal opinion Markdown file, an annotated contract Markdown file, and a structured JSON summary.
10. No `__pycache__`, virtual environment, `node_modules`, build output, or egg-info directories are required for repository operation.

## Publication Blockers

Before making the GitHub repository public:

1. Review the top-level `LICENSE` and `NOTICE`.
2. Verify upstream license status in `THIRD_PARTY_SOURCES.md`.
3. Keep the adopted setup-time fetch strategy for `source-repos/` unless upstream licenses are fully verified.
4. Confirm public release policy in `docs/third-party-policy.md`.
5. Confirm legal-source verification policy in `docs/legal-source-integration.md`.
6. Initialize Git and run `doctor` again.

## Phase 1 Exit Decision

After Phase 1, do not start GUI work immediately. The next phase should add typed output schemas, adapter boundaries, and provider-neutral agent runtime foundations.
