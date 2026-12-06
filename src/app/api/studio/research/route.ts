import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const INDONESIAN_CATEGORIES = new Set(["indonesia_history", "indonesia_legend", "nature_disaster"]);

function cleanExcerpt(value: unknown): string {
  if (typeof value !== "string") return "";
  return value
    .replace(/<[^>]*>/g, " ")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 700);
}

async function searchWikipedia(language: "id" | "en", topic: string) {
  const endpoint = new URL(`https://${language}.wikipedia.org/w/rest.php/v1/search/page`);
  endpoint.searchParams.set("q", topic);
  endpoint.searchParams.set("limit", "5");
  const response = await fetch(endpoint, {
    headers: { "User-Agent": "IVTECH-AUTOTUBE/0.2 (source discovery; contact: project maintainer)" },
    cache: "no-store",
    signal: AbortSignal.timeout(8000),
  });
  if (!response.ok) return [];
  const data = await response.json() as { pages?: Array<{ title?: string; key?: string; excerpt?: string; description?: string }> };
  return (data.pages ?? []).slice(0, 5).map((page) => ({
    title: page.title ?? "Untitled source",
    excerpt: cleanExcerpt(page.excerpt || page.description),
    url: `https://${language}.wikipedia.org/wiki/${encodeURIComponent(page.key || page.title || "")}`,
    language,
    sourceType: "encyclopedia_lead",
    verification: "LEAD_ONLY",
  }));
}

export async function POST(request: NextRequest) {
  if (!(request.headers.get("content-type") ?? "").toLowerCase().includes("application/json")) {
    return NextResponse.json({ error: "Content-Type must be application/json." }, { status: 415 });
  }
  const declaredLength = Number(request.headers.get("content-length") ?? "0");
  if (declaredLength > 2048) {
    return NextResponse.json({ error: "Request body is too large." }, { status: 413 });
  }
  let body: unknown;
  try {
    const rawBody = await request.text();
    if (new TextEncoder().encode(rawBody).byteLength > 2048) {
      return NextResponse.json({ error: "Request body is too large." }, { status: 413 });
    }
    body = JSON.parse(rawBody);
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return NextResponse.json({ error: "Body must be an object." }, { status: 400 });
  }
  const input = body as Record<string, unknown>;
  const topic = typeof input.topic === "string" ? input.topic.trim() : "";
  const category = typeof input.category === "string" ? input.category : "open_topic";
  if (topic.length < 8 || topic.length > 250) {
    return NextResponse.json({ error: "Topic must contain 8–250 characters." }, { status: 400 });
  }
  const languages: Array<"id" | "en"> = INDONESIAN_CATEGORIES.has(category) ? ["id", "en"] : ["en", "id"];
  try {
    const results = await Promise.all(languages.map((language) => searchWikipedia(language, topic)));
    const seen = new Set<string>();
    const sources = results.flat().filter((source) => {
      if (seen.has(source.url)) return false;
      seen.add(source.url);
      return true;
    }).slice(0, 8);
    return NextResponse.json({
      status: "LEAD_ONLY",
      topic,
      sources,
      warning: "Ini hanya penemuan sumber awal dari Wikipedia, bukan verifikasi fakta. Untuk sejarah, tragedi, arkeologi, dan klaim kontroversial, cocokkan dengan arsip, jurnal, museum, lembaga resmi, atau sumber primer.",
    }, { headers: { "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ error: "Source discovery is temporarily unavailable. You can add source URLs manually." }, { status: 502 });
  }
}
