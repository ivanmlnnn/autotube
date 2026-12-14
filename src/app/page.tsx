"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";

type Scene = {
  number: number;
  beat: string;
  start: number;
  duration: number;
  narration: string;
  action: string;
  visualPrompt: string;
  visualMode: string;
  actionSequence: string[];
  environmentPrompt: string;
  caption: string;
  sound: string;
};
type Cerita = {
  id: string;
  engine: string;
  engineMode: string;
  title: string;
  topic: string;
  category: string;
  mode: string;
  visualMode: string;
  region: string;
  era: string;
  sourceNotes: string;
  sourceUrls: string[];
  verificationStatus: string;
  editorialWarnings: string[];
  pillar: string;
  duration: number;
  logline: string;
  hook: string;
  narration: string;
  scenes: Scene[];
  plantedClues: string[];
  reveal: string;
  endingQuestion: string;
  editorialScore: number;
  qc: string[];
  createdAt: string;
};

const pillars = [
  ["hidden_truth", "The Hidden Truth"],
  ["underdog", "Underdog Turnaround"],
  ["moral_twist", "The Moral Twist"],
  ["mystery_object", "The Strange Object"],
  ["social_experiment", "The Social Experiment"],
] as const;
const categories = [
  ["indonesia_history", "Sejarah & pahlawan Indonesia"],
  ["indonesia_legend", "Legenda & cerita rakyat Nusantara"],
  ["world_mythology", "Mitologi dunia: Yunani, Nordik, Loki, Odin"],
  ["world_history", "Sejarah dunia & peradaban kuno"],
  ["ancient_facts", "Arkeologi & fakta dunia kuno"],
  ["nature_disaster", "Alam, bencana & kisah penyintas"],
  ["science_facts", "Sains & fun fact"],
  ["open_topic", "Topik bebas / pilihan editor"],
] as const;
const modes = [
  ["fact", "Fakta / dokumenter"],
  ["myth", "Mitologi"],
  ["legend", "Legenda / folklor"],
  ["inspired", "Fiksi terinspirasi sejarah"],
  ["tragedy", "Tragedi / bencana (sensitif)"],
] as const;
const STORE_KEY = "ivtech-autotube-native-drafts-v1";

