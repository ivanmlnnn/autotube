from __future__ import annotations

import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.visual_render import create_storyboard_frames

APP_VERSION = "0.1.1"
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


class StoryboardRenderRequest(BaseModel):
    job_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{6,80}$")
    title: str = Field(min_length=3, max_length=120)
    scenes: list[StoryboardScene] = Field(min_length=4, max_length=12)
    duration_seconds: int = Field(default=45, ge=15, le=90)
    width: int = Field(default=720, ge=360, le=1080)
    height: int = Field(default=1280, ge=640, le=1920)
    fps: int = Field(default=24, ge=12, le=30)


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


@app.post("/v1/render/storyboard")
def render_storyboard(request: StoryboardRenderRequest, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise HTTPException(status_code=503, detail="FFmpeg is not installed in this worker image")
    root = WORK_DIR.resolve()
    job_dir = (root / request.job_id).resolve()
    if root not in job_dir.parents:
        raise HTTPException(status_code=400, detail="Invalid job directory")
    job_dir.mkdir(parents=True, exist_ok=True)
    try:
        frames = create_storyboard_frames(
            job_dir,
            request.title,
            [scene.model_dump() for scene in request.scenes],
        )
    except (OSError, ValueError) as error:
        raise HTTPException(status_code=422, detail=f"Could not create storyboard frames: {error}")
    list_file = job_dir / "storyboard.txt"
    output = job_dir / "storyboard.mp4"
    seconds_per_scene = request.duration_seconds / len(frames)
    def quote_concat_path(path: Path) -> str:
        return path.as_posix().replace("'", "'\\''")
    entries = []
    for frame in frames:
        entries.append(f"file '{quote_concat_path(frame)}'\\n")
        entries.append(f"duration {seconds_per_scene:.4f}\\n")
    entries.append(f"file '{quote_concat_path(frames[-1])}'\\n")
    list_file.write_text("".join(entries), encoding="utf-8")
    command = [
        ffmpeg, "-hide_banner", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file), "-t", str(request.duration_seconds),
        "-vf",
        f"scale={request.width}:{request.height}:force_original_aspect_ratio=decrease,"
        f"pad={request.width}:{request.height}:(ow-iw)/2:(oh-ih)/2,fps={request.fps},format=yuv420p",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-movflags", "+faststart", str(output),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Storyboard render exceeded the 5-minute limit")
    if result.returncode or not output.is_file() or output.stat().st_size == 0:
        raise HTTPException(status_code=422, detail={"message": "Storyboard render failed", "stderr": result.stderr[-2500:]})
    return {
        "ok": True,
        "job_id": request.job_id,
        "render_type": "procedural_stickman_storyboard",
        "audio": "none",
        "model_generated_visuals": False,
        "output_path": str(output),
        "bytes": output.stat().st_size,
        "duration_seconds": request.duration_seconds,
    }


@app.get("/v1/jobs/{job_id}/storyboard")
def download_storyboard(job_id: str, x_engine_token: str | None = Header(default=None)):
    authorize(x_engine_token)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{6,80}", job_id):
        raise HTTPException(status_code=400, detail="Invalid job id")
    root = WORK_DIR.resolve()
    output = (root / job_id / "storyboard.mp4").resolve()
    if root not in output.parents or not output.is_file():
        raise HTTPException(status_code=404, detail="Storyboard video not found")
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
