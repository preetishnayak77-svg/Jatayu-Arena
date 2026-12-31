# JATAYU ARENA — experimental web app

## Authentication added on this branch
- Local username/password accounts.
- Passwords stored using PBKDF2-HMAC-SHA256 with per-user random salts.
- HMAC-signed session cookies, HttpOnly and SameSite=Strict, with seven-day expiry.
- Generation jobs, status and downloads are restricted to their owner.
- No third-party authentication package is required.

## Preview deployment
A Dockerfile and Render Blueprint are included for a manual preview deployment. The Blueprint targets the `security/authentication-v1` branch and does not auto-deploy. Review the service and all plan/usage details before creating it.

**Important: Render Free web services have an ephemeral filesystem.** This app currently stores its SQLite user database, in-memory jobs and generated MP4 files locally. They can be lost when the free service spins down, restarts or redeploys. Do not use important/reused passwords or rely on the preview to preserve accounts or videos. This preview is for temporary testing only, not a persistent personal video library. Render's free service also spins down after 15 minutes of inactivity and may take about a minute to wake.

## Required server configuration
The Render Blueprint generates `JATAYU_SESSION_SECRET` automatically and sets `JATAYU_COOKIE_SECURE=1`. Never commit secrets or paste them into chat.

## Run locally
Requires Python 3.10+, FFmpeg on PATH, and internet access.
```bash
pip install -r requirements.txt
export JATAYU_SESSION_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
uvicorn main:app --host 127.0.0.1 --port 8000
```

## Important generation limitations
- The Hugging Face public LTX-Video demo may be paused, overloaded, rate-limited or change its API.
- The exact public Space API has not yet been verified by a successful end-to-end render.
- Short generation currently requests five sequential clips and assembles a silent MP4 if all calls succeed.
- Long video is blocked, natural audio is not connected, and automatic multi-angle destination research is not implemented.
- A Hugging Face token is optional and must be configured only as a private server environment variable; never put it in frontend code or commit it.

## Security limitations
This is experimental authentication, not security-audited. Before public launch it needs persistent database and video storage, deployment-level rate limiting, monitoring, backups and security review. Jobs remain in memory and reset on restart; multiple workers require shared storage. Do not invite the public to register on this preview.
