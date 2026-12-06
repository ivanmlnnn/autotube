import { NextResponse } from "next/server";
import { getDb } from "@/lib/db";
export const runtime = "nodejs";
export async function GET() {
  let database = "not_configured";
  if (process.env.DATABASE_URL) {
    try { const sql = getDb(); await sql`select 1`; database = "connected"; }
    catch { database = "error"; }
  }
  return NextResponse.json({
    ok: database === "connected",
    service: "ivtech-autotube",
    pipelineReady: false,
    checks: { database, youtubeConfigured: Boolean(process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET && process.env.GOOGLE_REDIRECT_URI), cronConfigured: Boolean(process.env.CRON_SECRET), aiConfigured: Boolean(process.env.OPENAI_API_KEY || process.env.GOOGLE_AI_API_KEY), rendererConfigured: Boolean(process.env.RENDER_SERVICE_URL && process.env.RENDER_SERVICE_TOKEN) }
  }, { status: database === "error" ? 503 : 200 });
}
