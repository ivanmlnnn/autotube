import { NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const ENGINE_URL = process.env.ENGINE_API_URL?.replace(/\/$/, "");
const ENGINE_TOKEN = process.env.ENGINE_API_TOKEN;

export async function GET() {
  if (!ENGINE_URL || !ENGINE_TOKEN) {
    return NextResponse.json({
      ok: false,
      stage: "cloudflare_config",
      message: "ENGINE_API_URL or ENGINE_API_TOKEN is missing in the Cloudflare deployment.",
    }, { status: 503, headers: { "Cache-Control": "no-store" } });
  }

  try {
    const healthResponse = await fetch(`${ENGINE_URL}/health`, {
      cache: "no-store",
      signal: AbortSignal.timeout(8_000),
    });
    if (!healthResponse.ok) {
      return NextResponse.json({
        ok: false,
        stage: "railway_health",
        upstreamStatus: healthResponse.status,
        message: "Railway responded, but its health endpoint is not healthy.",
      }, { status: 502, headers: { "Cache-Control": "no-store" } });
    }

    const health = await healthResponse.json() as Record<string, unknown>;
    const probeId = `autotube-auth-probe-${crypto.randomUUID().replaceAll("-", "")}`;
    const authResponse = await fetch(
      `${ENGINE_URL}/v1/jobs/${probeId}`,
      {
        headers: { "X-Engine-Token": ENGINE_TOKEN },
        cache: "no-store",
        signal: AbortSignal.timeout(8_000),
      },
    );

    const authenticated = authResponse.status === 404;
    const configured = authResponse.status !== 503;
    const ready = health.ok === true && health.blender === true && health.ffmpeg === true && authenticated;

    return NextResponse.json({
      ok: ready,
      stage: ready ? "ready" : !configured ? "railway_secret" : !authenticated ? "cloudflare_railway_auth" : "engine_runtime",
      engine: {
        service: health.service ?? null,
        version: health.version ?? null,
        blender: health.blender === true,
        ffmpeg: health.ffmpeg === true,
        protectedRoutesConfigured: health.protected_routes_configured === true,
      },
      authentication: authenticated ? "passed" : authResponse.status === 401 ? "token_mismatch" : authResponse.status === 503 ? "engine_token_missing" : `unexpected_http_${authResponse.status}`,
      message: ready
        ? "Cloudflare can reach Railway; engine runtime and API authentication are healthy."
        : "The diagnostic identified a failing stage. Check stage and authentication fields.",
    }, { status: ready ? 200 : 502, headers: { "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({
      ok: false,
      stage: "railway_unreachable",
      message: "Cloudflare cannot reach the Railway render engine. Check Railway deployment and public networking.",
    }, { status: 502, headers: { "Cache-Control": "no-store" } });
  }
}
