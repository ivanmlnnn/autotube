# IVTECH Native Production Engine

Python worker for the AutoTube pipeline. This is an independently deployable worker, not a Vercel function.

## What is implemented
- Auth-protected health endpoint.
- Structured story-plan generation: hook/stakes/clue/reversal/reveal/comment beats.
- Per-scene visual prompts, camera directions and sound-design cues.
- FFmpeg concatenation and vertical 9:16 export for clips already placed in the worker workspace.
- Path validation to prevent arbitrary filesystem reads and command injection (FFmpeg args are passed as an argument array).

## What is deliberately not claimed
This service does not yet generate original images or video with a neural model. It does not call Claude, Kling, Runway, Pika, or any third-party generation API. The planning endpoint creates a structured production blueprint, not a finished script/video. Neural generation requires selecting and licensing compatible open-weight models, providing GPU capacity, and implementing/testing a local model runtime. Model weights are not bundled in this repository.

## Run
```bash
pip install -r requirements.txt
ENGINE_API_TOKEN='set-a-long-random-secret' uvicorn app.main:app --host 0.0.0.0 --port 8080
```

## Deploy
Build from this directory using the included Dockerfile. Set:
- `ENGINE_API_TOKEN`: long random secret shared securely with the API service.
- `WORK_DIR`: writable worker storage path (default `/tmp/ivtech-engine`).

For persistent outputs, attach object storage or a persistent volume; ephemeral container disk is not durable. Keep the worker private where possible and call it only from the authenticated control API.

## Endpoints
- `GET /health`
- `POST /v1/plan`
- `POST /v1/render/concat`

Pass `X-Engine-Token` for protected endpoints when `ENGINE_API_TOKEN` is configured.
