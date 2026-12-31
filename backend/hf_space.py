"""Diagnostic client for the public Hugging Face LTX-Video Space."""
import json, logging, os, re
import httpx
logger = logging.getLogger("jatayu.huggingface")
SPACE_BASE_URL = os.getenv("JATAYU_HF_SPACE_URL", "https://lightricks-ltx-video-distilled.hf.space").rstrip("/")
API_NAME = "text_to_video"
TIMEOUT_SECONDS = 300

class SpaceError(RuntimeError):
    pass

def _parse_sse(raw):
    blocks = [b for b in raw.replace("\r\n", "\n").split("\n\n") if b.strip()]
    for block in reversed(blocks):
        em = re.search(r"^event:\\s*(\\S+)", block, re.M)
        dm = re.findall(r"^data:\\s?(.*)$", block, re.M)
        if not em:
            continue
        data = "\n".join(dm).strip()
        if em.group(1) == "error":
            raise SpaceError("Hugging Face Space error event: " + (data[:700] or "(no details supplied)"))
        if em.group(1) == "complete":
            try:
                payload = json.loads(data)
            except (TypeError, json.JSONDecodeError) as exc:
                raise SpaceError("Unreadable completion payload: " + type(exc).__name__) from exc
            if not isinstance(payload, list) or not payload:
                raise SpaceError("Space completed without returning a video output.")
            item = payload[0]
            if isinstance(item, dict):
                video = item.get("video") or item
                url = (video.get("url") or video.get("path")) if isinstance(video, dict) else None
            else:
                url = item if isinstance(item, str) else None
            if not url:
                raise SpaceError("Space completed but returned no video URL.")
            return SPACE_BASE_URL + url if url.startswith("/") else url
    raise SpaceError("Space ended without a completion event. Response tail: " + (raw[-700:] or "(empty)"))

def generate_clip(prompt, negative_prompt, width, height, duration_seconds):
    headers = {"Content-Type": "application/json"}
    token = os.getenv("HF_TOKEN", "").strip()
    if token:
        headers["Authorization"] = "Bearer " + token
    data = [prompt, negative_prompt, "", "", height, width, "text-to-video", duration_seconds, 9, 0, True, 1.0, True]
    try:
        with httpx.Client(timeout=httpx.Timeout(TIMEOUT_SECONDS, connect=30), follow_redirects=True) as client:
            submit = client.post(f"{SPACE_BASE_URL}/gradio_api/call/{API_NAME}", headers=headers, json={"data": data})
            if submit.status_code >= 400:
                raise SpaceError(f"Submission failed (HTTP {submit.status_code}): {submit.text[:500]}")
            event_id = submit.json().get("event_id")
            if not event_id:
                raise SpaceError("Hugging Face did not return a generation job ID.")
            result = client.get(f"{SPACE_BASE_URL}/gradio_api/call/{API_NAME}/{event_id}", headers=headers)
            if result.status_code >= 400:
                raise SpaceError(f"Waiting for result failed (HTTP {result.status_code}).")
            video_url = _parse_sse(result.text)
            response = client.get(video_url, timeout=TIMEOUT_SECONDS)
            response.raise_for_status()
            if not response.content:
                raise SpaceError("Hugging Face returned an empty video file.")
            if b"ftyp" not in response.content[:64]:
                raise SpaceError(f"Returned file is not recognisable as MP4 ({len(response.content)} bytes).")
            return response.content
    except httpx.TimeoutException as exc:
        logger.warning("Hugging Face request timed out: %s", type(exc).__name__)
        raise SpaceError("Hugging Face timed out; its shared GPU may be busy or the queue may have expired.") from exc
    except httpx.HTTPError as exc:
        logger.warning("Hugging Face HTTP failure: %s: %s", type(exc).__name__, str(exc)[:300])
        raise SpaceError("Hugging Face connection failed (" + type(exc).__name__ + ").") from exc