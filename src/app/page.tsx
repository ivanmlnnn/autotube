"use client";

import { useMemo, useState } from "react";

const tools = [
  { id: "claude", name: "Claude", role: "Writer & creative director", output: "Story, dialogue, storyboard, continuity notes" },
  { id: "kling", name: "Kling AI", role: "Image-to-video / text-to-video", output: "Per-scene motion prompts and camera directions" },
  { id: "runway", name: "Runway", role: "Video generation & editing", output: "Shot prompts, motion, transitions, visual consistency" },
  { id: "pika", name: "Pika", role: "Short visual shots", output: "Compact scene prompts and effects" },
  { id: "elevenlabs", name: "ElevenLabs", role: "Voice & sound", output: "Voice direction, pacing, pronunciation notes" },
  { id: "capcut", name: "CapCut", role: "Final edit", output: "Timeline, subtitles, SFX, export checklist" },
];

const stages = [
  ["01", "Discover", "Choose a topic with a clear audience question."],
  ["02", "Write", "Create the hook, story, dialogue, twist and comment prompt."],
  ["03", "Storyboard", "Break the story into numbered vertical shots."],
  ["04", "Generate scenes", "Use Kling, Runway or Pika manually with prepared prompts."],
  ["05", "Voice & sound", "Record or generate narration and licensed sound."],
  ["06", "Edit & render", "Assemble in CapCut or another editor; export 9:16."],
  ["07", "Quality gate", "Check hook, pacing, captions, audio, rights and continuity."],
  ["08", "Publish", "Upload manually until a secure official publishing connection exists."],
  ["09", "Learn", "Review YouTube Analytics and feed lessons into the next story."],
];

const pillars = ["The Hidden Truth", "Underdog Turnaround", "The Moral Twist", "The Strange Object", "The Social Experiment"];

function makePackage(topic: string, pillar: string, seconds: number) {
  const safeTopic = topic.trim() || "A mysterious event in an ordinary town";
  return `IVTECH AUTOTUBE — PRODUCTION BRIEF

TOPIC: ${safeTopic}
STORY PILLAR: ${pillar}
FORMAT: YouTube Shorts, 9:16, ${seconds} seconds, English, original stickman characters.

CREATIVE DIRECTOR / CLAUDE
Create one original, highly-retentive stickman short. Start with a visual consequence in the first 1–2 seconds, not an introduction. Establish one central question, clear stakes, two fair clues, an escalating complication, a reversal and an earned reveal. Keep sentences short and visual actions easy to animate. Return:
1. 3 title options (curiosity, never deceptive)
2. 3 opening-hook options (first 2 seconds)
3. Full voiceover with timestamps
4. Shot-by-shot storyboard with character, action, background, camera, duration and on-screen text
5. Two planted clues and how the reveal pays them off
6. Sound design and music mood (original or licensed only)
7. Final story-specific question that invites genuine comments
8. Continuity sheet for character appearance, props and locations

VIDEO GENERATION — KLING / RUNWAY / PIKA
For every storyboard shot, create a separate prompt. Preserve the same stickman design, proportions, colors, clothing and props across all shots. Specify: subject, action, environment, camera movement, framing, lighting, mood, duration and transition. Vertical 9:16. Keep the main action centered with safe margins for captions. No logos, watermarks, text artifacts or unlicensed characters. Generate shots individually; do not assume the tool will preserve continuity unless the reference image is supplied.

VOICE — ELEVENLABS OR RECORDED
Return narration only, with pronunciation notes, emotional direction, pauses and emphasis. Natural conversational English; energetic but not shouting. Do not imitate a real person's voice without permission.

EDIT — CAPCUT
Provide a timestamped edit decision list: shot order, cuts, zooms, sound effects, subtitle text, subtitle timing, pauses and final export settings. Captions must be readable on a phone. Keep the first frame visually active.

QUALITY CONTROL
Reject if: hook takes too long; story is confusing without sound; twist has no planted clues; any shot changes character design; captions are unreadable; audio clips; assets lack rights; title/thumbnail misrepresent the story.
Target duration: ${seconds}s. Export: MP4, 1080x1920, 9:16, 30fps (or source-native frame rate), H.264, AAC.

ANALYTICS QUESTIONS AFTER PUBLISH
Record views, average view duration, average percentage viewed, likes, comments, shares, subscribers gained and retention drop-off points. Compare with the channel's own recent baseline; do not promise virality. Use the largest retention drop and strongest rewatch point to improve the next hook and pacing.`;
}

