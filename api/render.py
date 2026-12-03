from fastapi import FastAPI

from backend.main import LessonRequest, generate_lesson

app = FastAPI()


@app.post("/api/render")
def render(lesson: LessonRequest):
    return generate_lesson(lesson, hosted=True)
