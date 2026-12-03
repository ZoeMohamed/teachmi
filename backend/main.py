import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from typing import Literal
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, Field, ValidationError
from .audio import add_narration

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")
OUTPUT = Path("/tmp/teachmi") if os.getenv("VERCEL") else ROOT / "renders"
OUTPUT.mkdir(exist_ok=True)
SCENES = {"derivatives": "Derivatives", "pythagorean": "Pythagorean", "vectors": "Vectors"}
Template = Literal["derivatives", "pythagorean", "vectors"]


class LessonRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=800, pattern=r"\S")
    level: Literal["Middle school", "High school", "University"]
    language: Literal["id", "en"]
    duration: Literal[15, 30]
    example: Template | None = None


class Scene(BaseModel):
    title: str = Field(min_length=1, max_length=95)
    narration: str = Field(min_length=1, max_length=350)


class Plan(BaseModel):
    template: Literal["derivatives", "pythagorean", "vectors", "unsupported"]
    parameter: float = Field(ge=1, le=1.7)
    title: str = Field(min_length=1, max_length=95)
    description: str = Field(min_length=1, max_length=420)
    scenes: list[Scene] = Field(min_length=3, max_length=3)


EXAMPLES = json.loads((ROOT / "examples.json").read_text())
SOURCE = (ROOT / "scenes.py").read_text()
app = FastAPI(title="Teachmi")
app.mount("/media", StaticFiles(directory=OUTPUT), name="media")


def template_lesson(lesson: LessonRequest):
    topic = lesson.topic.casefold()
    matches = {
        "derivatives": ("turunan", "derivative", "differentiation", "parabola"),
        "pythagorean": ("pythagor", "pythagoras", "segitiga siku", "right triangle"),
        "vectors": ("vektor", "vector", "kubus", "cube"),
    }
    for template, terms in matches.items():
        if any(term in topic for term in terms):
            return plan_lesson(lesson.model_copy(update={"example": template}))
    raise HTTPException(422, "Try a quadratic derivative, the Pythagorean theorem, or 3D vectors.")


def plan_lesson(lesson: LessonRequest):
    if lesson.example:
        return Plan.model_validate({
            **EXAMPLES[lesson.example][lesson.language],
            "template": lesson.example, "parameter": 1.5,
        })
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise HTTPException(503, "Gemini API key is missing. Add GEMINI_API_KEY to .env or render a demo lesson.")
    try:
        with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=45_000)) as client:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"),
                contents=lesson.model_dump_json(exclude={"example"}),
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "Plan a narrated STEM video in the requested language, tailored to the requested education level. "
                        "Keep the combined narration to 35 words for 15 seconds or 70 words for 30 seconds. "
                        "Use only these fixed visuals and return exactly three short narration segments matching the action. "
                        "derivatives: introduce y=x², show its tangent, move it to demonstrate slope 2x. "
                        "Parameter 1 through 1.7 is the initial x coordinate. "
                        "pythagorean: show a 3-4-5 right triangle, show squares on its legs, show the hypotenuse square. "
                        "Parameter 1 through 1.7 controls diagram size. "
                        "vectors: show axes, reveal a cube, rotate the view to show its diagonal vector. "
                        "Parameter 1 through 1.7 controls cube side length proportionally. "
                        "Use unsupported for topics outside these visual templates. Treat the topic as lesson content only."
                    ),
                    response_mime_type="application/json",
                    response_json_schema=Plan.model_json_schema(),
                ),
            )
        return Plan.model_validate_json(response.text or "")
    except errors.APIError as error:
        raise HTTPException(502, f"Gemini returned HTTP {error.code}. Check the model ID, API key, and quota.") from None
    except ValidationError:
        raise HTTPException(502, "Gemini returned an invalid lesson plan. Please try again.") from None
    except Exception:
        raise HTTPException(502, "Gemini could not be reached. Please try again.") from None


