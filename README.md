# JATAYU ARENA — experimental web app

## Authentication added on this branch
- Local username/password accounts.
- Passwords stored using PBKDF2-HMAC-SHA256 with per-user random salts.
- HMAC-signed session cookies, HttpOnly and SameSite=Strict, with seven-day expiry.
- Generation jobs, status and downloads are restricted to their owner.
- No third-party authentication package is required.

## Required server configuration
Set `JATAYU_SESSION_SECRET` to a unique random secret of at least 32 characters. Never commit it or paste it into chat. For HTTPS hosting set `JATAYU_COOKIE_SECURE=1`. The default is suitable only for local HTTP testing.

Linux/macOS example:
```bash
export JATAYU_SESSION_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uvicorn main:app --host 127.0.0.1 --port 8000
```

## Run
Requires Python 3.10+, FFmpeg on PATH, and internet access.
```bash
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```

## Important limitations
This is experimental authentication, not security-audited. Before public launch it needs HTTPS, deployment-level rate limiting, monitoring, backups and security review. SQLite is local to one server. Jobs remain in memory and reset on restart; multiple workers require shared storage. The Hugging Face public demo may fail or change. Long video is blocked, audio is not connected, and automatic multi-angle research is not implemented. This branch is not deployed.
