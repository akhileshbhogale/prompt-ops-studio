# Security Policy

## Reporting a Vulnerability

Please do not disclose vulnerabilities publicly before maintainers can assess and patch them.

Primary contact:

- `TODO: add-security-contact@example.com`

If email response is delayed, open a private-contact request issue with the title:

- `[SECURITY] Private disclosure request`

Do not include exploit details in that issue. Share details only after maintainers provide a private contact path.

## Scope

Security-relevant areas include:

- authentication/authorization logic (future milestones)
- prompt injection controls and tool access boundaries
- secrets/config handling
- dependency and container image vulnerabilities
- data leakage through logs, traces, or outputs

## Hardening Baseline

- Never commit secrets.
- Use least-privilege credentials for local and deployed environments.
- Keep dependencies patched and pinned appropriately.