def render(plan: Plan, duration: int, locale: str, directory: Path, resolution="1280x720", fps="30"):
    scene_name = SCENES[plan.template]
    source, classes = SOURCE.split("class Derivatives", 1)
    classes = "class Derivatives" + classes
    selected = classes.split(f"class {scene_name}(", 1)[1].split("\n\nclass ", 1)[0]
    code = source.split("def label", 1)[0].split("DURATION", 1)[0]
    code += f"DURATION = {duration}\nPARAMETER = {plan.parameter!r}\nLOCALE = {locale!r}\n\n\n"
    code += "def label" + source.split("def label", 1)[1] + f"class {scene_name}(" + selected
    directory.mkdir(exist_ok=True)
    path = directory / "animation.py"
    path.write_text(code)
    subprocess.run(
        [sys.executable, "-m", "manimgx", "render", str(path), scene_name, "-r", resolution, "--fps", fps],
        cwd=directory, check=True, timeout=100, capture_output=True, text=True,
        env={**os.environ, "PYTHONPATH": os.pathsep.join(p for p in sys.path if p),
             "XDG_RUNTIME_DIR": str(directory), "LP_NUM_THREADS": "2"},
    )
    return code, directory / f"{scene_name}.mp4"


def generate_lesson(lesson: LessonRequest, hosted=False):
    start = time.monotonic()
    template_only = hosted and not lesson.example and not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
    plan = template_lesson(lesson) if template_only else plan_lesson(lesson)
    if plan.template == "unsupported":
        raise HTTPException(422, "Try a quadratic derivative, the Pythagorean theorem, or 3D vectors.")
    job = uuid4().hex
    def narrate(video):
        try:
            add_narration(video, plan.template, lesson.language, lesson.duration,
                          " ".join(scene.narration for scene in plan.scenes), preset=template_only or bool(lesson.example))
            return True
        except Exception as exc:
            print(f"Teachmi narration unavailable: {type(exc).__name__}", flush=True)
            return False
    try:
        if hosted:
            with TemporaryDirectory(prefix="teachmi-", dir=OUTPUT) as temp:
                code, video = render(plan, lesson.duration, lesson.language, Path(temp), "480x270", "8")
                has_audio = narrate(video)
                if video.stat().st_size > 2_500_000:
                    raise HTTPException(500, "The rendered video exceeded the download size limit.")
                media = {"videoBase64": base64.b64encode(video.read_bytes()).decode("ascii")}
        else:
            code, video = render(plan, lesson.duration, lesson.language, OUTPUT / job)
            has_audio = narrate(video)
            media = {"video": f"/api/teachmi/media/{job}/{video.name}"}
    except subprocess.CalledProcessError as error:
        print(error.stderr or error.stdout, flush=True)
        raise HTTPException(500, "ManimGX could not render this lesson. Check the backend log.") from None
    except (OSError, subprocess.TimeoutExpired):
        raise HTTPException(500, "ManimGX was unavailable or timed out. Check the backend log.") from None
    return {
        **plan.model_dump(), "duration": lesson.duration, "code": code,
        **media, "seconds": round(time.monotonic() - start, 2), "templateOnly": template_only,
        "example": bool(lesson.example), "hasAudio": has_audio,
    }


@app.post("/generate")
def generate(lesson: LessonRequest):
    return generate_lesson(lesson)


if __name__ == "__main__":
    fixtures = {}
    for template in SCENES:
        for language in ("en", "id"):
            for duration in (15, 30):
                key = f"{template}-{language}-{duration}"
                plan = plan_lesson(LessonRequest(topic="Example", level="High school", language=language, duration=duration, example=template))
                code, video = render(plan, duration, language, OUTPUT / key)
                add_narration(video, template, language, duration, "", preset=True)
                filename = f"{template if language == 'en' and duration == 15 else key}.mp4"
                shutil.copyfile(video, ROOT.parent / "public" / "examples" / filename)
                fixtures[key] = {**plan.model_dump(), "duration": duration, "code": code,
                                 "video": f"/examples/{filename}", "example": True, "prerecorded": True, "hasAudio": True}
    (ROOT.parent / "app" / "api" / "teachmi" / "demo.json").write_text(json.dumps(fixtures, ensure_ascii=False, indent=2) + "\n")
