import Link from "next/link";
import { ArrowDown, ArrowRight, ArrowUpRight, Braces, Clapperboard, MessageSquareText, Play, Workflow } from "lucide-react";
import { Brand, lessons } from "./brand";

const workflow = [
  { title: "Describe", icon: MessageSquareText, text: "Start with a STEM concept. Set the education level, language, and length." },
  { title: "Generate", icon: Workflow, text: "Gemini turns your prompt into a scene-by-scene plan with a narration script." },
  { title: "Visualize", icon: Clapperboard, text: "ManimGX renders the math. Play the lesson, inspect the code, or download the MP4." },
];

export default function Home() {
  return <>
    <header className="topbar"><div className="wrap nav">
      <Brand/>
      <nav aria-label="Main navigation"><a href="#workflow">How It Works</a><a href="#examples">Examples</a></nav>
      <Link className="btn primary nav-cta" href="/studio">Create a Lesson <ArrowUpRight size={16}/></Link>
    </div></header>
    <main>
      <section className="hero"><div className="wrap hero-grid">
        <div className="hero-copy">
          <h1>Make the<br/>abstract <em>visible.</em></h1>
          <p>Transform complex STEM concepts into customizable visual lessons powered by AI.</p>
          <div className="actions">
            <Link className="btn primary" href="/studio">Create a Lesson <ArrowRight size={17}/></Link>
            <a className="btn secondary" href="#demo"><Play size={16}/> Watch Demo</a>
          </div>
        </div>
        <figure className="showcase">
          <div className="showcase-top"><span><span className="indicator"/> LESSON PREVIEW</span><span>MANIMGX RENDER</span></div>
          <video controls playsInline preload="metadata" poster="/examples/derivatives.jpg" src="/examples/derivatives.mp4" aria-label="Silent derivative example"/>
          <figcaption><span>Seeing the derivative</span><span>Example lesson · 15 sec</span></figcaption>
        </figure>
      </div></section>
      <section className="wrap section workflow" id="workflow">
        <div className="section-head"><h2>From a prompt to a lesson.</h2><p>Three steps from concept to animation.</p></div>
        <ol className="step-grid">
          {workflow.map(({ title, icon: Icon, text }, index) => <li key={title}>
            <div className="step-top"><span className="tile"><Icon size={21}/></span><span className="mono">0{index + 1}</span></div>
            <h3>{title}</h3><p>{text}</p>
          </li>)}
        </ol>
      </section>
      <section className="sample-section" id="examples"><div className="wrap section">
        <div className="section-head"><h2>See the lessons in motion.</h2><p>Three example lessons rendered with ManimGX.</p></div>
        <div className="sample-grid">
          {lessons.map(lesson => <article className="sample" key={lesson.id}>
            <video controls playsInline preload="metadata" src={`/examples/${lesson.id}.mp4`} poster={`/examples/${lesson.id}.jpg`} aria-label={`${lesson.name} silent example`}/>
            <div className="sample-copy"><span className="mono">{lesson.field}</span><h3>{lesson.name}</h3><p>{lesson.summary}</p>
              <Link className="text-link" href={`/studio?example=${lesson.id}`}>Try this prompt <ArrowUpRight size={15}/></Link>
            </div>
          </article>)}
        </div>
      </div></section>
      <section className="wrap section tech" id="demo">
        <div>
          <div className="tile"><Braces size={22}/></div>
          <h2>Every frame starts with code.</h2>
          <p>Gemini plans the explanation and chooses from supported animation parameters. ManimGX renders them through trusted Python templates, with geometry, graphs, and camera motion defined in code.</p>
          <a className="text-link" href="https://cloud.abhipraya.dev/s/8cKXLYRCkySdT79">Open the original sample <ArrowUpRight size={16}/></a>
        </div>
        <figure className="demo-film"><video controls playsInline preload="metadata" poster="/examples/demo.jpg" src="/examples/demo.mp4" aria-label="Original Teachmi sample video"/><figcaption>Original sample video</figcaption></figure>
      </section>
      <section className="final"><div className="wrap final-inner">
        <div><h2>What will you make visible?</h2><p>Turn a STEM concept into a visual lesson.</p></div>
        <Link className="btn" href="/studio">Create a Lesson <ArrowRight size={17}/></Link>
      </div></section>
    </main>
    <footer className="wrap footer"><Brand/><span>Make the abstract visible.</span><a className="text-link" href="#top">Back to top <ArrowDown className="rotate" size={15}/></a></footer>
  </>;
}
