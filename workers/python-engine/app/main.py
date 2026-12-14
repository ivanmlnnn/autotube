from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import uuid
import wave
from pathlib import Path
from typing import Literal

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.visual_render import create_storyboard_frames
from app.visual_director import direct_visuals, validate_scene_contract

APP_VERSION = "0.1.2"
API_TOKEN = os.getenv("ENGINE_API_TOKEN", "")
WORK_DIR = Path(os.getenv("WORK_DIR", "/tmp/ivtech-engine")).resolve()
WORK_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="IVTECH Native Production Engine", version=APP_VERSION)


class PlanRequest(BaseModel):
    topic: str = Field(min_length=8, max_length=500)
    pillar: Literal["The Hidden Truth", "Underdog Turnaround", "The Moral Twist", "The Strange Object", "The Social Experiment"] = "The Hidden Truth"
    duration_seconds: int = Field(default=45, ge=15, le=90)
    language: str = Field(default="en", min_length=2, max_length=12)
    visual_style: str = Field(default="minimal original stickman animation", max_length=160)


class Scene(BaseModel):
    index: int
    start_seconds: float
    duration_seconds: float
    purpose: str
    voiceover: str
    visual_prompt: str
    camera: str
    sound_design: str


class StoryPlan(BaseModel):
    job_id: str
    title_candidates: list[str]
    logline: str
    hook: str
    scenes: list[Scene]
    ending_question: str
    qc_checks: list[str]
    generation_mode: str = "structured-planning; no external model API invoked"


class StoryboardScene(BaseModel):
    caption: str = Field(min_length=1, max_length=240)
    narration: str = Field(default="", max_length=700)


class StoryboardRenderRequest(BaseModel):
    job_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{6,80}$")
    title: str = Field(min_length=3, max_length=120)
    scenes: list[StoryboardScene] = Field(min_length=4, max_length=12)
    duration_seconds: int = Field(default=45, ge=15, le=90)
    width: int = Field(default=720, ge=360, le=1080)
    height: int = Field(default=1280, ge=640, le=1920)
    fps: int = Field(default=24, ge=12, le=30)
    voice: Literal["id", "en-us", "en-gb", "en-au"] = "id"


class BlenderStoryScene(BaseModel):
    caption: str = Field(default="", max_length=240)
    narration: str = Field(default="", max_length=700)
    action: str = Field(default="", max_length=500)
    visual_prompt: str = Field(default="", max_length=1200)
    sound: str = Field(default="", max_length=240)
    action_sequence: list[str] = Field(default_factory=list, max_length=8)
    character_ids: list[str] = Field(default_factory=list, max_length=8)
    prop_ids: list[str] = Field(default_factory=list, max_length=12)
    camera: str = Field(default="", max_length=240)
    start: float | None = Field(default=None, ge=0, le=60)
    duration: float | None = Field(default=None, ge=0.5, le=60)


class BlenderRenderRequest(BaseModel):
    job_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{6,80}$")
    title: str = Field(default="IVTECH STORY", min_length=3, max_length=120)
    duration_seconds: int = Field(default=12, ge=5, le=60)
    fps: int = Field(default=24, ge=12, le=30)
    resolution_percentage: int = Field(default=100, ge=20, le=100, multiple_of=5)
    voice: Literal["id", "en-us", "en-gb", "en-au"] = "id"
    visual_mode: Literal["auto", "cinematic_3d", "stickman_3d", "documentary_motion_graphics", "hybrid"] = "auto"
    category: str = Field(default="", max_length=100)
    story_mode: str = Field(default="", max_length=40)
    region: str = Field(default="", max_length=160)
    era: str = Field(default="", max_length=120)
    scenes: list[BlenderStoryScene] = Field(default_factory=list, max_length=12)


class RenderRequest(BaseModel):
    job_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{6,80}$")
    clips: list[str] = Field(min_length=1, max_length=30)
    output_name: str = Field(default="short.mp4", pattern=r"^[a-zA-Z0-9_-]{1,64}\.mp4$")
    width: int = Field(default=1080, ge=360, le=1920)
    height: int = Field(default=1920, ge=640, le=1920)
    fps: int = Field(default=30, ge=15, le=60)


