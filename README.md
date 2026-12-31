# JATAYU ARENA — private experimental preview

## Private access
This branch disables public account registration. One owner account is created from the hosting environment:
- Username: `JATAYU_ADMIN_USERNAME`
- Password: `JATAYU_ADMIN_PASSWORD` (secret; do not share it)
- Session signing key: `JATAYU_SESSION_SECRET` (secret; do not share it)

The Render Blueprint sets the username to `owner` and generates random values for the password and session key. Retrieve the generated owner password only from your own hosting dashboard. Never paste passwords or secrets into ChatGPT or commit them to GitHub.

## Preview deployment
A Dockerfile and Render Blueprint are included for a manual preview deployment. The Blueprint targets `security/authentication-v1` and does not auto-deploy. The service URL may be reachable from the internet, but only the configured owner account can sign in; public registration is disabled. This is an authenticated private preview, not a network-private/VPN-only service.

## Important free-hosting limitation
Render Free web services have an ephemeral filesystem. This app stores its SQLite account database, in-memory jobs and generated MP4 files locally. These can be lost when the service spins down, restarts or redeploys. Download any completed video immediately; do not treat this as permanent storage. Render Free services may sleep after inactivity and take time to wake.

## Run locally
Requires Python 3.10+, FFmpeg on PATH, and internet access.
```bash
pip install -r requirements.txt
export JATAYU_SESSION_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export JATAYU_ADMIN_USERNAME=owner
export JATAYU_ADMIN_PASSWORD="use-a-unique-password-of-at-least-12-characters"
uvicorn main:app --host 127.0.0.1 --port 8000
```

## Generation limitations
- The Hugging Face public LTX-Video demo may be paused, overloaded, rate-limited or change its API.
- The exact public Space API has not been verified by a successful end-to-end render.
- Short generation requests five sequential clips and assembles a silent MP4 if all calls succeed.
- Long video, natural audio and automatic multi-angle destination research are not implemented.
- A Hugging Face token, if used, belongs only in private server environment settings, never frontend code or Git.

## Security and persistence
This is experimental and not security-audited. Before regular use it needs persistent database and video storage, deployment-level rate limiting, monitoring, backups and security review. Jobs remain in memory and reset on restart; multiple workers require shared storage.
