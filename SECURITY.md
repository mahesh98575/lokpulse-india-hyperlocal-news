# Security Policy

## Reporting Vulnerabilities

Do not open public issues for security vulnerabilities. Contact the repository maintainer privately with reproduction steps and impact details.

## Implemented Safeguards

- **Password Security**: `bcrypt` salted hashing (cost factor 12).
- **Session & Token Management**: Short-lived JWT access tokens + rotating SHA-256-hashed refresh tokens stored in `auth_tokens`.
- **SSRF Protection**: `validate_safe_external_url()` blocks non-HTTP(S) schemes, embedded URL credentials, `localhost`, `.local`, loopback, link-local, private RFC 1918, multicast, and reserved IPs during RSS ingestion.
- **Untrusted Content & Prompt-Injection Defense**: `sanitize_untrusted_text()` strips `<script>`/`<style>` tags, HTML markup, and control characters; LLM prompts explicitly wrap external news excerpts as untrusted data.
- **Editorial RBAC & Audit Logs**: Sensitive stories are held deterministically by backend rules; `/editorial/*` and `/sources/{id}/ingest` enforce `editor`/`admin` roles and write audit records.
- **Secrets Management**: All secrets load from environment variables; `.env` is gitignored.

## Production Checklist

- Replace `SECRET_KEY` with a cryptographically random 64-byte value.
- Disable `DEBUG=false` and `SEED_DEMO_DATA=false` in production.
- Change bootstrap admin credentials immediately or provision via secure invite flow.
- Restrict `CORS_ORIGINS` to your exact frontend domain.
- Place PostgreSQL and Redis behind private networking / TLS.