def authorize(token: str | None) -> None:
    # Fail closed: a missing production secret must never expose write/render endpoints.
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="Worker is not configured: ENGINE_API_TOKEN is required")
    if token is None or not __import__("hmac").compare_digest(token, API_TOKEN):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "ivtech-native-production-engine",
        "version": APP_VERSION,
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "blender": shutil.which(os.getenv("BLENDER_BIN", "blender")) is not None,
        "model_runtime": "not configured",
        "external_generation_apis": False,
        "protected_routes_configured": bool(API_TOKEN),
    }


@app.post("/v1/plan", response_model=StoryPlan)
def plan_story(request: PlanRequest, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    job_id = str(uuid.uuid4())
    total = request.duration_seconds
    beats = [
        (0.00, 0.08, "Immediate visual hook"),
        (0.08, 0.20, "Stakes and context"),
        (0.20, 0.43, "Escalating clues"),
        (0.43, 0.67, "Complication and reversal"),
        (0.67, 0.90, "Reveal and emotional payoff"),
        (0.90, 1.00, "Audience question"),
    ]
    names = ["HOOK", "STAKES", "CLUE", "REVERSAL", "REVEAL", "COMMENT"]
    descriptions = [
        "Show a striking consequence before explaining anything.",
        "Establish the protagonist, goal, and what can be lost.",
        "Plant a concrete clue that viewers can notice.",
        "Change the meaning of the earlier event without cheating.",
        "Pay off the clue with a clear emotional reveal.",
        "End on a specific question that follows naturally from the story.",
    ]
    camera = ["Fast visual close-up", "Medium establishing shot", "Insert clue shot", "Dynamic movement", "Clear reveal close-up", "Hold on final expression"]
    sound = ["Immediate impact accent", "Low restrained ambience", "Subtle clue cue", "Rising tension", "Emotional release", "Short clean tail"]
    scenes: list[Scene] = []
    for i, (start, end, _) in enumerate(beats):
        start_s = round(total * start, 2)
        end_s = round(total * end, 2)
        scenes.append(Scene(
            index=i + 1,
            start_seconds=start_s,
            duration_seconds=round(end_s - start_s, 2),
            purpose=f"{names[i]} — {descriptions[i]}",
            voiceover=f"[Draft narration in {request.language}: {descriptions[i]} Topic: {request.topic}]",
            visual_prompt=(
                f"{request.visual_style}; original recurring stickman character; "
                f"story topic: {request.topic}; beat: {descriptions[i]}; "
                "vertical 9:16 composition, centered readable action, consistent character design, "
                "no text, no logo, no watermark"
            ),
            camera=camera[i],
            sound_design=sound[i],
        ))
    return StoryPlan(
        job_id=job_id,
        title_candidates=[
            f"The detail everyone missed about {request.topic[:55]}",
            f"What happened after {request.topic[:55]}",
            f"The truth behind {request.topic[:55]}",
        ],
        logline=f"An original {request.pillar.lower()} story built around: {request.topic}",
        hook="Open on the consequence; withhold the explanation until viewers have a reason to care.",
        scenes=scenes,
        ending_question="What would you have done in that exact situation?",
        qc_checks=[
            "First frame contains a visible action or consequence.",
            "The central question is understandable without sound.",
            "At least two clues are planted before the reveal.",
            "The twist is earned and does not contradict established facts.",
            "Character, props, and locations remain visually consistent.",
            "All visuals, voices, music, and sound effects are original or properly licensed.",
            "Captions are legible on a phone and remain inside safe margins.",
        ],
    )


def _concat_manifest(paths: list[Path], durations: list[float] | None = None) -> str:
    lines: list[str] = []
    for index, path in enumerate(paths):
        safe_path = path.as_posix().replace("'", "'\\''")
        lines.append(f"file '{safe_path}'\n")
        if durations is not None:
            lines.append(f"duration {durations[index]:.4f}\n")
    if durations is not None and paths:
        safe_path = paths[-1].as_posix().replace("'", "'\\''")
        lines.append(f"file '{safe_path}'\n")
    return "".join(lines)


def _make_voiceover(
    job_dir: Path,
    scenes: list[StoryboardScene],
    voice: str,
    total_duration: int,
) -> Path | None:
    if not any(scene.narration.strip() for scene in scenes):
        return None
    espeak = shutil.which("espeak-ng")
    if not espeak:
        raise RuntimeError("Local voice engine espeak-ng is not installed")
    audio_by_scene: list[Path | None] = []
    params = None
    for index, scene in enumerate(scenes, start=1):
        text = scene.narration.strip()
        if not text:
            audio_by_scene.append(None)
            continue
        wav_path = job_dir / f"voice-{index:02d}.wav"
        result = subprocess.run(
            [espeak, "-v", voice, "-s", "165", "-w", str(wav_path), text],
            capture_output=True, text=True, timeout=45, check=False,
        )
        if result.returncode or not wav_path.is_file():
            raise RuntimeError("Local voice synthesis failed")
        with wave.open(str(wav_path), "rb") as source:
            current = source.getparams()
            if params is None:
                params = current
            elif current[:3] != params[:3]:
                raise RuntimeError("Voice engine returned incompatible audio formats")
        audio_by_scene.append(wav_path)
    if params is None:
        return None
    combined = job_dir / "voiceover.wav"
    segment_seconds = total_duration / len(scenes)
    with wave.open(str(combined), "wb") as target:
        target.setparams(params)
        bytes_per_frame = params.nchannels * params.sampwidth
        for audio_path in audio_by_scene:
            speech_frames = 0
            if audio_path:
                with wave.open(str(audio_path), "rb") as source:
                    frames = source.readframes(source.getnframes())
                    speech_frames = len(frames) // bytes_per_frame
                    target.writeframes(frames)
            target_frames = int(params.framerate * segment_seconds)
            silence_frames = max(0, target_frames - speech_frames)
            if silence_frames:
                target.writeframes(b"\x00" * silence_frames * bytes_per_frame)
    return combined

def _write_job_status(job_dir: Path, status: dict) -> None:
    status_path = job_dir / "status.json"
    temporary = job_dir / "status.tmp"
    temporary.write_text(json.dumps(status, ensure_ascii=False), encoding="utf-8")
    temporary.replace(status_path)


def _render_storyboard_job(request: StoryboardRenderRequest, job_dir: Path) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed in this worker image")
    frames = create_storyboard_frames(
        job_dir, request.title, [scene.model_dump() for scene in request.scenes],
    )
    list_file = job_dir / "storyboard.txt"
    output = job_dir / "storyboard.mp4"
    seconds_per_scene = request.duration_seconds / len(frames)
    list_file.write_text(
        _concat_manifest(frames, [seconds_per_scene] * len(frames)),
        encoding="utf-8",
    )
    voiceover = _make_voiceover(job_dir, request.scenes, request.voice, request.duration_seconds)
    command = [ffmpeg, "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file)]
    if voiceover:
        command.extend(["-i", str(voiceover)])
    command.extend([
        "-t", str(request.duration_seconds),
        "-vf",
        f"scale={request.width}:{request.height}:force_original_aspect_ratio=decrease,"
        f"pad={request.width}:{request.height}:(ow-iw)/2:(oh-ih)/2,fps={request.fps},format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
    ])
    if voiceover:
        command.extend([
            "-map", "0:v:0", "-map", "1:a:0",
            "-af", f"apad,atrim=0:{request.duration_seconds}",
            "-c:a", "aac", "-b:a", "128k",
        ])
    else:
        command.append("-an")
    command.extend(["-movflags", "+faststart", str(output)])
    result = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    if result.returncode or not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FFmpeg render failed: " + result.stderr[-2500:])
    return {
        "render_type": "procedural_stickman_storyboard",
        "audio": "local_espeak_ng_tts" if voiceover else "none",
        "model_generated_visuals": False,
        "bytes": output.stat().st_size,
        "duration_seconds": request.duration_seconds,
    }


def _run_storyboard_job(request: StoryboardRenderRequest, job_dir: Path) -> None:
    _write_job_status(job_dir, {"status": "running", "job_id": request.job_id})
    try:
        result = _render_storyboard_job(request, job_dir)
        _write_job_status(job_dir, {"status": "completed", "job_id": request.job_id, **result})
    except Exception as error:
        _write_job_status(job_dir, {
            "status": "failed",
            "job_id": request.job_id,
            "error": str(error)[:2500],
        })


def _render_3d_job(request: BlenderRenderRequest, job_dir: Path) -> None:
    _write_job_status(job_dir, {"status": "running", "job_id": request.job_id, "engine": "blender"})
    try:
        blender = os.getenv("BLENDER_BIN") or shutil.which("blender")
        if not blender:
            raise RuntimeError("Blender is not installed in this worker image")
        script = Path(__file__).with_name("blender_scene.py").resolve()
        output = (job_dir / "animation.mp4").resolve()
        if WORK_DIR.resolve() not in output.parents:
            raise RuntimeError("Invalid render output path")
        story_path = job_dir / "story.json"
        scene_payload = [scene.model_dump() for scene in request.scenes]
        visual_profile = direct_visuals(
            topic=request.title + " " + " ".join(str(scene.get("action", "")) + " " + str(scene.get("visual_prompt", "")) for scene in scene_payload),
            category=request.category,
            mode=request.story_mode,
            region=request.region,
            era=request.era,
            requested_mode=request.visual_mode,
        )
        scene_qc = {
            str(index + 1): validate_scene_contract(scene)
            for index, scene in enumerate(scene_payload)
        }
        story_path.write_text(
            json.dumps({
                "title": request.title,
                "visual_profile": visual_profile,
                "scene_qc": scene_qc,
                "scenes": scene_payload,
            }, ensure_ascii=False),
            encoding="utf-8",
        )
        command = [blender, "-b", "--python", str(script), "--", "--output", str(output), "--duration", str(request.duration_seconds), "--title", request.title, "--fps", str(request.fps), "--resolution-percentage", str(request.resolution_percentage), "--story-json", str(story_path)]
        result = subprocess.run(command, capture_output=True, text=True, timeout=1800, check=False)
        if result.returncode or not output.is_file() or output.stat().st_size < 1024:
            raise RuntimeError("Blender render failed: " + (result.stderr or result.stdout)[-2500:])
        audio_state = "none"
        if any(scene.narration.strip() for scene in request.scenes):
            voiceover = _make_voiceover(job_dir, request.scenes, request.voice, request.duration_seconds)
            if voiceover:
                ffmpeg = shutil.which("ffmpeg")
                if not ffmpeg:
                    raise RuntimeError("FFmpeg is required to mux the narration track")
                muxed = job_dir / "animation-with-audio.mp4"
                mux = subprocess.run(
                    [ffmpeg, "-hide_banner", "-y", "-i", str(output), "-i", str(voiceover),
                     "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                     "-b:a", "128k", "-t", str(request.duration_seconds), "-movflags", "+faststart", str(muxed)],
                    capture_output=True, text=True, timeout=300, check=False,
                )
                if mux.returncode or not muxed.is_file() or muxed.stat().st_size < 1024:
                    raise RuntimeError("Narration mux failed: " + mux.stderr[-2000:])
                muxed.replace(output)
                audio_state = "local_espeak_ng_tts"
        _write_job_status(job_dir, {"status": "completed", "job_id": request.job_id, "render_type": "context_aware_procedural_3d", "visual_mode": visual_profile["visual_mode"], "visual_profile": visual_profile, "scene_qc": scene_qc, "model_generated_visuals": False, "audio": audio_state, "width": 1080, "height": 1920, "fps": request.fps, "duration_seconds": request.duration_seconds, "bytes": output.stat().st_size, "artifact": "animation.mp4"})
    except Exception as error:
        _write_job_status(job_dir, {"status": "failed", "job_id": request.job_id, "error": str(error)[:2500]})


@app.post("/v1/render/storyboard", status_code=202)
def render_storyboard(
    request: StoryboardRenderRequest,
    background_tasks: BackgroundTasks,
    x_engine_token: str | None = Header(default=None),
):
    authorize(x_engine_token)
    root = WORK_DIR.resolve()
    job_dir = (root / request.job_id).resolve()
    if root not in job_dir.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    job_dir.mkdir(parents=True, exist_ok=True)
    status_path = job_dir / "status.json"
    if status_path.exists():
        raise HTTPException(status_code=409, detail="Job id already exists")
    _write_job_status(job_dir, {"status": "queued", "job_id": request.job_id})
    background_tasks.add_task(_run_storyboard_job, request, job_dir)
    return {
        "ok": True,
        "job_id": request.job_id,
        "status": "queued",
        "status_url": f"/v1/jobs/{request.job_id}",
    }


@app.get("/v1/jobs/{job_id}")
def storyboard_job_status(job_id: str, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{6,80}", job_id):
        raise HTTPException(status_code=400, detail="Invalid job id")
    root = WORK_DIR.resolve()
    job_dir = (root / job_id).resolve()
    if root not in job_dir.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    status_path = job_dir / "status.json"
    if not status_path.is_file():
        raise HTTPException(status_code=404, detail="Job not found")
    try:
        status = json.loads(status_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        raise HTTPException(status_code=500, detail="Job status is unreadable")
    if status.get("status") == "completed":
        status["download_url"] = f"/v1/jobs/{job_id}/3d" if status.get("artifact") == "animation.mp4" else f"/v1/jobs/{job_id}/storyboard"
    return status


@app.post("/v1/render/3d", status_code=202)
def render_3d(request: BlenderRenderRequest, background_tasks: BackgroundTasks, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    root = WORK_DIR.resolve()
    job_dir = (root / request.job_id).resolve()
    if root not in job_dir.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    job_dir.mkdir(parents=True, exist_ok=True)
    if (job_dir / "status.json").exists():
        raise HTTPException(status_code=409, detail="Job id already exists")
    _write_job_status(job_dir, {"status": "queued", "job_id": request.job_id, "engine": "blender"})
    background_tasks.add_task(_render_3d_job, request, job_dir)
    return {"ok": True, "job_id": request.job_id, "status": "queued", "status_url": "/v1/jobs/" + request.job_id}


@app.get("/v1/jobs/{job_id}/3d")
def download_3d(job_id: str, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{6,80}", job_id):
        raise HTTPException(status_code=400, detail="Invalid job id")
    root = WORK_DIR.resolve()
    output = (root / job_id / "animation.mp4").resolve()
    if root not in output.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    status_path = output.parent / "status.json"
    if not status_path.is_file():
        raise HTTPException(status_code=404, detail="3D animation not found")
    status = json.loads(status_path.read_text(encoding="utf-8"))
    if status.get("status") in {"queued", "running"}:
        raise HTTPException(status_code=409, detail="3D render is still running")
    if status.get("status") != "completed" or not output.is_file():
        raise HTTPException(status_code=422, detail="3D render failed")
    return FileResponse(path=output, media_type="video/mp4", filename=job_id + "-3d.mp4", headers={"Cache-Control": "private, no-store"})


@app.get("/v1/jobs/{job_id}/storyboard")
def download_storyboard(job_id: str, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{6,80}", job_id):
        raise HTTPException(status_code=400, detail="Invalid job id")
    root = WORK_DIR.resolve()
    output = (root / job_id / "storyboard.mp4").resolve()
    if root not in output.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    status_path = output.parent / "status.json"
    if not status_path.is_file():
        raise HTTPException(status_code=404, detail="Storyboard video not found")
    status = json.loads(status_path.read_text(encoding="utf-8"))
    if status.get("status") == "queued" or status.get("status") == "running":
        raise HTTPException(status_code=409, detail="Storyboard render is still running")
    if status.get("status") != "completed" or not output.is_file():
        raise HTTPException(status_code=422, detail="Storyboard render failed")
    return FileResponse(
        path=output,
        media_type="video/mp4",
        filename=f"{job_id}-storyboard.mp4",
        headers={"Cache-Control": "private, no-store"},
    )


@app.post("/v1/render/concat")
def render_concat(request: RenderRequest, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise HTTPException(status_code=503, detail="FFmpeg is not installed in this worker image")
    root = WORK_DIR.resolve()
    paths = [Path(p).resolve() for p in request.clips]
    if any(root not in p.parents or not p.is_file() for p in paths):
        raise HTTPException(status_code=400, detail="Each clip must be an existing file inside WORK_DIR")
    job_dir = (WORK_DIR / request.job_id).resolve()
    if root not in job_dir.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    job_dir.mkdir(parents=True, exist_ok=True)
    list_file = job_dir / "concat.txt"
    output = job_dir / request.output_name
    # Escape concat-demuxer paths; shell is never invoked.
    def quote_concat_path(path: Path) -> str:
        return path.as_posix().replace("'", "'\\''")
    list_file.write_text("".join(f"file '{quote_concat_path(p)}'\n" for p in paths), encoding="utf-8")
    command = [
        ffmpeg, "-hide_banner", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file), "-vf",
        f"scale={request.width}:{request.height}:force_original_aspect_ratio=decrease,"
        f"pad={request.width}:{request.height}:(ow-iw)/2:(oh-ih)/2,fps={request.fps},format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=900, check=False)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Render exceeded the 15-minute request limit; use an asynchronous job worker")
    if result.returncode:
        raise HTTPException(status_code=422, detail={"message": "FFmpeg render failed", "stderr": result.stderr[-3000:]})
    return {"ok": True, "job_id": request.job_id, "output_path": str(output), "bytes": output.stat().st_size}


@app.get("/")
def root():
    return {"service": "IVTECH Native Production Engine", "health": "/health", "docs": "/docs"}
