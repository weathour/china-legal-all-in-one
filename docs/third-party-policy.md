# Third-Party Source Policy

This repository coordinates external legal projects and data sources. It should
make those boundaries visible instead of blending all material into one opaque
codebase.

## Source Categories

### First-party project code

These files are maintained by this project:

- `SKILL.md`
- `agents/`
- `scripts/`
- `src/`
- `references/`
- `docs/`
- `tests/`
- GitHub workflow and contribution files

The top-level project license applies only to first-party project code unless a
file says otherwise.

### Bundled upstream snapshots

The `source-repos/` directory contains upstream snapshots used for local
operation and provenance. These snapshots keep their own license status and
attribution requirements.

Before a public release, choose one strategy:

1. Vendored snapshots: keep `source-repos/`, preserve upstream notices, and
   document any modifications.
2. Git submodules: keep upstream history and make license ownership clearer.
3. Setup-time fetch: publish the router and fetch upstream modules only when the
   user opts in.

If an upstream repository has no explicit license, do not assume it can be
redistributed as open source.

### External legal sources

Official and commercial legal databases should be accessed through documented
interfaces, user-provided credentials, or manual verification. Do not bundle
paid database content or copied legal databases into this repository unless the
license explicitly allows redistribution.

## Modification Policy

When modifying upstream code:

- Keep changes small and documented.
- Prefer adapters in `src/china_legal_all_in_one/` over patching upstream files.
- If an upstream patch is necessary for local operation, document it in
  `THIRD_PARTY_SOURCES.md`.
- Avoid rewriting upstream project history or merging upstream code into the
  first-party package.

## Publication Default

The safest default for a top-tier public GitHub release is:

- Publish first-party router, skill, docs, and tests under the chosen project
  license.
- Keep `source-repos/` out of the initial public release unless all upstream
  licenses are verified.
- Provide setup instructions for users to add optional upstream modules.
- Add optional connectors for official and commercial legal sources without
  storing credentials or proprietary content.

Adopted default:

- Use MIT for first-party project code.
- Do not treat the MIT license as applying to upstream snapshots or legal-source
  content.
- Prefer setup-time fetch for upstream sources in the first public release.
- Track only `source-repos/README.md` and `source-repos/.gitkeep` by default.
- Use `scripts/setup_sources.py` or `china-legal source-modules ...` for local setup.
