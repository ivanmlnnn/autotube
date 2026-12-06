import { NextResponse } from "next/server";
import { getDb } from "@/lib/db";
export const runtime = "nodejs";
export async function GET() {
  try {
    const sql = getDb();
    const rows = await sql`select id, title, logline, genre, language, status, target_duration_seconds, created_at from episodes order by created_at desc limit 50`;
    return NextResponse.json({ episodes: rows });
  } catch {
    return NextResponse.json({ error: "Episode service unavailable" }, { status: 503 });
  }
}
