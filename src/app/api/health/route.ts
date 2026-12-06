import { NextResponse } from "next/server";
import { getDb } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  let database = "not_configured";
  if (process.env.DATABASE_URL) {
    try {
      const sql = getDb();
      await sql`select 1`;
      database = "connected";
    } catch {
      database = "error";
    }
  }
  return NextResponse.json({
    ok: database === "connected",
    service: "ivtech-autotube",
    nativeStudioReady: true,
    pipelineReady: false,
    checks: {
      database,
      nativeStoryEngine: "rule_based_ready",
      pythonRenderer: process.env.RENDER_SERVICE_URL && process.env.RENDER_SERVICE_TOKEN ? "configured_unverified" : "not_configured",
      youtubeOAuth: process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET && process.env.GOOGLE_REDIRECT_URI ? "configured_unverified" : "not_configured",
    },
  }, { status: database === "error" ? 503 : 200, headers: { "Cache-Control": "no-store" } });
}
