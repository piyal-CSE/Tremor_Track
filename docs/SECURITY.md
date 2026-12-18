# Security review v3.8

Scope: source review of v3.7, uploaded npm lockfile, SQLite mocked backend regression tests. Not a penetration test or vulnerability-free certification. npm audit attempted but registry DNS unavailable; pip-audit unavailable locally. CI scans both dependency sets, npm at high threshold and pip-audit all findings. Review moderate findings too. Do not run force upgrades blindly. Python dependency versions remain ranges, not a fully pinned Python lockfile.

Changes: bounded request body, maximum SQLite retrieval of latest 20,000 events (older events may not be returned; use USGS catalogue for historical completeness), transactional subscription cap, validated official USGS product URLs, no-store API responses, clickjacking and MIME-sniffing headers, browser credential sent only on alert calls, non-root Docker runtime, private backend network and TLS proxy. Existing owner isolation and SQL parameterization retained. Rate limits are database-backed, but IP rotation, shared NAT addresses, anonymous subscription accumulation, localStorage theft through XSS, disk exhaustion, upstream availability, and distributed denial of service remain risks. No account recovery by design. A production CSP, retention policy, monitoring, backup/restore validation and external security review are recommended. Keep a single worker for SQLite polling. Never publish .env or SQLite records. No user data removed.

OWASP API4 guidance: https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/

The public experimental forecast endpoint was removed in v3.9. Offline research remains separate.