export default function Home() {
  const [topic, setTopic] = useState("");
  const [pillar, setPillar] = useState(pillars[0]);
  const [seconds, setSeconds] = useState(45);
  const [activeTool, setActiveTool] = useState("claude");
  const [copied, setCopied] = useState(false);
  const brief = useMemo(() => makePackage(topic, pillar, seconds), [topic, pillar, seconds]);
  const selectedTool = tools.find((tool) => tool.id === activeTool)!;
  const toolPrompt = `${selectedTool.name} — ${selectedTool.role}\n\nUse this IVTECH Shorts production brief:\n\n${brief}\n\nYOUR TASK: ${selectedTool.output}. Return a practical, production-ready result. Do not claim to render or upload anything unless the tool actually does so.`;

  async function copy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <div>
          <div className="pill">IVTECH / CREATOR OPERATIONS</div>
          <h1 className="hero-title">AUTOTUBE <span>MANAGER</span></h1>
          <p className="muted">One command center. Human-approved production. Measurable improvement.</p>
        </div>
        <div className="status-stack"><span className="status-dot" /> MANUAL CREATION MODE <small>Video generation APIs are not used</small></div>
      </header>

      <section className="stats-grid">
        <article className="panel"><small className="muted">FORMAT</small><h2>9:16</h2><p className="muted">Vertical Shorts</p></article>
        <article className="panel"><small className="muted">TARGET LENGTH</small><h2>35–55s</h2><p className="muted">Story-first pacing</p></article>
        <article className="panel"><small className="muted">DAILY GOAL</small><h2>2 Shorts</h2><p className="muted">Target, not a published count</p></article>
        <article className="panel"><small className="muted">YOUTUBE CONNECTION</small><h2>Not verified</h2><p className="muted">OAuth sync still needs validation</p></article>
      </section>

      <section className="manager-grid">
        <article className="panel brief-panel">
          <div className="section-head"><div><div className="eyebrow">01 / STORY COMMAND</div><h2>Build a production brief</h2></div><span className="pill">No generation API</span></div>
          <label htmlFor="topic">Story idea or topic seed</label>
          <textarea id="topic" value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Example: A poor stickman finds a wallet, but the owner is secretly testing everyone..." rows={3} />
          <div className="field-row">
            <div><label htmlFor="pillar">Story format</label><select id="pillar" value={pillar} onChange={(e) => setPillar(e.target.value)}>{pillars.map((item) => <option key={item}>{item}</option>)}</select></div>
            <div><label htmlFor="duration">Target duration</label><select id="duration" value={seconds} onChange={(e) => setSeconds(Number(e.target.value))}><option value={35}>35 seconds</option><option value={45}>45 seconds</option><option value={55}>55 seconds</option></select></div>
          </div>
          <button onClick={() => copy(brief)}> {copied ? "Copied production brief" : "Copy full production brief"} </button>
          <p className="muted helper">Paste this brief into Claude to create the script and storyboard. Then use the scene prompts in your chosen video tool.</p>
        </article>

        <article className="panel tool-panel">
          <div className="eyebrow">02 / TOOL ROUTER</div><h2>Choose a production tool</h2>
          <p className="muted">Manager prepares the right instructions for each tool. It does not pretend to control accounts or render videos.</p>
          <div className="tool-list">{tools.map((tool) => <button key={tool.id} className={activeTool === tool.id ? "tool active" : "tool"} onClick={() => setActiveTool(tool.id)}><strong>{tool.name}</strong><small>{tool.role}</small></button>)}</div>
          <div className="tool-output"><div><strong>{selectedTool.name} prompt</strong><span className="muted">{selectedTool.output}</span></div><button className="secondary" onClick={() => copy(toolPrompt)}>Copy prompt</button></div>
        </article>
      </section>

      <section className="panel pipeline">
        <div className="eyebrow">03 / PRODUCTION CONTROL</div><h2>End-to-end workflow</h2>
        <div className="stage-grid">{stages.map(([number, name, desc]) => <article className="stage" key={number}><span>{number}</span><div><h3>{name}</h3><p className="muted">{desc}</p></div></article>)}</div>
      </section>

      <section className="panel analytics">
        <div className="eyebrow">04 / PERFORMANCE INTELLIGENCE</div><h2>Analytics that improve the next story</h2>
        <p className="muted">No fake metrics are displayed. Once YouTube OAuth is connected and verified, this area can show real channel and video data.</p>
        <div className="metric-grid">{["Views","Average view duration","Average % viewed","Likes & comments","Shares","Subscribers gained"].map((metric) => <div className="metric-placeholder" key={metric}><span>{metric}</span><strong>Awaiting verified data</strong></div>)}</div>
        <p className="helper muted">Decision loop: identify the biggest retention drop → inspect that scene → test a stronger hook or faster setup → compare against the channel baseline.</p>
      </section>

      <footer className="footer muted">AUTOTUBE MANAGER · Human approval before publishing · Original or licensed assets only · Never promise virality.</footer>
    </main>
  );
}
