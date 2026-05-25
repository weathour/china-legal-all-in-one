# Install as a Codex Skill

This repository is designed to be installed directly under the Codex skills
directory.

## Windows

```powershell
git clone https://github.com/weathour/china-legal-all-in-one `
  "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
cd "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

## macOS / Linux

```bash
git clone https://github.com/weathour/china-legal-all-in-one \
  ~/.codex/skills/china-legal-all-in-one
cd ~/.codex/skills/china-legal-all-in-one
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

## ZIP Install

1. Download the repository ZIP from GitHub.
2. Unzip it as `china-legal-all-in-one`.
3. Move it to `.codex/skills/`.
4. Run:

```powershell
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

## Use in Codex

```text
Use $china-legal-all-in-one to analyze this Chinese legal task:
[facts, contract text, pleading task, or source-verification question]
```

Examples:

```text
Use $china-legal-all-in-one to review this equity transfer contract and list key risks.
```

```text
Use $china-legal-all-in-one to analyze liability allocation for this construction-site injury case.
```

```text
Use $china-legal-all-in-one to draft a plaintiff-side evidence checklist for this loan dispute.
```

## What Gets Installed

- The Codex skill entrypoint: `SKILL.md`
- The local CLI: `scripts/china_legal.py`
- The Python package: `src/china_legal_all_in_one/`
- Release and architecture references
- Optional upstream source modules under `source-repos/` after `fetch all`

## Optional PKULaw MCP

PKULaw / Beida Fabao MCP is not bundled. If you have access, install and
configure it separately, then check status:

```powershell
python scripts/china_legal.py source status --provider pkulaw
```

The skill never commits or stores PKULaw tokens.
