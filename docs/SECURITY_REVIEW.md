# Production Security Review

## Completed Controls

- Passwordless-only authentication.
- HMAC-hashed magic links and sessions.
- HTTP-only session cookie.
- CSRF double-submit protection.
- Rate limiting middleware.
- Organization membership and role dependencies.
- File type validation and upload size limit.
- Production secret validation.
- Audit events for login, logout, upload, processing, chat, and admin actions.
- S3 storage abstraction with path escape checks for local cache.

## Launch Checklist

- Replace all example secrets and run `scripts/production-preflight.ps1`.
- Confirm `secure` cookies behind HTTPS.
- Restrict CORS to production domains.
- Validate Resend sender domain with SPF, DKIM, and DMARC.
- Restrict S3 IAM policy to required bucket prefixes.
- Run dependency audit and container image scan.
- Run permission matrix tests against production-like data.
- Confirm backup restore procedure.
- Configure Sentry, Prometheus, alert routing, and on-call ownership.
- Record the reviewer, date, target environment, and evidence before public launch.
