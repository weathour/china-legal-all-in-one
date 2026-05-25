# Source Module Setup

`source-repos/` is a local runtime directory for upstream projects. Public
releases should track only `source-repos/README.md` and `source-repos/.gitkeep`
by default.

## Recommended Public Release Strategy

Use setup-time fetch for the first public release:

```powershell
python scripts/setup_sources.py status
python scripts/setup_sources.py fetch all
python scripts/china_legal.py doctor
python -m unittest discover -s tests
```

This keeps third-party source ownership visible and avoids publishing upstream
snapshots whose licenses have not been verified.

## Optional Submodule Strategy

After Git is initialized, maintainers can use submodules instead:

```powershell
git init
python scripts/setup_sources.py submodule all
```

Use submodules only after confirming that upstream redistribution and notice
requirements are acceptable.

## CLI Integration

The same functionality is available through the main CLI:

```powershell
python scripts/china_legal.py source-modules status
python scripts/china_legal.py source-modules fetch all
python scripts/china_legal.py source-modules submodule all
```

Both `fetch` and `submodule` require Git on `PATH`. `--dry-run` is available for
planning.

## Publication Rule

Do not commit downloaded source module contents until upstream licenses are
verified and `THIRD_PARTY_SOURCES.md` is updated. The top-level MIT license does
not apply to upstream repositories.