export default function Home() {
  const [topic, setTopic] = useState("");
  const [pillar, setPillar] = useState("hidden_truth");
  const [category, setCategory] = useState("open_topic");
  const [mode, setMode] = useState("fact");
  const [region, setRegion] = useState("");
  const [era, setEra] = useState("");
  const [sourceNotes, setSourceNotes] = useState("");
  const [sourceUrls, setSourceUrls] = useState("");
  const [duration, setDuration] = useState(45);
  const [voice, setVoice] = useState("id");
  const [story, setCerita] = useState<Cerita | null>(null);
  const [drafts, setDrafts] = useState<Cerita[]>([]);
  const [loading, setLoading] = useState(false);
  const [rendering, setRendering] = useState(false);
  const [researching, setResearching] = useState(false);
  const [renderedVideoUrl, setRenderedVideoUrl] = useState<string | null>(null);
  const [renderDownloadUrl, setRenderDownloadUrl] = useState<string | null>(null);
  const [renderJobId, setRenderJobId] = useState<string | null>(null);
  const [renderStatus, setRenderStatus] = useState("Belum ada proses render.");
  const [renderProgress, setRenderProgress] = useState(0);
  const [notice, setNotice] = useState("");
  const [tab, setTab] = useState<"story" | "storyboard" | "qc">("story");

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORE_KEY);
      if (saved) setDrafts(JSON.parse(saved) as Cerita[]);
    } catch {
      setDrafts([]);
    }
  }, []);

  const selectedPillar = useMemo(
    () => pillars.find(([id]) => id === pillar)?.[1] ?? "The Hidden Truth",
    [pillar],
  );

  async function generate() {
    if (topic.trim().length < 8) {
      setNotice("Masukkan ide minimal 8 karakter.");
      return;
    }
    setLoading(true);
    setNotice("");
    try {
      const response = await fetch("/api/studio/plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: topic.trim(), pillar, category, mode, region, era, sourceNotes, sourceUrls, duration, language: voice === "id" ? "id" : "en" }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Cerita engine gagal.");
      setCerita(data.story as Cerita);
      setTab("story");
      setNotice("Cerita plan berhasil dibuat oleh IVTECH Native Cerita Engine.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Gagal membuat story plan.");
    } finally {
      setLoading(false);
    }
  }

  function persist(next: Cerita[]) {
    setDrafts(next);
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(next.slice(0, 30)));
    } catch {
      setNotice("Penyimpanan browser penuh. Export draft agar tidak hilang.");
    }
  }

  function saveDraft() {
    if (!story) return;
    const next = [story, ...drafts.filter((item) => item.id !== story.id)].slice(0, 30);
    persist(next);
    setNotice("Draft disimpan di perangkat ini.");
  }

  async function findSources() {
    if (topic.trim().length < 8) {
      setNotice("Masukkan topik minimal 8 karakter sebelum mencari sumber.");
      return;
    }
    setResearching(true);
    setNotice("Mencari referensi awal dari Wikipedia...");
    try {
      const response = await fetch("/api/studio/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: topic.trim(), category }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Pencarian sumber gagal.");
      const sources = Array.isArray(data.sources) ? data.sources as Array<{ title: string; excerpt: string; url: string; language: string }> : [];
      if (sources.length === 0) throw new Error("Belum ditemukan sumber awal. Coba istilah yang lebih spesifik.");
      const notes = sources.map((source, index) =>
        `[LEAD ONLY ${index + 1}] ${source.title} (${source.language})\n${source.excerpt}\n${source.url}`
      ).join("\n\n");
      setSourceNotes((current) => [current.trim(), notes].filter(Boolean).join("\n\n"));
      setSourceUrls((current) => Array.from(new Set([...current.split(/\r?\n/).map((url) => url.trim()).filter(Boolean), ...sources.map((source) => source.url)])).slice(0, 5).join("\n"));
      setNotice(`Ditemukan ${sources.length} referensi awal. Belum terverifikasi—cocokkan dengan sumber primer sebelum membuat video fakta.`);
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Pencarian sumber gagal.");
    } finally {
      setResearching(false);
    }
  }

  async function renderVideo() {
    if (!story) return;
    setRendering(true);
    setRenderedVideoUrl(null);
    setRenderDownloadUrl(null);
    setRenderJobId(null);
    setRenderProgress(0);
    setRenderStatus("Mengirim storyboard ke server render...");
    setNotice("Langkah 1/3 — mengirim storyboard ke server render. Halaman ini akan menunggu status job.");
    try {
      const response = await fetch("/api/studio/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: story.title,
          duration_seconds: story.duration,
          visualMode: story.visualMode || "auto",
          category: story.category,
          storyMode: story.mode,
          region: story.region || region,
          era: story.era || era,
          voice,
          scenes: story.scenes.map((scene) => ({
            caption: scene.caption || scene.action,
            narration: scene.narration,
            action: scene.action,
            visualPrompt: scene.visualPrompt,
            actionSequence: scene.actionSequence,
            sound: scene.sound,
            start: scene.start,
            duration: scene.duration,
          })),
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Render worker gagal.");
      if (!data.jobId || typeof data.jobId !== "string") throw new Error("Server tidak mengembalikan Job ID. Video belum bisa dipantau.");
      setRenderJobId(data.jobId);
      setRenderStatus("Antrean diterima — Blender sedang menyiapkan scene.");
      setNotice("Langkah 2/3 — job diterima. Proses Blender dan FFmpeg sedang berjalan di server; jangan tutup halaman sampai selesai.");
      let completed = false;
      for (let attempt = 0; attempt < 900; attempt += 1) {
        await new Promise((resolve) => window.setTimeout(resolve, 2000));
        const statusResponse = await fetch(`/api/studio/render/${data.jobId}/status`, { cache: "no-store" });
        const statusData = await statusResponse.json();
        if (!statusResponse.ok) throw new Error(statusData.error || "Tidak bisa memeriksa status render.");
        const current = String(statusData.status || "processing").toLowerCase();
        const progress = Number(statusData.progress);
        if (Number.isFinite(progress)) setRenderProgress(Math.max(0, Math.min(100, progress)));
        setRenderStatus(current === "queued" ? "Menunggu giliran render..." : current === "processing" || current === "running" ? "Blender sedang membuat animasi dan FFmpeg menyusun MP4..." : "Status server: " + current);
        if (current === "completed") {
          completed = true;
          setRenderProgress(100);
          break;
        }
        if (statusData.status === "failed") {
          throw new Error(statusData.error || "Render gagal di worker.");
        }
      }
      if (!completed) throw new Error("Render masih berjalan. Coba periksa kembali beberapa saat lagi.");
      const downloadUrl = typeof data.downloadUrl === "string" ? data.downloadUrl : `/api/studio/render/${data.jobId}`;
      setRenderDownloadUrl(downloadUrl);
      setRenderedVideoUrl(downloadUrl + "?inline=1");
      setRenderStatus("Selesai — MP4 siap dipreview dan diunduh.");
      setNotice("Langkah 3/3 — MP4 berhasil dibuat. Tonton preview, cek suara dan visual, lalu unduh. Video belum diunggah ke YouTube.");
    } catch (error) {
      const message = error instanceof Error ? error.message : "Gagal merender MP4.";
      setRenderStatus("Render gagal / belum terhubung.");
      setNotice("Render belum selesai: " + message + " Periksa konfigurasi worker dan coba lagi setelah koneksi diperbaiki.");
    } finally {
      setRendering(false);
    }
  }

  async function copyText(value: string, label: string) {
    try {
      await navigator.clipboard.writeText(value);
      setNotice(label + " berhasil disalin.");
    } catch {
      setNotice("Clipboard tidak tersedia di browser ini.");
    }
  }

  function exportCerita() {
    if (!story) return;
    const blob = new Blob([JSON.stringify(story, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `ivtech-story-${story.id}.json`;
    anchor.click();
    URL.revokeObjectURL(url);
    setNotice("Cerita JSON diekspor.");
  }

  const fullCeritaboard = story?.scenes.map((scene) =>
    `SCENE ${scene.number} — ${scene.beat} (${scene.start}s–${scene.start + scene.duration}s)\nNARRATION: ${scene.narration}\nACTION: ${scene.action}\nVISUAL: ${scene.visualPrompt}\nCAPTION: ${scene.caption}\nSOUND: ${scene.sound}`
  ).join("\n\n");

  return (
    <main className="shell">
      <header className="topbar">
        <div>
          <div className="pill">IVTECH · RUANG KREATOR</div>
          <h1 className="hero-title">AUTOTUBE <span>Studio Produksi</span></h1>
          <p className="muted">Tempat menyusun cerita, membuat animasi, dan meninjau video Shorts.</p>
        </div>
        <div className="status-stack"><span className="status-dot" /> STUDIO AKTIF <small>Perencanaan cerita · Render 3D melalui server</small><Link href="/automation" style={{display:"inline-block",marginTop:10,color:"#9bb7dc",textDecoration:"underline"}}>Buka alur produksi →</Link></div>
      </header>

      <section className="stats-grid">
        <article className="panel"><small className="muted">FORMAT VIDEO</small><h2>9:16</h2><p className="muted">Video vertikal</p></article>
        <article className="panel"><small className="muted">DURASI VIDEO</small><h2>35–55s</h2><p className="muted">Alur cerita singkat</p></article>
        <article className="panel"><small className="muted">MESIN CERITA</small><h2>v0.2</h2><p className="muted">Mesin cerita internal</p></article>
        <article className="panel"><small className="muted">DRAF TERSIMPAN</small><h2>{drafts.length}</h2><p className="muted">Tersimpan di perangkat ini</p></article>
      </section>

      <section className="manager-grid">
        <article className="panel brief-panel">
          <div className="section-head"><div><div className="eyebrow">01 / RUANG KREATIF</div><h2>Buat cerita baru</h2></div><span className="pill">Mesin internal</span></div>
          <label htmlFor="topic">Ide atau topik cerita</label>
          <textarea id="topic" value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="Contoh: A stickman finds a wallet, but the owner is secretly testing the town..." rows={4} maxLength={400} />
          <div className="field-row">
            <div><label htmlFor="category">Kategori cerita</label><select id="category" value={category} onChange={(event) => setCategory(event.target.value)}>{categories.map(([id, label]) => <option value={id} key={id}>{label}</option>)}</select></div>
            <div><label htmlFor="mode">Jenis konten</label><select id="mode" value={mode} onChange={(event) => setMode(event.target.value)}>{modes.map(([id, label]) => <option value={id} key={id}>{label}</option>)}</select></div>
          </div>
          <div className="field-row">
            <div><label htmlFor="region">Daerah / lokasi cerita</label><input id="region" value={region} onChange={(event) => setRegion(event.target.value)} placeholder="Contoh: Mont Saint-Michel, Papua, Bekasi" maxLength={160} /></div>
            <div><label htmlFor="era">Zaman / periode</label><input id="era" value={era} onChange={(event) => setEra(event.target.value)} placeholder="Contoh: abad ke-11, 1940-an, modern" maxLength={120} /></div>
          </div>
          <div className="field-row">
            <div><label htmlFor="pillar">Pola cerita</label><select id="pillar" value={pillar} onChange={(event) => setPillar(event.target.value)}>{pillars.map(([id, label]) => <option value={id} key={id}>{label}</option>)}</select></div>
            <div><label htmlFor="duration">Durasi video</label><select id="duration" value={duration} onChange={(event) => setDuration(Number(event.target.value))}><option value={35}>35 seconds</option><option value={45}>45 seconds</option><option value={55}>55 seconds</option></select></div>
          </div>
          <div className="field-row"><div><label htmlFor="voice">Bahasa narasi</label><select id="voice" value={voice} onChange={(event) => setVoice(event.target.value)}><option value="id">Bahasa Indonesia</option><option value="en-us">Bahasa Inggris (AS)</option><option value="en-gb">Bahasa Inggris (UK)</option><option value="en-au">Bahasa Inggris (Australia)</option></select></div><div className="muted helper">Naskah dan narasi mengikuti bahasa yang dipilih.</div></div>
          <div className="section-head"><label htmlFor="sourceNotes">Catatan riset (disarankan untuk konten fakta)</label><button className="secondary" onClick={findSources} disabled={researching}>{researching ? "Mencari referensi..." : "Cari referensi"}</button></div>
          <textarea id="sourceNotes" value={sourceNotes} onChange={(event) => setSourceNotes(event.target.value)} placeholder="Tambahkan tanggal, nama, bukti, klaim yang masih diperdebatkan, dan konteks..." rows={3} maxLength={5000} />
          <label htmlFor="sourceUrls">Tautan sumber (satu tautan per baris, maksimal 5)</label>
          <textarea id="sourceUrls" value={sourceUrls} onChange={(event) => setSourceUrls(event.target.value)} placeholder="https://museum-or-university.example/source" rows={2} />
          <button onClick={generate} disabled={loading}>{loading ? "Building story..." : "Buat cerita dan storyboard"}</button>
          <p className="muted helper">Mesin cerita dan render Blender berjalan di server sendiri. Informasi sejarah atau fakta tetap perlu diperiksa sebelum dipublikasikan.</p>
          {notice && <p className="notice" role="status">{notice}</p>}
        </article>

        <article className="panel tool-panel">
          <div className="eyebrow">02 / TAHAP PRODUKSI</div><h2>Dari ide menjadi video</h2>
          <div className="pipeline-list">
            {[
              ["01", "Cerita engine", "Generate hook, narration and story beats."],
              ["02", "Ceritaboard", "Build six timed scenes with visual direction."],
              ["03", "3D scene assembly", "Procedural 3D characters and props; rich story-specific environments and open-weight motion models remain next milestones."],
              ["04", "Voice & sound", "Local eSpeak NG narration is muxed into 3D renders; this is a robotic fallback, not natural neural Indonesian speech. Licensed music and designed SFX remain pending."],
              ["05", "3D render worker", "Blender 3D scene, timed character acting, camera reframing, scene captions and MP4 export."],
              ["06", "Quality gate", "Human review before any publishing action."],
            ].map(([n, name, detail]) => <div className="pipeline-row" key={n}><span>{n}</span><div><strong>{name}</strong><small>{detail}</small></div></div>)}
          </div>
          <div className="engine-note"><strong>Status fitur saat ini</strong><p>Cerita planning and the render integration are implemented. The self-hosted Blender worker and private API connection are deployed. The visual director now selects cinematic 3D, stickman 3D or hybrid treatment from story context. Blender builds procedural location-specific environments and animates character actions. This is not a neural video model; detailed custom assets, natural neural TTS, advanced sound design and YouTube publishing remain unfinished.</p></div>
        </article>
      </section>

      {story && <section className="panel output-panel">
        <div className="section-head">
          <div><div className="eyebrow">03 / HASIL CERITA</div><h2>{story.title}</h2><p className="muted">{story.logline}</p></div>
          <div className="score"><strong>{story.editorialScore}/10</strong><small>Draft heuristic</small></div>
        </div>
        <div className="action-row">
          <button onClick={saveDraft}>Simpan draf</button>
          <button className="secondary" onClick={exportCerita}>Ekspor JSON</button>
          <button className="secondary" onClick={() => copyText(story.narration, "Narration")}>Salin narasi</button>
          <button className="secondary" onClick={() => copyText(fullCeritaboard ?? "", "Ceritaboard")}>Salin storyboard</button>
          <button onClick={renderVideo} disabled={rendering}>{rendering ? "Render sedang berjalan..." : "Render video MP4"}</button>
        </div>
        <div className="render-console" aria-live="polite">
          <div className="render-console-head"><div><small>STATUS RENDER</small><strong>{renderStatus}</strong></div><span>{rendering ? `${renderProgress}%` : renderedVideoUrl ? "100%" : "—"}</span></div>
          <div className="render-progress"><span style={{ width: `${renderProgress}%` }} /></div>
          <p>{renderJobId ? `Job ID: ${renderJobId}` : "Belum ada proses render. Tekan “Render video MP4” untuk memulai."}</p>
          <p className="render-help">Proses: storyboard dikirim ke server, Blender membuat animasi, lalu MP4 disusun. Video tidak otomatis diunggah ke YouTube.</p>
          {renderedVideoUrl && <><video className="render-preview" src={renderedVideoUrl} controls playsInline preload="metadata" /><a className="render-download" href={renderDownloadUrl ?? undefined} download>Unduh video</a></>}
        </div>
        <div className="tabs">
          <button className={tab === "story" ? "tab active" : "tab"} onClick={() => setTab("story")}>Cerita</button>
          <button className={tab === "storyboard" ? "tab active" : "tab"} onClick={() => setTab("storyboard")}>Ceritaboard</button>
          <button className={tab === "qc" ? "tab active" : "tab"} onClick={() => setTab("qc")}>Pemeriksaan</button>
        </div>
        {tab === "story" && <div className="story-content">
          <div className="story-highlight"><small>KATEGORI & VISUAL DIRECTOR</small><p>{(story.category || "open_topic").replaceAll("_", " ")} · {story.mode || "inspired"} · {(story.visualMode || "auto").replaceAll("_", " ")} · {(story.verificationStatus || "NEEDS_RESEARCH").replaceAll("_", " ")}</p><p className="muted">Lokasi: {story.region || "ditentukan dari konteks"} · Zaman: {story.era || "tidak dispesifikkan"}</p></div>
          {(story.editorialWarnings || []).map((warning, index) => <div className="engine-note" key={index}><strong>Editorial warning</strong><p>{warning}</p></div>)}
          <div className="story-highlight"><small>HOOK</small><p>{story.hook}</p></div>
          <h3>Naskah narasi</h3><p className="narration">{story.narration}</p>
          <div className="field-row">
            <div className="story-highlight"><small>PLANTED CLUE 1</small><p>{story.plantedClues[0]}</p></div>
            <div className="story-highlight"><small>PLANTED CLUE 2</small><p>{story.plantedClues[1]}</p></div>
          </div>
          <div className="story-highlight"><small>PENGUNGKAPAN</small><p>{story.reveal}</p></div>
          <p className="muted helper">Pola cerita: {selectedPillar} · Duration target: {story.duration}s · {story.engineMode} engine</p>
        </div>}
        {tab === "storyboard" && <div className="scene-grid">
          {story.scenes.map((scene) => <article className="scene-card" key={scene.number}>
            <div className="scene-top"><span>SCENE {String(scene.number).padStart(2, "0")}</span><strong>{scene.beat}</strong><small>{scene.start}s–{scene.start + scene.duration}s</small></div>
            <p>{scene.narration}</p><div className="scene-detail"><small>ACTION</small><p>{scene.action}</p></div>
            <div className="scene-detail"><small>VISUAL PROMPT</small><p>{scene.visualPrompt}</p></div>
            <div className="scene-bottom"><span>CAPTION: {scene.caption}</span><span>SOUND: {scene.sound}</span></div>
          </article>)}
        </div>}
        {tab === "qc" && <div className="qc-list">{story.qc.map((item, index) => <div key={index}><span>{String(index + 1).padStart(2, "0")}</span>{item}</div>)}</div>}
      </section>}

      <section className="panel pipeline">
        <div className="section-head"><div><div className="eyebrow">04 / KOLEKSI DRAF</div><h2>Cerita tersimpan</h2></div><span className="pill">Hanya perangkat ini</span></div>
        {drafts.length === 0 ? <p className="muted">Belum ada draft tersimpan. Generate story lalu pilih Simpan draf.</p> :
          <div className="draft-list">{drafts.map((draft) => <div className="draft-row" key={draft.id}>
            <button className="draft-open" onClick={() => { setCerita(draft); setTopic(draft.topic); setPillar(draft.pillar); setCategory(draft.category || "open_topic"); setMode(draft.mode || "fact"); setSourceNotes(draft.sourceNotes || ""); setSourceUrls((draft.sourceUrls || []).join("\n")); setDuration(draft.duration); setTab("story"); }}>{draft.title}<small>{draft.pillar.replaceAll("_", " ")} · {draft.duration}s · {new Date(draft.createdAt).toLocaleString()}</small></button>
            <button className="danger-button" onClick={() => persist(drafts.filter((item) => item.id !== draft.id))}>Hapus</button>
          </div>)}</div>}
      </section>

      <footer className="footer muted">IVTECH AUTOTUBE · Original stories · Rights-aware assets · Human approval before publishing · No promise of virality.</footer>
    </main>
  );
}
