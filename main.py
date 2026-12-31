from pathlib import Path
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
import os, uuid, threading, subprocess

from backend.hf_space import generate_clip

BASE = Path(__file__).resolve().parent
OUTPUTS = BASE / "outputs"
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(title="JATAYU ARENA")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

JOBS = {}
LOCK = threading.Lock()

class GenerationRequest(BaseModel):
    category: str
    subtopic: str
    format: Literal["short", "long"] = "short"
    time_of_day: Literal["Day", "Noon", "Dawn", "Dusk", "Night"] = "Day"
    weather: str = "auto"
    season: str = "auto"

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/api/status")
def status():
    return {
        "video_engine": "Hugging Face public LTX-Video ZeroGPU Space (best-effort)",
        "audio_engine": "not connected",
        "long_video": "not supported by this free demo workflow",
        "warning": "Public demo queue, availability and quota are outside this app's control."
    }

def build_scenes(req: GenerationRequest):
    time_text = {
        "Day": "natural daytime sunlight",
        "Noon": "high noon sunlight, physically realistic hard overhead shadows",
        "Dawn": "soft dawn light, low warm horizon glow and cool ambient shadows",
        "Dusk": "dusk twilight, fading warm horizon light and cool blue shadows",
        "Night": "realistic night lighting, moonlight and plausible local artificial lights"
    }[req.time_of_day]
    weather_text = {
        "auto": "weather researched and appropriate to the destination and season",
        "Clear": "clear sky and natural clear-air visibility",
        "Partly cloudy": "partly cloudy sky with realistic moving cloud shadows",
        "Overcast": "overcast sky with soft diffuse light",
        "Mist / fog": "geographically plausible mist and fog with realistic depth and visibility",
        "Light rain": "light rain with fine droplets and wet reflective surfaces where plausible",
        "Rain / storm (only if plausible)": "rain and storm atmosphere only if season and local climate plausibly support it"
    }.get(req.weather, req.weather)
    season_text = "season-appropriate vegetation and weather" if req.season == "auto" else f"{req.season} seasonal conditions"
    setting = f"{req.subtopic}, {req.category}. {time_text}; {weather_text}; {season_text}."
    common = (
        "Photorealistic documentary cinematography, physically plausible geography, "
        "realistic scale, natural materials, believable lighting and shadows. "
        "Strict first-person bird-eye head POV: camera is at the bird's eye position, "
        "forward flight viewpoint only. Never show a bird in front of the camera, "
        "never third-person, never a following drone shot, never show the full bird body. "
        "No cartoon, no game CGI, no plastic textures, no fantasy architecture, "
        "no excessive fisheye, no artificial camera shake, no warped or duplicated structures. "
    )
    negatives = (
        "third-person bird, bird flying ahead, bird body, drone follow shot, "
        "cartoon, game graphics, CGI look, plastic textures, distorted buildings, "
        "melting architecture, duplicated objects, impossible geometry, text, watermark"
    )
    return [
        (common + "Opening wide approach, smooth forward gliding flight toward the landscape, " + setting, negatives),
        (common + "Continue the same journey and geography, gentle natural left bank revealing the surroundings, " + setting, negatives),
        (common + "Maintain continuous forward movement, brief independent head gaze to the side and down toward contextual details, " + setting, negatives),
        (common + "Rise gently or follow a plausible natural route above the environment, wind-driven environmental motion, " + setting, negatives),
        (common + "Final graceful pass and gradual forward departure, maintain consistent light, weather and geography, " + setting, negatives),
    ]

def assemble_mp4(clip_paths, output_path):
    concat_file = output_path.parent / (output_path.stem + "_concat.txt")
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in clip_paths), encoding="utf-8")
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(output_path)
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    concat_file.unlink(missing_ok=True)

def run_job(job_id, req):
    job_dir = OUTPUTS / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    try:
        if req.format == "long":
            raise RuntimeError(
                "Long format (10–12 minutes) is not available through this shared free demo. "
                "It only generates short clips, and no paid compute will be used."
            )
        scenes = build_scenes(req)
        clips = []
        for idx, (prompt, negative) in enumerate(scenes, start=1):
            with LOCK:
                JOBS[job_id]["progress"] = int((idx - 1) / len(scenes) * 85)
                JOBS[job_id]["stage"] = f"Generating scene {idx} of {len(scenes)}"
            clip = generate_clip(
                prompt=prompt,
                negative_prompt=negative,
                width=720,
                height=1280,
                duration_seconds=7.0,
            )
            clip_path = job_dir / f"scene_{idx:02d}.mp4"
            clip_path.write_bytes(clip)
            clips.append(clip_path)
        with LOCK:
            JOBS[job_id]["stage"] = "Assembling MP4"
            JOBS[job_id]["progress"] = 90
        final_path = job_dir / "JATAYU_ARENA_short.mp4"
        assemble_mp4(clips, final_path)
        with LOCK:
            JOBS[job_id].update({
                "status": "completed",
                "progress": 100,
                "stage": "Video assembled. Audio not yet added.",
                "download_url": f"/api/jobs/{job_id}/download",
                "audio_status": "No licensed natural-audio pack is connected; this MP4 is silent.",
                "duration_target": "approximately 35 seconds; actual duration depends on model output"
            })
    except Exception as exc:
        with LOCK:
            JOBS[job_id].update({
                "status": "failed",
                "stage": "Production stopped",
                "error": str(exc),
                "progress": 0
            })

@app.post("/api/jobs")
def create_job(req: GenerationRequest, background_tasks: BackgroundTasks):
    job_id = uuid.uuid4().hex[:12]
    with LOCK:
        JOBS[job_id] = {
            "status": "queued",
            "progress": 0,
            "stage": "Waiting to start",
            "category": req.category,
            "subtopic": req.subtopic,
            "format": req.format,
            "time_of_day": req.time_of_day,
        }
    background_tasks.add_task(run_job, job_id, req)
    return {"job_id": job_id, "status": "queued"}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    with LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(404, "Job not found. Jobs are stored in server memory for this starter.")
        return job

@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str):
    path = OUTPUTS / job_id / "JATAYU_ARENA_short.mp4"
    if not path.exists():
        raise HTTPException(404, "MP4 is not ready.")
    return FileResponse(path, media_type="video/mp4", filename="JATAYU_ARENA_short.mp4")
