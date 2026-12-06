# IVTECH AUTOTUBE — Independent Production Engine Blueprint

## Purpose

Build an independently operated, self-hostable short-form animation studio. Public product behavior is used as a design benchmark; no proprietary source code, private model weights, credentials, undocumented endpoints, or protected assets are copied.

The target is a repeatable 9:16 animated story pipeline with persistent character identity, shot planning, directed motion, Indonesian/English narration, synchronized captions, sound design, rendering, quality checks, and an approval-gated YouTube publishing stage.

## Product patterns to learn from public documentation

### Claude-like production orchestration

Implement the *patterns*, not Claude's private implementation:
- A planner breaks a request into typed tasks and a bounded execution graph.
- Tool calls have explicit JSON schemas, input validation, timeouts, and audit records.
- A researcher gathers source notes and distinguishes documented fact, disputed claim, folklore, mythology, and dramatization.
- A writer produces a structured script with scene beats, dialogue, narration, and source references.
- An independent critic checks factual support, story logic, timing, language, safety, and originality.
- Failed tasks can be retried with bounded attempts; critical failures stop the job (fail closed).
- Reusable project instructions and character bibles are versioned and cached locally.

### Kling-like visual production patterns

Implement original equivalents of publicly described creative controls:
- Text-to-storyboard and reference-image-to-scene workflows.
- Multi-shot storyboards with per-shot duration, camera, action, and transition.
- Persistent reusable character/prop/environment elements.
- First-frame and last-frame constraints for planned transitions.
- Motion direction and camera controls (pan, tilt, dolly, orbit, tracking).
- Audio tracks aligned to shots, with dialogue and effects kept as separate stems.
- Preview, regenerate-one-shot, and stitch-final workflows.

These are feature goals, not a claim that our current renderer already supports them.

## Target architecture

1. **Studio UI** — topic, category, mode, language, duration, style bible, character library, storyboard editor, preview, QC, and approval.
2. **Story Orchestrator** — local workflow engine with typed task contracts, deterministic state transitions, retry limits, job logs, and cancellation.
3. **Research & Fact Ledger** — source URL, claim, evidence excerpt, confidence, dispute status, and editorial treatment. No unsupported claim is promoted to fact.
4. **Script Director** — hook, stakes, clue progression, reversal, payoff, ending question; per-scene narration/dialogue and target duration.
5. **Asset Bible** — stable IDs and versioned descriptions for characters, outfits, props, locations, materials, and lighting.
6. **Shot Planner** — camera, framing, lens feel, action, blocking, start/end pose, duration, and transition per shot.
7. **3D Scene Engine** — Blender headless Python scenes, reusable rigged stickman characters, procedural sets/props, keyframes, camera paths, lighting, and render layers. Prefer deterministic 3D animation for identity and continuity rather than pretending a static slideshow is 3D video.
8. **Voice Engine** — local Indonesian and English TTS adapters; voice profile, pronunciation dictionary, per-line timing, and generated WAV stems. The Indonesian voice must be quality-tested before being labelled production-ready.
9. **Lip-sync & Audio** — phoneme/viseme timing, mouth shapes, ambience, foley, music bed, ducking, loudness normalization, and subtitles from the same timed transcript.
10. **Compositor** — FFmpeg assembly of rendered shots, audio stems, captions, transitions, safe areas, 1080x1920 output, and thumbnail frame.
11. **QC Gate** — validate duration, aspect ratio, resolution, audio peaks/silence, subtitle bounds, missing frames/assets, shot continuity, source coverage, and human review flags.
12. **Publishing Adapter** — YouTube OAuth with least-privilege scopes, private/unlisted staging, explicit publish approval, scheduled publishing, and analytics ingestion. Never publish without authorization and approval.
13. **Observability & Storage** — durable job queue, persistent database, object storage, checksums, provenance, metrics, logs, and retention policies.

## Job contract

Each job should move through:
`created -> researching -> scripted -> storyboarded -> assets_ready -> voice_ready -> animating -> compositing -> quality_check -> awaiting_approval -> scheduled/published`

Terminal states: `rejected`, `failed`, `cancelled`.

Every stage records input/output hashes, engine version, duration, retries, warnings, and artifact paths. A worker restart must not silently leave a job marked as running forever.

## Character and visual consistency

- Every recurring character has an immutable character ID and versioned model/rig.
- Store front, side, and three-quarter reference renders plus palette/material definitions.
- Use the same rig, proportions, and material settings across shots.
- Scene-specific motion changes poses and actions, not the character's underlying identity.
- Each shot declares the character IDs and asset IDs it uses.
- Regenerate only the failed shot where possible; do not regenerate the whole episode unnecessarily.

## Rendering standard

Initial delivery target: 1080x1920, 30 fps, H.264 MP4, AAC audio, readable captions, safe margins, consistent visual identity. Lower-resolution previews may be used for iteration. Render settings are configurable to match available CPU/GPU resources.

## Security and reliability

- Keep secrets server-side; never expose engine tokens in browser responses.
- Authenticate every worker endpoint and use constant-time token comparison.
- Enforce request size, path, file-type, duration, concurrency, and resource limits.
- Use a durable queue and idempotency keys before production use.
- Restrict renderer filesystem access to per-job workspaces.
- Pin and scan dependencies; run tests and container builds in CI.
- Keep the YouTube publishing token separate from rendering credentials.
- Default to private/unlisted staging and require explicit approval before public release.

## Current baseline and honest gaps

The repository currently has a deterministic story planner, a storyboard-card renderer, local eSpeak NG narration, FFmpeg rendering, asynchronous job status, and API proxy scaffolding. Indonesian TTS voice selection has been added, but script localization and voice quality validation remain incomplete.

The current renderer is **not yet** a rigged 3D animation engine. There is no deployed durable worker, production job queue, full lip-sync, finished sound-design pipeline, or verified automatic YouTube publishing pipeline. The Vercel app cannot substitute for a persistent render host.

## Delivery milestones

1. **M1 — Reliable core:** durable queue, worker health, job recovery, per-job artifacts, secure API, integration tests.
2. **M2 — Language:** Indonesian-first script localization, pronunciation lexicon, natural Indonesian voice evaluation, timed captions, English option.
3. **M3 — Real 3D:** Blender scene template, reusable stickman rig, procedural room/street/house/car props, camera paths, keyframe animation, repeatable render.
4. **M4 — Performance:** dialogue timing, visemes/lip-sync, facial/pose library, foley and music stems, transitions, visual continuity checks.
5. **M5 — Editorial intelligence:** research ledger, claim verification workflow, story critic, retention-aware pacing, originality checks.
6. **M6 — YouTube operations:** OAuth, upload to private staging, metadata/thumbnail, approval-gated scheduling, analytics feedback loop.

## Definition of done

A feature is complete only when a real integration test produces and validates an artifact or performs a verified authorized action. UI labels, a prompt template, a mocked response, or a successful build alone do not count as a working production capability.
