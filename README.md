# China Legal All-in-One

[English](README.md) | [中文](README.zh-CN.md)

China Legal All-in-One is a local Codex skill and Python CLI workbench for
mainland China legal workflows. It helps Codex route legal tasks, use local
legal workflow modules, run deterministic helper commands, and keep current-law
verification separate from AI reasoning.

This repository is meant to be installed directly as a Codex skill.

> Attorney-assist only. This project does not provide legal services or replace
> review by a qualified lawyer. Current law, official citations, compensation
> standards, and court-ready conclusions must be verified against official or
> primary sources.

## Quick Install

Windows PowerShell:

```powershell
git clone https://github.com/weathour/china-legal-all-in-one `
  "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
cd "$env:USERPROFILE\.codex\skills\china-legal-all-in-one"
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

macOS / Linux:

```bash
git clone https://github.com/weathour/china-legal-all-in-one \
  ~/.codex/skills/china-legal-all-in-one
cd ~/.codex/skills/china-legal-all-in-one
python -m pip install -r requirements.txt
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
```

Then use it in Codex:

```text
Use $china-legal-all-in-one to review this equity transfer contract:
[paste contract text]
```

ZIP install is also supported: download the repository ZIP, unzip it as
`china-legal-all-in-one`, move it to `.codex/skills/`, then run the dependency,
source setup, and `doctor` commands above.

## What It Does

| Workflow | How to use it | Status |
| --- | --- | --- |
| Route Chinese legal tasks | `python scripts/china_legal.py route "股权转让合同"` | Ready |
| List modules | `python scripts/china_legal.py list` | Ready |
| Identify case type | `python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"` | Ready after source setup |
| Generate evidence/checklist | `python scripts/china_legal.py checklist --case-id 7 --role neutral` | Ready after source setup |
| Check legal update hints | `python scripts/china_legal.py update "保证方式" "2020"` | Ready after source setup; verify officially |
| List contract types | `python scripts/china_legal.py contract-types` | Ready after source setup |
| Get contract review guide | `python scripts/china_legal.py contract-guide "股权转让"` | Ready after source setup |
| Run Markdown contract review | `python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同"` | Ready after source setup |
| Prepare official citation verification | `python scripts/china_legal.py source verify-citation "民法典第一千二百五十八条"` | Ready; manual verification scaffold |
| Check optional PKULaw MCP readiness | `python scripts/china_legal.py source status --provider pkulaw` | Optional external setup |
| Fetch upstream source modules | `python scripts/china_legal.py source-modules fetch all` | Ready; requires Git |
| Check repository health | `python scripts/china_legal.py doctor` | Ready |

## How It Works

The repository has three layers:

1. Codex skill layer: `SKILL.md`, `agents/openai.yaml`, `references/`, and
   skill-oriented instructions.
2. Local runtime layer: `scripts/china_legal.py` and
   `src/china_legal_all_in_one/`.
3. Optional source module layer: upstream legal workflow projects downloaded
   into `source-repos/` by `scripts/setup_sources.py`.

The public repository does not track full upstream snapshots by default. This
keeps the open-source release lightweight and avoids relicensing upstream
projects whose licenses still need verification.

## Source Modules

Run this once after checkout:

```powershell
python scripts/setup_sources.py fetch all
```

It downloads the upstream modules listed in `references/modules.json`.

| Module | Role |
| --- | --- |
| `china-lawyer-analyst` | General PRC legal analysis, case identification, checklist generation, legal update helper |
| `case-type-guide` | Case-type provenance/reference; runtime deduped through `china-lawyer-analyst` |
| `contract-review-pro` | Contract review, risk tags, clause review, Markdown legal opinion output |
| `excellent-judgment-doc-skill` | Judgment-document and litigation writing quality guidance |
| `claude-for-legal-ZH` | Broader Chinese legal practice-area workflow reference |
| `mineru-converter-skill` | PDF-to-Markdown ingestion helper |
| `wechat-article-exporter` | WeChat legal article ingestion helper; treat as secondary commentary |

## Legal Sources and MCP

This repository does not bundle an MCP server and does not include paid legal
database content.

It includes connector scaffolds:

- `official`: returns structured manual-verification targets for official public
  sources such as the National Laws and Regulations Database, National Rules
  Database, Supreme People's Court, and People's Court Case Library.
- `pkulaw`: checks whether optional PKULaw / Beida Fabao MCP CLI and token
  environment variables are configured.

PKULaw MCP is optional. Users must install and configure it separately if they
have access:

```powershell
python scripts/china_legal.py source status --provider pkulaw
```

## Common Commands

```powershell
python scripts/china_legal.py list
python scripts/china_legal.py route "建设工程施工合同纠纷的一审代理意见"
python scripts/china_legal.py identify "我借给朋友10万元，他一直不还"
python scripts/china_legal.py checklist --case-id 7 --role neutral --format markdown
python scripts/china_legal.py contract-guide "股权转让"
python scripts/china_legal.py contract-review --file .\contract.txt --name "股权转让合同"
python scripts/china_legal.py source verify-citation "民法典第一千二百五十八条"
python scripts/china_legal.py capabilities
python scripts/china_legal.py doctor
```

Package-style usage:

```powershell
python -m pip install -e .
china-legal doctor
china-legal route "审查一份股权转让合同并输出风险清单"
```

## Repository Layout

```text
SKILL.md                         Codex skill entrypoint
agents/openai.yaml               Codex UI metadata
scripts/china_legal.py           Main CLI wrapper
scripts/setup_sources.py         Optional upstream source setup
src/china_legal_all_in_one/      Python package implementation
references/                      Architecture, capabilities, roadmap, module manifest
docs/                            Installation, source policy, legal-source integration
source-repos/                    Local source-module directory; contents ignored by default
tests/                           Smoke tests
```

## Validation

```powershell
python scripts/china_legal.py doctor
python -m unittest discover -s tests
```

For Codex skill validation, use the Codex skill validator if available:

```powershell
python <path-to-quick_validate.py> .
```

## License and Third-Party Sources

First-party project code is MIT licensed. Upstream modules, external legal
databases, official legal-source content, commercial legal-source results, and
user matter files are not relicensed by this repository.

Before redistributing upstream source contents, review:

- `THIRD_PARTY_SOURCES.md`
- `docs/third-party-policy.md`
- `docs/source-modules.md`
