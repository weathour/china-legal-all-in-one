# Agent Release Roadmap

## Target Shape

This repository should remain usable in two modes:

1. Codex skill mode: copy or install the repository folder as `china-legal-all-in-one` under `.codex/skills`.
2. Agent runtime mode: install the Python package and call the stable CLI or future service/API layer.

The repository should not flatten upstream projects into one prompt. Keep `source-repos/` as bounded modules and expose stable adapters only when the upstream behavior is deterministic enough to test.

Phase 1 is defined in `phase-one-requirements.md`. Do not add GUI, hosted API, or provider orchestration until Phase 1 acceptance criteria stay green.

## Recommended Layers

```text
SKILL.md / Codex workflow
  -> scripts/china_legal.py compatibility wrapper
  -> src/china_legal_all_in_one/ Python package
     -> CLI and router
     -> capabilities metadata
     -> future adapters
  -> source-repos/ upstream snapshots or submodules
```

## Adapter Policy

Use these capability levels in `references/capabilities.json`:

- `runtime`: deterministic local command is wrapped and tested.
- `runtime-partial`: stable data lookup or intake command exists, but the full workflow still needs Codex reasoning or upstream execution.
- `context`: Codex should read the selected module, not execute a wrapper.
- `ingestion`: wrapper depends on external tools, browser state, account access, or large model/OCR dependencies.
- `reference`: retained for provenance, synchronization, or future expansion.

## Next Development Milestones

1. Keep CLI backward compatible while moving implementation into `src/china_legal_all_in_one/`.
2. Add `doctor` checks for module files, Python dependencies, license readiness, and Git readiness.
3. Add typed output schemas for routed commands before exposing an API.
4. Expand the initial legal-source connector scaffold before adding RAG or agent autonomy.
5. Implement optional PKULaw MCP/CLI execution behind user-provided credentials.
6. Promote official-source verification from manual-verification records to documented source retrieval where terms and stability permit.
7. Add adapter tests before promoting any `context` module to `runtime`.
8. Decide publication strategy for `source-repos/`: vendored snapshots, Git submodules, or setup-time fetch.
9. Verify upstream licenses before public release.

## Legal-Source Boundary

Future agents should call source connectors through typed package interfaces.
They should not scrape or directly embed commercial database output in prompts.
Connector output should include source name, authority tier, URL, retrieval date,
validity status when available, and a confidence or review flag.

## Future API Boundary

Treat the CLI as the first stable contract. A future API or agent service should call the same package functions rather than shelling out to upstream repositories directly.
