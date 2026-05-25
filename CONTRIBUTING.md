# Contributing

Thank you for helping improve China Legal All-in-One.

## Development Setup

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
python -m unittest discover -s tests
python scripts/china_legal.py doctor
```

## Contribution Rules

- Keep routing logic in `src/china_legal_all_in_one/`.
- Keep `scripts/` as thin wrappers.
- Do not flatten upstream repositories into first-party package code.
- Add tests for new runtime adapters.
- Do not commit credentials, paid-source results, private matter files, or
  generated legal work product.
- For current-law features, include source metadata and verification status.
- For upstream source changes, update `THIRD_PARTY_SOURCES.md`.

## Pull Request Expectations

Each pull request should explain:

- User problem solved.
- Commands or APIs changed.
- Tests run.
- Third-party source or license impact.
- Legal-source verification behavior, if relevant.

## Legal-Safety Expectations

Do not add features that present AI output as final legal advice. New workflows
should preserve human review, source traceability, and current-law verification.
