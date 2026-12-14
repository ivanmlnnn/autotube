import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const WORKER_URL = process.env.ENGINE_API_URL?.replace(/\/$/, "");
const WORKER_TOKEN = process.env.ENGINE_API_TOKEN;
const RENDER_MODE = process.env.ENGINE_RENDER_MODE === "storyboard" ? "storyboard" : "3d";

export async function POST(request: NextRequest) {
  if (!WORKER_URL || !WORKER_TOKEN) {
    return NextResponse.json(
      { error: "Render worker belum dikonfigurasi. ENGINE_API_URL dan ENGINE_API_TOKEN wajib tersedia di deployment." },
      { status: 503 },
    );
  }

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return NextResponse.json({ error: "Body must be an object." }, { status: 400 });
  }

  const input = body as Record<string, unknown>;
  const title = typeof input.title === "string" ? input.title.trim() : "";
  const duration = Number(input.duration_seconds);
  const scenes = input.scenes;
  const voice = input.voice;
  const visualMode = typeof input.visualMode === "string" ? input.visualMode : "auto";
  const category = typeof input.category === "string" ? input.category.slice(0, 100) : "";
  const storyMode = typeof input.storyMode === "string" ? input.storyMode.slice(0, 40) : "";
  const region = typeof input.region === "string" ? input.region.slice(0, 160) : "";
  const era = typeof input.era === "string" ? input.era.slice(0, 120) : "";
  if (title.length < 3 || title.length > 120 || ![35, 45, 55].includes(duration)) {
    return NextResponse.json({ error: "Title or duration is invalid." }, { status: 400 });
  }
  if (!Array.isArray(scenes) || scenes.length < 4 || scenes.length > 12) {
    return NextResponse.json({ error: "Storyboard must contain 4–12 scenes." }, { status: 400 });
  }
  const safeScenes = scenes.map((scene) => {
    if (!scene || typeof scene !== "object") return null;
    const item = scene as Record<string, unknown>;
    const caption = typeof item.caption === "string" ? item.caption.trim().slice(0, 240) : "";
    const narration = typeof item.narration === "string" ? item.narration.trim().slice(0, 700) : "";
    if (!caption && !narration) return null;
    return {
      caption: caption || narration.slice(0, 240),
      narration,
      action: typeof item.action === "string" ? item.action.trim().slice(0, 500) : "",
      visualPrompt: typeof item.visualPrompt === "string" ? item.visualPrompt.trim().slice(0, 1200) : "",
      actionSequence: Array.isArray(item.actionSequence) ? item.actionSequence.filter((v): v is string => typeof v === "string").slice(0, 8) : [],
      characterIds: Array.isArray(item.characterIds) ? item.characterIds.filter((v): v is string => typeof v === "string").slice(0, 8) : [],
      propIds: Array.isArray(item.propIds) ? item.propIds.filter((v): v is string => typeof v === "string").slice(0, 12) : [],
      camera: typeof item.camera === "string" ? item.camera.slice(0, 240) : "",
      sound: typeof item.sound === "string" ? item.sound.trim().slice(0, 240) : "",
      start: typeof item.start === "number" ? item.start : null,
      duration: typeof item.duration === "number" ? item.duration : null,
    };
  });
  if (safeScenes.some((scene) => scene === null)) {
    return NextResponse.json({ error: "Every scene needs a caption or narration." }, { status: 400 });
  }
  const jobId = crypto.randomUUID().replaceAll("-", "");
  try {
    const endpoint = RENDER_MODE === "3d" ? "/v1/render/3d" : "/v1/render/storyboard";
    const renderPayload = RENDER_MODE === "3d"
      ? { job_id: jobId, title, duration_seconds: Math.min(duration, 60), fps: 24, voice: voice === "id" || voice === "en-gb" || voice === "en-au" ? voice : "en-us", visual_mode: visualMode, category, story_mode: storyMode, region, era, scenes: safeScenes.map((scene) => ({ caption: scene!.caption, narration: scene!.narration, action: scene!.action, visual_prompt: scene!.visualPrompt, action_sequence: scene!.actionSequence, character_ids: scene!.characterIds, prop_ids: scene!.propIds, camera: scene!.camera, sound: scene!.sound, start: scene!.start, duration: scene!.duration })) }
      : { job_id: jobId, title, scenes: safeScenes, duration_seconds: duration, width: 720, height: 1280, fps: 24, voice: voice === "id" || voice === "en-gb" || voice === "en-au" ? voice : "en-us" };
    const upstream = await fetch(`${WORKER_URL}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Engine-Token": WORKER_TOKEN },
      body: JSON.stringify(renderPayload),
      cache: "no-store",
      signal: AbortSignal.timeout(310_000),
    });
    const result = await upstream.json().catch(() => ({}));
    if (!upstream.ok) {
      return NextResponse.json(
        { error: typeof result.detail === "string" ? result.detail : "Worker render failed." },
        { status: upstream.status },
      );
    }
    return NextResponse.json({
      ok: true,
      jobId,
      renderType: RENDER_MODE === "3d" ? "context_aware_procedural_3d" : result.render_type,
      audio: result.audio ?? (RENDER_MODE === "3d" ? "not_yet_integrated" : "none"),
      bytes: result.bytes,
      downloadUrl: `/api/studio/render/${jobId}`,
    }, { headers: { "Cache-Control": "no-store" } });
  } catch (error) {
    const message = error instanceof Error && error.name === "TimeoutError"
      ? "Render timed out. Try a shorter storyboard."
      : "Render worker is unreachable.";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
