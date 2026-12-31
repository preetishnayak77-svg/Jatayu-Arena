from pathlib import Path
from fastapi import FastAPI, BackgroundTasks, HTTPException, Request, Response, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
import os, uuid, threading, subprocess, logging
import httpx
from backend.hf_space import generate_clip
from backend.auth import create_user, verify_user, issue_session, read_session

logger=logging.getLogger("jatayu.jobs")
BASE=Path(__file__).resolve().parent; OUTPUTS=BASE/"outputs"; OUTPUTS.mkdir(exist_ok=True)
app=FastAPI(title="JATAYU ARENA"); app.mount("/static",StaticFiles(directory=BASE/"static"),name="static")
JOBS={}; LOCK=threading.Lock(); COOKIE="jatayu_session"

class GenerationRequest(BaseModel):
    category:str=Field(min_length=2,max_length=80)
    subtopic:str=Field(min_length=2,max_length=160)
    format:Literal["short","long"]="short"
    time_of_day:Literal["Day","Noon","Dawn","Dusk","Night"]="Day"
    weather:str=Field(default="auto",max_length=80)
    season:str=Field(default="auto",max_length=40)
class Credentials(BaseModel):
    username:str=Field(min_length=3,max_length=32)
    password:str=Field(min_length=12,max_length=128)

def user_id(request:Request):
    uid=read_session(request.cookies.get(COOKIE,""))
    if not uid: raise HTTPException(401,"Please log in.")
    return uid
def check_origin(request):
    origin=request.headers.get("origin")
    if origin and origin.rstrip("/")!=f"{request.url.scheme}://{request.headers.get('host','')}".rstrip("/"):
        raise HTTPException(403,"Cross-site request blocked.")
def set_cookie(response,uid):
    response.set_cookie(COOKIE,issue_session(uid),httponly=True,secure=os.getenv("JATAYU_COOKIE_SECURE","0")=="1",samesite="strict",max_age=604800,path="/")

@app.on_event("startup")
def bootstrap_private_owner():
    # The hosting dashboard supplies this password as a private environment secret.
    username=os.getenv("JATAYU_ADMIN_USERNAME","").strip()
    password=os.getenv("JATAYU_ADMIN_PASSWORD","")
    if username and password and not verify_user(username,password):
        try: create_user(username,password)
        except ValueError:
            # Existing username with a changed password: do not silently replace its password.
            pass

@app.get("/")
def home(): return FileResponse(BASE/"static"/"index.html")
@app.post("/api/auth/register")
def register_disabled():
    raise HTTPException(403,"Registration is disabled. This is a private single-owner preview.")
@app.post("/api/auth/login")
def login(d:Credentials,request:Request,response:Response):
    check_origin(request); u=verify_user(d.username,d.password)
    if not u: raise HTTPException(401,"Incorrect username or password.")
    set_cookie(response,u["id"]); return {"user":{"username":u["username"]}}
@app.post("/api/auth/logout")
def logout(request:Request,response:Response,uid:str=Depends(user_id)):
    check_origin(request); response.delete_cookie(COOKIE,path="/"); return {"ok":True}
@app.get("/api/auth/me")
def me(request:Request):
    uid=read_session(request.cookies.get(COOKIE,""))
    return {"authenticated":bool(uid)}
@app.get("/api/status")
def status():
    # Reachability is not proof that the model can generate a video.
    base=os.getenv("JATAYU_HF_SPACE_URL","https://lightricks-ltx-video-distilled.hf.space").rstrip("/")
    try:
        response=httpx.get(base+"/config",timeout=5.0,follow_redirects=True)
        reachable=response.status_code==200
        detail="Space responded; an actual MP4 generation test is still required." if reachable else f"Space configuration check returned HTTP {response.status_code}."
    except httpx.HTTPError as exc:
        reachable=False
        detail=f"Space could not be reached ({type(exc).__name__})."
    return {
        "video_engine":"Hugging Face LTX-Video public demo",
        "engine_status":"reachable_unverified" if reachable else "unavailable",
        "engine_reachable":reachable,
        "engine_detail":detail,
        "audio_engine":"not connected",
        "long_video":"not supported",
        "warning":"Public demo queue, availability and quota are outside this app's control. Reachability does not guarantee generation."
    }

