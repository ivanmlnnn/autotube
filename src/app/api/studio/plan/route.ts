import { NextRequest, NextResponse } from "next/server";
import { generateNativeStory, NATIVE_PILLARS, NATIVE_CATEGORIES, type NativePillar, type NativeCategory, type StoryMode } from "@/lib/native-story-engine";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const topic = typeof body.topic === "string" ? body.topic.trim() : "";
    const pillar = body.pillar;
    const duration = Number(body.duration);
    const category = body.category;
    const mode = body.mode;
    const sourceNotes = typeof body.sourceNotes === "string" ? body.sourceNotes.slice(0, 5000) : "";
    const sourceUrls = typeof body.sourceUrls === "string" ? body.sourceUrls.split(/\r?\n/).map((url: string) => url.trim()).filter(Boolean).slice(0, 5) : [];

    if (topic.length < 8 || topic.length > 400) return NextResponse.json({ error: "Topic must contain 8–400 characters." }, { status: 400 });
    if (!NATIVE_PILLARS.some((item) => item.id === pillar)) return NextResponse.json({ error: "Choose a valid story pillar." }, { status: 400 });
    if (!NATIVE_CATEGORIES.some((item) => item.id === category)) return NextResponse.json({ error: "Choose a valid topic category." }, { status: 400 });
    if (!["fact", "myth", "legend", "inspired", "tragedy"].includes(mode)) return NextResponse.json({ error: "Choose a valid editorial mode." }, { status: 400 });
    if (sourceUrls.some((url: string) => !url.startsWith("https://"))) return NextResponse.json({ error: "Source links must use HTTPS." }, { status: 400 });
    if (![35, 45, 55].includes(duration)) return NextResponse.json({ error: "Duration must be 35, 45 or 55 seconds." }, { status: 400 });

    const story = generateNativeStory({
      topic,
      category: category as NativeCategory,
      mode: mode as StoryMode,
      sourceNotes,
      sourceUrls,
      pillar: pillar as NativePillar,
      duration: duration as 35 | 45 | 55,
    });
    return NextResponse.json({ story }, { headers: { "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ error: "Could not generate the story plan. Check the input and try again." }, { status: 400 });
  }
}
