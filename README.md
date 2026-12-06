# IVTECH AUTOTUBE

IVTECH Stickman Stories production manager and native story-planning workspace.

## Current verified scope
- Next.js manager deployed from the GitHub main branch.
- Native rule-based story planner with five story pillars.
- Six-beat story structure: hook, stakes, clue, reversal, reveal, audience question.
- Timed storyboard with narration, action, visual prompt, caption, and sound direction.
- Browser-local draft saving and JSON export.
- Health endpoint reports database and optional integration configuration without exposing secrets.
- Python/FFmpeg worker scaffold is under `workers/python-engine`.

## Important capability boundaries
- The native story planner is deterministic/rule-based. It is not a neural LLM and does not call external AI generation services.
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
