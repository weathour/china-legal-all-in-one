# Third-Party Sources

This bundle vendors upstream snapshots from CSlawyer1985 repositories so the
Codex skill can run locally and preserve source boundaries.

Before publishing this folder as a public repository, verify each upstream
repository's current license terms on GitHub and keep any required license,
notice, attribution, and modification statements.

The top-level MIT license covers only first-party files maintained by this
repository. It should not be interpreted as relicensing upstream snapshots or
external legal-source content.

| Module | Source | Bundled role | License status in this snapshot |
| --- | --- | --- | --- |
| `china-lawyer-analyst` | `https://github.com/CSlawyer1985/china-lawyer-analyst` | Primary PRC legal analysis runtime | No top-level license file found in bundled snapshot |
| `case-type-guide` | `https://github.com/CSlawyer1985/case-type-guide` | Case-type provenance/reference | No top-level license file found in bundled snapshot |
| `contract-review-pro` | `https://github.com/CSlawyer1985/contract-review-pro` | Contract review data and workflow | README badge says MIT; no top-level license file found in bundled snapshot |
| `excellent-judgment-doc-skill` | `https://github.com/CSlawyer1985/excellent-judgment-doc-skill` | Litigation writing and reasoning reference | No top-level license file found in bundled snapshot |
| `claude-for-legal-ZH` | `https://github.com/CSlawyer1985/claude-for-legal-ZH` | Practice-area workflow reference | Bundled `LICENSE` file present |
| `mineru-converter-skill` | `https://github.com/CSlawyer1985/mineru-converter-skill` | PDF ingestion helper | No top-level license file found in bundled snapshot |
| `wechat-article-exporter` | `https://github.com/CSlawyer1985/wechat-article-exporter` | WeChat article ingestion helper | No top-level license file found in bundled snapshot |

Known local modifications:

- `contract-review-pro/scripts/document_generator.py` was patched locally so
  risk-count expressions use valid Python `len(...)` calls during wrapped
  Markdown review generation.

Publication options:

1. Keep `source-repos/` vendored and add verified license/notice files.
2. Convert upstream projects to Git submodules after licenses are verified.
3. Publish only the router and metadata, and fetch upstream modules during setup.

Adopted default:

- Option 3 for the first public release.
- Keep downloaded `source-repos/` module contents ignored by Git.
- Track only `source-repos/README.md` and `source-repos/.gitkeep`.
- Use `scripts/setup_sources.py fetch all` or `china-legal source-modules fetch all`
  for local runtime setup.
