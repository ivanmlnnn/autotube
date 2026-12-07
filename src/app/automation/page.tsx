"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type NodeState = "idle" | "running" | "done" | "warning" | "failed";
type Log = { time: string; text: string };
type SourceLead = { title?: string; excerpt?: string; url?: string };
type StoryScene = { caption?: string; action?: string; narration?: string; visualPrompt?: string; sound?: string; start?: number; duration?: number };
type StoryPlan = { title: string; logline?: string; duration: number; scenes: StoryScene[] };
const initialNodes = [
  ["trigger", "01", "Topic trigger", "Input topic + format", "zap"],
  ["research", "02", "Research leads", "Collect source candidates", "search"],
  ["script", "03", "Story & script", "Hook, narration, story beats", "file-text"],
  ["storyboard", "04", "Storyboard", "Timed scenes + visual direction", "panels-top-left"],
  ["voice", "05", "Indonesian voice", "Local TTS fallback in render engine", "audio-lines"],
  ["render", "06", "Blender 3D render", "Portrait MP4 · 9:16", "clapperboard"],
  ["qc", "07", "Quality gate", "Preview + human approval", "shield-check"],
  ["publish", "08", "YouTube publish", "OAuth upload / schedule (not connected)", "youtube"],
] as const;

export default function AutomationPage() {
  const [topic, setTopic] = useState("");
  const [category, setCategory] = useState("indonesia_legend");
  const [mode, setMode] = useState("legend");
  const [duration, setDuration] = useState(45);
  const [states, setStates] = useState<Record<string, NodeState>>({});
  const [logs, setLogs] = useState<Log[]>([]);
  const [running, setRunning] = useState(false);
  const [videoUrl, setVideoUrl] = useState("");
  const [story, setStory] = useState<StoryPlan | null>(null);
  const [notice, setNotice] = useState("Workflow siap dijalankan. Node yang belum terhubung ditandai jelas.");
  const [approved, setApproved] = useState(false);

  const addLog = (text: string) => setLogs((old) => [{ time: new Date().toLocaleTimeString("id-ID"), text }, ...old].slice(0, 80));
  const setNode = (id: string, state: NodeState) => setStates((old) => ({ ...old, [id]: state }));
  const completed = useMemo(() => Object.values(states).filter((s) => s === "done").length, [states]);

  async function runWorkflow() {
    if (topic.trim().length < 8) { setNotice("Isi topik minimal 8 karakter."); return; }
    setRunning(true); setApproved(false); setVideoUrl(""); setStory(null); setStates({}); setLogs([]);
    const run = async (id: string, label: string, fn: () => Promise<void>) => {
      setNode(id, "running"); addLog(label + " — mulai");
      try { await fn(); setNode(id, "done"); addLog(label + " — selesai"); }
      catch (e) { setNode(id, "failed"); addLog(label + " — gagal: " + (e instanceof Error ? e.message : "unknown")); throw e; }
    };
    try {
      await run("trigger", "Topic trigger", async () => { await Promise.resolve(); });
      let sourceNotes = "";
      await run("research", "Research leads", async () => {
        const res = await fetch("/api/studio/research", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic: topic.trim(), category }) });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Research API gagal");
        const sources = Array.isArray(data.sources) ? data.sources : [];
        sourceNotes = sources.map((s: SourceLead, i: number) => "[LEAD ONLY " + (i + 1) + "] " + s.title + "\n" + s.excerpt + "\n" + s.url).join("\n\n");
        addLog("Research menemukan " + sources.length + " lead; belum dianggap fakta terverifikasi.");
      });
      const planResult: { value: StoryPlan | null } = { value: null };
      await run("script", "Story & script", async () => {
        const res = await fetch("/api/studio/plan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic: topic.trim(), pillar: "hidden_truth", category, mode, sourceNotes, sourceUrls: "", duration, language: "id" }) });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Story engine gagal");
        planResult.value = data.story; setStory(data.story);
      });
      await run("storyboard", "Storyboard", async () => {
        if (!planResult.value?.scenes?.length) throw new Error("Scene tidak dihasilkan");
        addLog(planResult.value.scenes.length + " scene storyboard tersusun.");
      });
      await run("voice", "Indonesian voice", async () => {
        addLog("Render memakai eSpeak NG lokal saat ini; suara masih robotik, bukan neural TTS natural.");
      });
      const renderPlan = planResult.value;
      if (!renderPlan) throw new Error("Story plan tidak tersedia untuk dirender.");
      let jobId = "";
      await run("render", "Blender 3D render", async () => {
        const res = await fetch("/api/studio/render", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title: renderPlan.title, duration_seconds: renderPlan.duration, voice: "id", scenes: renderPlan.scenes.map((s: StoryScene) => ({ caption: s.caption || s.action, narration: s.narration, action: s.action, visualPrompt: s.visualPrompt, sound: s.sound, start: s.start, duration: s.duration })) }) });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Render request gagal");
        jobId = data.jobId;
        addLog("Job " + jobId + " masuk antrean render. Halaman akan memeriksa status hingga MP4 siap.");
        let ready = false;
        for (let attempt = 0; attempt < 900; attempt++) {
          await new Promise((resolve) => window.setTimeout(resolve, 2000));
          const statusRes = await fetch("/api/studio/render/" + jobId + "/status", { cache: "no-store" });
          const status = await statusRes.json();
          if (!statusRes.ok) throw new Error(status.error || "Status render tidak tersedia");
          if (status.status === "completed") { ready = true; break; }
          if (status.status === "failed") throw new Error(typeof status.error === "string" ? status.error : "Render gagal. Periksa log engine.");
        }
        if (!ready) throw new Error("Render masih berjalan; batas tunggu habis.");
        setVideoUrl("/api/studio/render/" + jobId + "?inline=1");
      });
      setNode("qc", "warning");
      addLog("Quality gate menunggu pemeriksaan manusia. Preview MP4 tersedia.");
      setNode("publish", "warning");
      setNotice("Render selesai. Periksa preview dan setujui QC secara manual. YouTube belum terhubung.");
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "Workflow gagal.");
      addLog("Workflow berhenti fail-safe; node berikutnya tidak dijalankan.");
    } finally { setRunning(false); }
  }

  function approveQc() {
    if (!videoUrl) return;
    setApproved(true); setNode("qc", "done"); setNode("publish", "warning");
    addLog("QC disetujui secara manual. Upload YouTube tetap menunggu OAuth dan izin akun.");
    setNotice("QC disetujui. Publikasi YouTube belum diaktifkan agar tidak ada upload tanpa otorisasi.");
  }

  return <main className="automation-shell">
    <header className="automation-header">
      <div><div className="auto-kicker">IVTECH / AUTOTUBE AUTOMATION</div><h1>Workflow <span>Studio</span></h1><p>Visual orchestration inspired by node-based automation tools. Existing Native Studio tetap tersedia.</p></div>
      <div className="auto-actions"><Link href="/">← Native Studio</Link><span className="auto-live">● ENGINE CONTROL</span></div>
    </header>
    <section className="auto-config">
      <div><label htmlFor="auto-topic">Topic / story seed</label><textarea id="auto-topic" value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Contoh: Misteri candi tertua di Bekasi..." rows={2} /></div>
      <div><label htmlFor="auto-category">Topic universe</label><select id="auto-category" value={category} onChange={(e) => setCategory(e.target.value)}><option value="indonesia_legend">Legenda Nusantara</option><option value="indonesia_history">Sejarah Indonesia</option><option value="world_mythology">Mitologi dunia</option><option value="world_history">Sejarah dunia</option><option value="ancient_facts">Arkeologi & fakta kuno</option><option value="nature_disaster">Alam & bencana</option><option value="science_facts">Sains & fun fact</option><option value="open_topic">Topik bebas</option></select></div>
      <div><label htmlFor="auto-mode">Editorial mode</label><select id="auto-mode" value={mode} onChange={(e) => setMode(e.target.value)}><option value="legend">Legenda / folklor</option><option value="fact">Fakta / dokumenter</option><option value="myth">Mitologi</option><option value="inspired">Fiksi sejarah</option><option value="tragedy">Tragedi / bencana</option></select></div>
      <div><label htmlFor="auto-duration">Duration</label><select id="auto-duration" value={duration} onChange={(e) => setDuration(Number(e.target.value))}><option value={35}>35 sec</option><option value={45}>45 sec</option><option value={55}>55 sec</option></select></div>
      <button onClick={runWorkflow} disabled={running}>{running ? "Workflow running…" : "▶ Run workflow"}</button>
    </section>
    <section className="auto-board-wrap">
      <div className="auto-board-head"><div><small>CANVAS / MAIN WORKFLOW</small><h2>Shorts production pipeline</h2></div><span>{completed}/8 nodes complete</span></div>
      <div className="auto-canvas">
        <div className="auto-grid-bg" />
        <svg className="auto-connectors" viewBox="0 0 1000 440" preserveAspectRatio="none" aria-hidden="true"><defs><marker id="auto-arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#55c99a"/></marker></defs><path d="M150 100 C195 100 195 100 240 100" /><path d="M390 100 C435 100 435 100 480 100"/><path d="M630 100 C675 100 675 100 720 100"/><path d="M870 100 C910 100 910 100 935 100"/><path d="M935 100 C970 100 970 230 870 310"/><path d="M720 310 C675 310 675 310 630 310"/><path d="M480 310 C435 310 435 310 390 310"/></svg>
        <div className="auto-node-grid">
          {initialNodes.map(([id, number, name, detail]) => <article key={id} className={"auto-node " + (states[id] || "idle") + " node-" + id}>
            <div className="auto-node-top"><span>{number} / NODE</span><b>{states[id] === "done" ? "✓" : states[id] === "running" ? "◌" : states[id] === "failed" ? "!" : states[id] === "warning" ? "Ⅱ" : "○"}</b></div>
            <h3>{name}</h3><p>{detail}</p><small>{states[id] === "done" ? "COMPLETED" : states[id] === "running" ? "EXECUTING" : states[id] === "failed" ? "FAILED" : states[id] === "warning" ? "WAITING / MANUAL" : "IDLE"}</small>
          </article>)}
        </div>
      </div>
      <div className="auto-legend"><span>● Completed</span><span>◌ Running</span><span>Ⅱ Manual / pending integration</span><span>○ Idle</span></div>
    </section>
    <section className="auto-bottom-grid">
      <article className="auto-panel"><div className="auto-panel-head"><div><small>EXECUTION / LIVE LOG</small><h2>Run history</h2></div><span>{logs.length} events</span></div><div className="auto-log">{logs.length ? logs.map((l,i)=><div key={i}><time>{l.time}</time><span>{l.text}</span></div>) : <p>Belum ada eksekusi. Isi topik lalu tekan Run workflow.</p>}</div></article>
      <article className="auto-panel"><div className="auto-panel-head"><div><small>OUTPUT / QUALITY CONTROL</small><h2>Preview & approval</h2></div></div>
        {story && <div className="auto-story"><b>{story.title}</b><p>{story.logline}</p><small>{story.scenes?.length || 0} scenes · {story.duration}s · Bahasa Indonesia</small></div>}
        {videoUrl ? <><video className="auto-video" controls playsInline src={videoUrl} /><a className="auto-download" href={videoUrl} download>↓ Download MP4</a><button className="auto-approve" onClick={approveQc} disabled={approved}>{approved ? "✓ QC approved" : "Approve QC manually"}</button></> : <div className="auto-empty">Video preview akan muncul di sini setelah render Blender selesai.</div>}
        <p className="auto-disclaimer">YouTube node sengaja belum menjalankan upload. Perlu OAuth YouTube dengan izin eksplisit; tidak ada publikasi otomatis tanpa persetujuan.</p>
      </article>
    </section>
    <p className="auto-footer">AUTOTUBE · Node execution calls the existing API routes. Research output is source leads, not verified evidence. Natural neural TTS, full cinematic asset generation, persistent server-side workflow history and YouTube OAuth remain future integrations.</p>
    {notice && <div className="auto-notice" role="status">{notice}</div>}
  </main>;
}
