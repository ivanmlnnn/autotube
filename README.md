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
- The native story planner is deterministic/rule-based. It is not a neural LLM and does not call external AI generation services.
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

The Python worker now includes an authenticated `POST /v1/render/storyboard` endpoint. It creates original procedural stickman scene cards with Pillow and encodes them into a vertical MP4 with FFmpeg. This is a deterministic storyboard/slideshow renderer, not neural image generation or character animation. It currently has no voice-over, music, or sound track. The endpoint returns a worker-local output path; production download delivery and a hosted worker are still required before the dashboard can use it end-to-end.

The worker image installs Pillow, FFmpeg, and DejaVu fonts. Contract tests cover request validation and the generated 720×1280 scene frames. Run them from `workers/python-engine`:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```
