"use client";

import Link from "next/link";
import { useState } from "react";
import { ArrowLeft, ArrowRight, BookOpen, Check, ChevronDown, Clapperboard, Code2, Download, Film, Globe2, LoaderCircle, Play, Timer, TriangleAlert } from "lucide-react";
import { Brand, lessons } from "../brand";

type Lesson = typeof lessons[number];
type Result = {
  title: string; description: string; duration: number; video: string; 
  seconds?: number; example: boolean; prerecorded?: boolean; templateOnly?: boolean; hasAudio?: boolean; template: Lesson["id"]; code: string;
  scenes: { title: string; narration: string }[];
};

export function Studio({ initial, demoOnly }: { initial: Lesson; demoOnly: boolean }) {
  const [topic, setTopic] = useState<string>(initial.prompt);
  const [selected, setSelected] = useState<Lesson>(initial);
  const [level, setLevel] = useState("High school");
  const [language, setLanguage] = useState("id");
  const [duration, setDuration] = useState(15);
  const [pending, setPending] = useState<"live" | "example" | null>(null);
  const [error, setError] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [copied, setCopied] = useState(false);
  const step = result ? 2 : pending ? 1 : 0;

  async function generate(example: boolean) {
    setError("");
    setPending(example ? "example" : "live");
    try {
      const response = await fetch(demoOnly && !example ? "/api/render" : "/api/teachmi/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: example ? selected.prompt : topic.trim(), level, language, duration, example: example ? selected.id : null }),
      });
      const data = await response.json().catch(() => null);
      if (!response.ok || !data) throw new Error(typeof data?.detail === "string" ? data.detail : "The renderer could not complete the lesson. Try again.");
      if (data.videoBase64) {
        const bytes = Uint8Array.from(atob(data.videoBase64), character => character.charCodeAt(0));
        data.video = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
      }
      setResult(data);
      setCopied(false);
      window.scrollTo(0, 0);
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Generation failed. Please try again.");
    } finally {
      setPending(null);
    }
  }

  return <div className="studio">
    <header className="topbar"><div className="wrap nav"><Brand/>
      <span className="studio-label">Creation Studio</span>
      <Link href="/" className="text-link home-link"><ArrowLeft size={16}/> Back to home</Link>
    </div></header>
    <main className="wrap studio-main">
      <ol className="progress" aria-label="Lesson progress">
        {["Describe", "Generate", "Visualize"].map((name, index) => <li key={name} aria-current={step === index ? "step" : undefined} className={step === index ? "active" : ""}>
          <span>{index < step ? <Check size={13}/> : index + 1}</span>{name}
        </li>)}
      </ol>
      {result ? <>
        <div className="studio-heading result-heading"><div>
          <span className="result-status"><Check size={15}/>{result.prerecorded ? "Prerecorded demo · ManimGX render" : result.templateOnly ? "Template lesson · ManimGX render" : result.example ? "Demo lesson · ManimGX render" : "Lesson rendered"}</span>
          <h1>{result.title}</h1><p>{result.description}</p>
        </div><button className="btn secondary" onClick={() => { if (result.video.startsWith("blob:")) URL.revokeObjectURL(result.video); setResult(null); }}>Create Another Lesson <ArrowRight size={16}/></button></div>
        <div className="result-grid">
          <div>
            <div className="result-film">
              <video controls playsInline preload="auto" src={result.video} poster={`/examples/${result.template}.jpg`} aria-label={result.title}/>
              <div className="film-meta"><span><Film size={16}/> {result.hasAudio ? "Voice narration" : "Silent preview"} · {result.duration}s</span>{result.seconds !== undefined && <span><Timer size={16}/> Generated in {result.seconds}s</span>}</div>
            </div>
            {result.hasAudio === false && <p role="status">Narration was unavailable. You can still play the video and read the transcript.</p>}
            <div className="result-actions"><a className="btn primary" href={result.video} download="teachmi-lesson.mp4"><Download size={17}/> Download MP4</a></div>
            <details className="code-panel">
              <summary><Code2 size={19}/> Animation code <ChevronDown size={17}/></summary>
              <div className="code-top"><span>animation.py</span><button className="btn secondary" onClick={async () => {
                try { await navigator.clipboard.writeText(result.code); setCopied(true); } catch { setCopied(false); }
              }}>{copied ? "Copied" : "Copy code"}</button></div>
              <pre tabIndex={0}><code>{result.code}</code></pre>
            </details>
          </div>
          <aside className="panel breakdown">
            <h2>Scene breakdown</h2><p>Narration transcript</p>
            <ol>{result.scenes.map((scene, index) => <li key={index}>
              <span>{String(index + 1).padStart(2, "0")}</span><div><h3>{scene.title}</h3><p>{scene.narration}</p></div>
            </li>)}</ol>
          </aside>
        </div>
      </> : pending ? <>
        <div className="studio-heading"><h1>{demoOnly && pending === "example" ? "Opening demo lesson." : "Generating your lesson."}</h1><p>{demoOnly && pending === "example" ? "Loading a prerecorded ManimGX lesson." : "Preparing the lesson and rendering with ManimGX."}</p></div>
        <div className="loading panel" role="status">
          <div className="loading-art"><LoaderCircle className="spin" size={35}/></div>
          <h2>{demoOnly && pending === "example" ? "Loading animation" : "Rendering animation"}</h2>
          <p>{pending === "example" ? selected.prompt : topic}</p>
          <div className="loading-bar"><span/></div>
          <span className="mono">MANIMGX · {duration} SEC · {language === "id" ? "INDONESIAN" : "ENGLISH"}</span>
        </div>
      </> : <>
        <div className="studio-heading"><h1>Create a visual lesson.</h1><p>Describe a STEM concept and turn it into a short, code-driven animation.</p></div>
        <div className="input-grid">
          <form className="panel editor" onSubmit={event => { event.preventDefault(); void generate(false); }}>
            <div className="panel-title"><BookOpen size={20}/><h2>Lesson brief</h2></div>
            <label htmlFor="topic">What would you like to explain?</label>
            <textarea id="topic" value={topic} onChange={event => setTopic(event.target.value)} minLength={3} maxLength={800} required/>
            <div className="chips" aria-label="Example prompts">
              {lessons.map(lesson => <button key={lesson.id} className="chip" type="button" aria-pressed={topic === lesson.prompt} onClick={() => { setTopic(lesson.prompt); setSelected(lesson); setError(""); }}>{lesson.name}</button>)}
            </div>
            <div className="settings">
              <label><span><BookOpen size={15}/> Education level</span><select value={level} onChange={event => setLevel(event.target.value)}><option>Middle school</option><option>High school</option><option>University</option></select></label>
              <label><span><Globe2 size={15}/> Language</span><select value={language} onChange={event => setLanguage(event.target.value)}><option value="id">Indonesian</option><option value="en">English</option></select></label>
              <label><span><Timer size={15}/> Duration</span><select value={duration} onChange={event => setDuration(Number(event.target.value))}><option value={15}>15 seconds</option><option value={30}>30 seconds</option></select></label>
            </div>
            {error && <p className="error" role="alert"><TriangleAlert size={17}/> {error}</p>}
            <div className="form-bottom"><button className="btn primary" type="submit" disabled={topic.trim().length < 3}>Generate Lesson <ArrowRight size={17}/></button><span>{demoOnly ? "Three supported ManimGX templates" : "Gemini + ManimGX"}</span></div>
          </form>
          <aside className="panel studio-example">
            <div className="panel-title"><Clapperboard size={20}/><h2>Example render</h2></div>
            <video key={selected.id} controls playsInline preload="metadata" src={`/examples/${selected.id}.mp4`} poster={`/examples/${selected.id}.jpg`} aria-label={`${selected.name} narrated example`}/>
            <h3>{selected.name}</h3><p>{selected.summary}</p>
            <button className="btn secondary" type="button" onClick={() => void generate(true)}><Play size={15}/> {demoOnly ? "Open demo lesson" : "Render demo lesson"}</button>
            <p className="small">{demoOnly ? "Plays a prerecorded ManimGX lesson in the selected language and duration." : "Uses a preset lesson plan and renders it locally."}</p>
          </aside>
        </div>
      </>}
    </main>
  </div>;
}
