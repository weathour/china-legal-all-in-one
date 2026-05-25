# Release Checklist

Use this checklist before publishing a GitHub release or making the repository
public.

## Repository

- [ ] Choose a top-level project license.
- [ ] Confirm whether `source-repos/` is vendored, submodules, or setup-time
      fetch.
- [ ] Confirm `source-repos/` downloaded contents are not tracked unless
      upstream licenses are verified.
- [ ] Run `python scripts/setup_sources.py status`.
- [ ] Confirm every upstream source license and attribution requirement.
- [ ] Keep third-party code separate from this project's own package code.
- [ ] Run the unit tests.
- [ ] Run the skill validator.
- [ ] Run `python scripts/china_legal.py doctor`.
- [ ] Confirm no caches, virtual environments, build output, or generated review
      reports are committed.

## Documentation

- [ ] README opens with direct Codex skill installation instructions.
- [ ] `docs/install-as-skill.md` matches the current install flow.
- [ ] README explains the product boundary and quick start.
- [ ] `SKILL.md` stays concise and points to references only when needed.
- [ ] `THIRD_PARTY_SOURCES.md` is up to date.
- [ ] `docs/third-party-policy.md` reflects the release strategy.
- [ ] `docs/legal-source-integration.md` reflects current connector status.
- [ ] Legal disclaimer is visible.
- [ ] Security contact and vulnerability process are documented.

## Legal and Safety

- [ ] The project does not present itself as a substitute for a lawyer.
- [ ] Current-law answers require official or primary-source verification.
- [ ] Paid-source integrations require user credentials and do not bundle data.
- [ ] Example outputs are labeled as research drafts or work product.
- [ ] Citation verification distinguishes source retrieval from legal conclusion.

## CI

- [ ] GitHub Actions runs on pull requests.
- [ ] CI installs dependencies from `requirements.txt`.
- [ ] CI runs `python -m unittest discover -s tests`.
- [ ] CI runs representative CLI smoke commands.
- [ ] CI fetches or otherwise provides source modules before tests that require
      upstream runtime data.
- [ ] CI treats `doctor` warnings separately from runtime failures.

## Versioning

- [ ] Update `src/china_legal_all_in_one/__init__.py`.
- [ ] Update `pyproject.toml`.
- [ ] Tag the release only after tests and release checks pass.
