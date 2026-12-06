import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const WORKER_URL = process.env.ENGINE_API_URL?.replace(/\/$/, "");
const WORKER_TOKEN = process.env.ENGINE_API_TOKEN;

export async function GET(
  _request: NextRequest,
  context: { params: Promise<{ jobId: string }> },
) {
  if (!WORKER_URL || !WORKER_TOKEN) {
    return NextResponse.json({ error: "Render worker is not configured." }, { status: 503 });
  }
  const { jobId } = await context.params;
  if (!/^[a-zA-Z0-9_-]{6,80}$/.test(jobId)) {
    return NextResponse.json({ error: "Invalid job id." }, { status: 400 });
  }
  try {
    const upstream = await fetch(
      `${WORKER_URL}/v1/jobs/${encodeURIComponent(jobId)}/storyboard`,
      {
        headers: { "X-Engine-Token": WORKER_TOKEN },
        cache: "no-store",
        signal: AbortSignal.timeout(30_000),
      },
    );
    if (!upstream.ok || !upstream.body) {
      return NextResponse.json({ error: upstream.status === 404 ? "Video not found." : "Could not retrieve rendered video." }, { status: upstream.status || 502 });
    }
    return new Response(upstream.body, {
      status: 200,
      headers: {
        "Content-Type": "video/mp4",
        "Content-Disposition": `attachment; filename="ivtech-${jobId}.mp4"`,
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
      },
    });
  } catch {
    return NextResponse.json({ error: "Render worker is unreachable." }, { status: 502 });
  }
}
