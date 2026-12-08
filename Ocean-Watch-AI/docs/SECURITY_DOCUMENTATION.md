# Security Documentation - OceanWatch AI

## Controls implemented
- **Auth**: JWT bearer tokens (HS256), password hashing via bcrypt (passlib).
- **RBAC**: roles `admin`, `scientist`, `analyst`, `viewer`; endpoint guards via `require_roles`.
- **Input validation**: Pydantic schemas, lat/lon bounds, enum-like status checks.
- **Uploads**: MIME allowlist, max size limit, randomized filenames, separate image/doc dirs.
- **Rate limiting**: in-memory per-IP sliding window middleware (configurable).
- **Audit logging**: user, action, resource, detail, IP, timestamp for key mutations.
- **CORS**: configured allowed origins.
- **Secrets**: `.env` (not committed); `.env.example` provided.

## Operational guidance
- Set a strong `SECRET_KEY` in production.
- Run behind HTTPS (reverse proxy).
- Use Postgres roles/least privilege; never expose DB publicly.
- For sensor ingestion, use per-gateway service credentials and rotate tokens.
- Consider moving rate limiting to Redis for multi-instance deployments.
- Add antivirus scanning and object storage (S3) for uploads in production.

## Known limitations (transparent)
- Rate limiter is in-process (single node). Use Redis for distributed.
- No email/SSO/MFA in this baseline; add for production.
- Map tiles use public demo tiles; configure a licensed/hosted tile source for production.