def scenes(req):
    lighting={"Day":"natural daytime sunlight","Noon":"high noon sunlight and hard overhead shadows","Dawn":"soft dawn light","Dusk":"twilight with cool blue shadows","Night":"realistic moonlight and plausible artificial lights"}[req.time_of_day]
    weather={"auto":"weather appropriate to destination and season","Clear":"clear sky","Partly cloudy":"moving clouds and shadows","Overcast":"diffuse overcast light","Mist / fog":"plausible mist and fog","Light rain":"light rain and wet surfaces","Rain / storm (only if plausible)":"storm only where locally plausible"}.get(req.weather,req.weather)
    setting=f"{req.subtopic}, {req.category}; {lighting}; {weather}; {req.season} season."
    common="Photorealistic documentary style, realistic scale, geography, materials, lighting and shadows. Strict first-person bird-eye head POV; camera at bird eye position; never show bird ahead, third-person, drone-follow, or full bird body. No cartoon, game CGI, plastic textures, fisheye, artificial shake, warped or duplicated structures."
    neg="third-person bird, bird flying ahead, bird body, drone shot, cartoon, CGI, plastic, distorted buildings, melting architecture, duplicated objects, impossible geometry, text, watermark"
    shots=["Opening wide approach, smooth forward gliding flight.","Continue same geography, gentle bank revealing surroundings.","Forward movement with brief independent gaze to side and down.","Rise gently along a plausible route, wind-driven environmental motion.","Final graceful pass and departure, consistent lighting and geography."]
    return [(common+" "+s+" "+setting,neg) for s in shots]
def assemble(clips,out):
    listing=out.parent/(out.stem+"_concat.txt")
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-an","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(out)],check=True,capture_output=True,text=True)
    listing.unlink(missing_ok=True)
def run_job(jid,req):
    folder=OUTPUTS/jid; folder.mkdir(parents=True,exist_ok=True)
    try:
        if req.format=="long":
            raise RuntimeError("Long format is not available through this shared free demo.")
        # Diagnostic pass: request one clip only before enabling five-scene production.
        prompt,negative=scenes(req)[0]
        with LOCK:
            JOBS[jid].update(progress=10,stage="Diagnostic test: requesting one 7-second clip")
        video=generate_clip(prompt=prompt,negative_prompt=negative,width=720,height=1280,duration_seconds=7.0)
        if not video or b"ftyp" not in video[:64]:
            raise RuntimeError("The model response was not a valid MP4 file.")
        out=folder/"JATAYU_ARENA_preview.mp4"
        out.write_bytes(video)
        with LOCK:
            JOBS[jid].update(status="completed",progress=100,stage="One-clip diagnostic preview ready. Full five-scene production is not enabled yet.",download_url=f"/api/jobs/{jid}/download",audio_status="Silent diagnostic MP4; natural audio is not connected.")
    except Exception as e:
        logger.exception("Video diagnostic job %s failed",jid)
        with LOCK:
            JOBS[jid].update(status="failed",progress=0,stage="Diagnostic generation stopped",error=f"{type(e).__name__}: {e}")

@app.post("/api/jobs")
def create_job(req:GenerationRequest,bg:BackgroundTasks,uid:str=Depends(user_id)):
    jid=uuid.uuid4().hex
    with LOCK: JOBS[jid]={"owner":uid,"status":"queued","progress":0,"stage":"Waiting to start","category":req.category,"subtopic":req.subtopic,"format":req.format,"time_of_day":req.time_of_day}
    bg.add_task(run_job,jid,req); return {"job_id":jid,"status":"queued"}
@app.get("/api/jobs/{jid}")
def get_job(jid:str,uid:str=Depends(user_id)):
    with LOCK:
        j=JOBS.get(jid)
        if not j or j["owner"]!=uid: raise HTTPException(404,"Job not found.")
        return {k:v for k,v in j.items() if k!="owner"}
@app.get("/api/jobs/{jid}/download")
def download(jid:str,uid:str=Depends(user_id)):
    with LOCK:
        j=JOBS.get(jid)
        if not j or j["owner"]!=uid: raise HTTPException(404,"Job not found.")
    p=OUTPUTS/jid/"JATAYU_ARENA_preview.mp4"
    if not p.exists(): raise HTTPException(404,"MP4 is not ready.")
    return FileResponse(p,media_type="video/mp4",filename="JATAYU_ARENA_short.mp4")
