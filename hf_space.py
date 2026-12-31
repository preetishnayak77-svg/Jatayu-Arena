"""
Best-effort client for the public Hugging Face LTX-Video distilled Space.
This is a shared demo, not an SLA-backed production service.
"""
import json, os, re, time
import httpx

SPACE_BASE_URL = os.getenv("JATAYU_HF_SPACE_URL", "https://lightricks-ltx-video-distilled.hf.space")
API_NAME = "text_to_video"
TIMEOUT_SECONDS = 300

class SpaceError(RuntimeError):
    pass

def _parse_sse(raw: str):
    blocks = [b for b in raw.split("\n\n") if b.strip()]
    for block in reversed(blocks):
        em = re.search(r"^event:\s*(\S+)", block, re.M)
        dm = re.search(r"^data:\s*(.+)$", block, re.M)
        if not em or not dm:
            continue
        if em.group(1) == "error":
            raise SpaceError("The public model Space returned an error: " + dm.group(1)[:500])
        if em.group(1) == "complete":
            payload = json.loads(dm.group(1))
            video_field = payload[0]
            if isinstance(video_field, dict):
                video = video_field.get("video") or video_field
                url = video.get("url") if isinstance(video, dict) else None
                if not url and isinstance(video, dict):
                    url = video.get("path")
            else:
                url = None
            if not url:
                raise SpaceError("Model finished but did not return a downloadable video URL.")
            return url
    raise SpaceError("The Space ended without a completed video event.")

def generate_clip(prompt, negative_prompt, width, height, duration_seconds):
    headers = {"Content-Type": "application/json"}
    token = os.getenv("HF_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    # Argument order follows the Space's published Gradio handler signature.
    data = [
        prompt, negative_prompt, "", "", height, width, "text-to-video",
        duration_seconds, 9, 0, True, 1.0, True
    ]
    with httpx.Client(timeout=httpx.Timeout(TIMEOUT_SECONDS, connect=30)) as client:
        response = client.post(
            f"{SPACE_BASE_URL}/gradio_api/call/{API_NAME}",
            headers=headers,
            json={"data": data},
        )
        if response.status_code >= 400:
            raise SpaceError(
                f"Could not submit to the public video Space (HTTP {response.status_code}). "
                "It may be paused, overloaded or its API may have changed."
            )
        event_id = response.json().get("event_id")
        if not event_id:
            raise SpaceError("The public Space did not return a generation job ID.")
        result = client.get(
            f"{SPACE_BASE_URL}/gradio_api/call/{API_NAME}/{event_id}",
            headers=headers,
            timeout=httpx.Timeout(TIMEOUT_SECONDS, connect=30),
        )
        if result.status_code >= 400:
            raise SpaceError(f"Lost connection to the public Space (HTTP {result.status_code}).")
        video_url = _parse_sse(result.text)
        video_response = client.get(video_url, timeout=TIMEOUT_SECONDS, follow_redirects=True)
        video_response.raise_for_status()
        if not video_response.content:
            raise SpaceError("The public Space returned an empty video file.")
        return video_response.content
