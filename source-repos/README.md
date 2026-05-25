# Source Repositories

This directory is for local upstream source modules. Public releases should not
track downloaded upstream snapshots by default.

Use one of these commands after cloning the public repository:

```powershell
python scripts/setup_sources.py status
python scripts/setup_sources.py fetch all
python scripts/setup_sources.py submodule all
```

The module list is maintained in `references/modules.json`.

Do not commit paid legal-source data, credentials, private matter files, or
unverified upstream snapshots. Check `THIRD_PARTY_SOURCES.md` and
`docs/third-party-policy.md` before redistributing upstream code.
