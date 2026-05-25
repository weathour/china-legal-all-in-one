# Security Policy

## Supported Versions

Until the first public release, only the current `main` branch is supported.

## Reporting a Vulnerability

If this repository becomes public, report vulnerabilities through GitHub private
vulnerability reporting when enabled, or by opening a minimal public issue that
does not disclose exploit details.

## Sensitive Data

Do not commit:

- API keys or MCP tokens.
- Legal-source subscription credentials.
- Client matter files.
- Contracts, pleadings, medical records, identity documents, or other private
  evidence.
- Paid database exports unless redistribution is explicitly licensed.

## Connector Safety

Legal-source connectors must read credentials from the user's environment or
local client configuration. They must not persist credentials in this repository
or include them in logs, fixtures, or generated reports.
