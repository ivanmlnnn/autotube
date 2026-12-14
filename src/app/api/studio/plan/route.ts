import { NextRequest, NextResponse } from "next/server";
import {
  generateNativeStory,
  NATIVE_PILLARS,
  NATIVE_CATEGORIES,
  type NativePillar,
  type NativeCategory,
  type StoryMode,
} from "@/lib/native-story-engine";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const MAX_BODY_BYTES = 12 * 1024;

function isHttpsUrl(value: string): boolean {
  try {
    const parsed = new URL(value);
    return parsed.protocol === "https:" && Boolean(parsed.hostname) && !parsed.username && !parsed.password;
  } catch {
    return false;
  }
}

export async function POST(request: NextRequest) {
  const contentType = request.headers.get("content-type") ?? "";
  if (!contentType.toLowerCase().includes("application/json")) {
    return NextResponse.json({ error: "Content-Type must be application/json." }, { status: 415 });
  }

  const declaredLength = Number(request.headers.get("content-length") ?? "0");
  if (declaredLength > MAX_BODY_BYTES) {
    return NextResponse.json({ error: "Request body is too large." }, { status: 413 });
  }

  try {
    const rawBody = await request.text();
    if (new TextEncoder().encode(rawBody).byteLength > MAX_BODY_BYTES) {
      return NextResponse.json({ error: "Request body is too large." }, { status: 413 });
    }

    const body: unknown = JSON.parse(rawBody);
    if (!body || typeof body !== "object" || Array.isArray(body)) {
      return NextResponse.json({ error: "Request body must be a JSON object." }, { status: 400 });
    }

    const input = body as Record<string, unknown>;
    const topic = typeof input.topic === "string" ? input.topic.trim() : "";
    const pillar = input.pillar;
    const duration = Number(input.duration);
    const category = input.category;
    const mode = input.mode;
    const language = input.language === "en" ? "en" : "id";
    const region = typeof input.region === "string" ? input.region.trim().slice(0, 160) : "";
    const era = typeof input.era === "string" ? input.era.trim().slice(0, 120) : "";
    const sourceNotes = typeof input.sourceNotes === "string" ? input.sourceNotes.slice(0, 5000) : "";
    const sourceUrls =
      typeof input.sourceUrls === "string"
        ? input.sourceUrls.split(/\r?\n/).map((url) => url.trim()).filter(Boolean).slice(0, 5)
        : [];

    if (topic.length < 8 || topic.length > 400) {
      return NextResponse.json({ error: "Topic must contain 8–400 characters." }, { status: 400 });
    }
    if (!NATIVE_PILLARS.some((item) => item.id === pillar)) {
      return NextResponse.json({ error: "Choose a valid story pillar." }, { status: 400 });
    }
    if (!NATIVE_CATEGORIES.some((item) => item.id === category)) {
      return NextResponse.json({ error: "Choose a valid topic category." }, { status: 400 });
    }
    if (!["fact", "myth", "legend", "inspired", "tragedy"].includes(String(mode))) {
      return NextResponse.json({ error: "Choose a valid editorial mode." }, { status: 400 });
    }
    if (sourceUrls.some((url) => !isHttpsUrl(url))) {
      return NextResponse.json({ error: "Source links must be valid HTTPS URLs." }, { status: 400 });
    }
    if (![35, 45, 55].includes(duration)) {
      return NextResponse.json({ error: "Duration must be 35, 45 or 55 seconds." }, { status: 400 });
    }

    const story = generateNativeStory({
      topic,
      category: category as NativeCategory,
      mode: mode as StoryMode,
      sourceNotes,
      sourceUrls,
      pillar: pillar as NativePillar,
      duration: duration as 35 | 45 | 55,
      language,
      region,
      era,
    });
    return NextResponse.json({ story }, { headers: { "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json(
      { error: "Could not generate the story plan. Check the input and try again." },
      { status: 400 },
    );
  }
}
