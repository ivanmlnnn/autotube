# IVTECH AUTOTUBE

IVTECH Stickman Stories production manager and native story-planning workspace.

## Editorial coverage
The Native Studio accepts open-ended topics and supports:
- Indonesian history, national heroes and post-1945 history.
- Indonesian legends, folklore and regional traditions.
- World mythology, including Greek and Norse traditions.
- World history, ancient civilizations and archaeology.
- Nature, natural disasters, survival and science facts.
- Factual documentary, mythology, folklore, inspired fiction and sensitive tragedy modes.

## Current verified scope
- Next.js manager deployed from the GitHub main branch.
- Native rule-based story planner with five narrative pillars and topic categories.
- Six-beat story structure with timed scenes, narration, action, visual direction, captions and sound cues.
- Research notes and up to five HTTPS source references can be attached to a story plan.
- Output distinguishes facts needing research from mythology/folklore.
- Editorial warnings for unsourced facts, disputed claims, tragedies and respectful treatment of victims/survivors.
- Browser-local draft saving and JSON export.
- Python/FFmpeg worker scaffold is under `workers/python-engine`.

## Important capability boundaries
- The native story planner is deterministic/rule-based. It is not a neural LLM and does not call external AI generation services. Its current story templates are English; Indonesian TTS voice support is available, but full Indonesian script localization remains unfinished.
- Source URLs are references, not proof that claims have been checked. Factual claims must be verified against primary or reputable sources before publishing.
- Mythology and folklore are labelled as traditional accounts, not automatically as documented history.
- Image/video generation models are not yet installed or running.
- Python renderer source exists, but a hosted worker is not deployed or connected yet.
- YouTube OAuth, publishing and analytics sync are not verified.
- Drafts are stored in the current browser only until authenticated cloud persistence is implemented.
- Human review is required before publishing.

## Run locally
```bash
npm install
npm run dev
```

## Server-only environment variables
See `.env.example`. Never prefix secrets with `NEXT_PUBLIC_` or commit real values.

## Security
The episode listing API requires `AUTOTUBE_INTERNAL_READ_TOKEN` as a Bearer token. Keep it server-side. Do not expose it in browser JavaScript.

## Python engine contract tests
Run from `workers/python-engine` after installing `requirements.txt`:

```bash
python -m unittest discover -s tests -v
```

These tests cover request validation and render filename/clip-count constraints. They do not prove that a hosted renderer or visual-generation model is deployed.

## Native stickman storyboard renderer

The Python worker includes an authenticated asynchronous `POST /v1/render/storyboard` job endpoint, `GET /v1/jobs/{job_id}` status polling, and authenticated MP4 download. It creates original procedural stickman scene cards with Pillow, optionally synthesizes Indonesian (`id`) or English narration with local eSpeak NG, and encodes a vertical MP4 with FFmpeg. This is a deterministic storyboard/slideshow renderer, not neural image generation or character animation. No background music is bundled. Jobs and status files persist under `WORK_DIR`; production must mount durable storage there.

The worker image installs Pillow, FFmpeg, DejaVu fonts, and eSpeak NG. Contract and integration tests cover request validation, the generated 720×1280 scene frames, authenticated asynchronous rendering, local voice-over, status polling, and MP4 download. Run them from `workers/python-engine`:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

### Self-hosted worker deployment

A Docker Compose deployment is provided in `workers/python-engine/compose.yaml`. On a Linux host with Docker Compose:

1. Copy `.env.example` to `.env` and set a unique `ENGINE_API_TOKEN` (at least 32 random bytes).
2. Run `docker compose up -d --build`.
3. Put the worker behind HTTPS and restrict inbound access; the compose file binds port 8080 to loopback only.
4. Configure Vercel environment variables `ENGINE_API_URL` (the worker's private HTTPS base URL) and `ENGINE_API_TOKEN` (the same secret).
5. Set `WORK_DIR` to durable mounted storage. Do not use ephemeral container storage for production jobs.

The dashboard render action uses an asynchronous worker job and polls status before enabling MP4 download. The worker still requires a separately provisioned host; the repository does not create cloud infrastructure automatically. No YouTube OAuth credentials or publishing permission are configured by this repository.
