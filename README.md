# JATAYU ARENA — experimental web app

This build now includes a best-effort connection to the public Hugging Face LTX-Video distilled Space. It attempts to generate five connected short clips and assemble them into an MP4 using FFmpeg.

## Run
Requires Python 3.10+, FFmpeg installed and available on PATH, and internet access from the computer running the server.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000

## Video engine and limitations
- Uses the public shared demo at `https://huggingface.co/spaces/Lightricks/ltx-video-distilled`.
- The public demo can be paused, busy, rate-limited, changed or unavailable. Anonymous quotas are shared and small.
- An optional Hugging Face read token can be supplied as environment variable `HF_TOKEN`; never paste it into source code or chat.
- This experimental adapter is not yet live-tested from this environment. If the Space's API signature changes, generation will fail with an error.
- Short format only: five clips, nominally 7 seconds each. Actual output duration can vary.
- Long 10–12 minute format is intentionally blocked; this free shared demo cannot guarantee that scale.
- The current MP4 is silent. A verified, licensed natural-audio collection and mixing stage are not yet connected.
- The demo is text-to-video; automatic multi-angle reference-image research and image-to-video conditioning are not yet connected.
- This is not yet a hosted public website. A persistent backend host is required for access from your phone over the internet. Running locally on a computer only exposes it on that computer unless securely deployed.

## Complete specification
See `docs/COMPLETE_SPECIFICATION.md`. The full creative, camera, realism, research, audio, licensing, budget and QC requirements remain there.
