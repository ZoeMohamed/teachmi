import base64
import os
from pathlib import Path
import subprocess
import sys
import wave

from google import genai
from google.genai import types
from imageio_ffmpeg import get_ffmpeg_exe

TRACKS = Path(__file__).resolve().parent / "narration"


def add_narration(video, template, language, duration, transcript, *, preset):
    tempo = 1
    if preset:
        audio = TRACKS / f"{template}-{language}.m4a"
    else:
        audio = video.with_name("narration.wav")
        if sys.platform == "darwin":
            voice = "Damayanti" if language == "id" else "Samantha"
            subprocess.run(
                ["say", "-v", voice, "-r", "170", "--file-format=WAVE", "--data-format=LEI16@24000",
                 "-o", str(audio), "--", transcript], check=True, timeout=20, capture_output=True,
            )
        else:
            key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
            with genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=20_000)) as client:
                speech = client.interactions.create(
                    model=os.getenv("GEMINI_TTS_MODEL", "gemini-3.8-flash-lite-tts"),
                    input=transcript,
                    response_format={"type": "audio"},
                    generation_config={"speech_config": [{"voice": "Kore"}]},
                )
            audio.write_bytes(base64.b64decode(speech.output_audio.data))
        with wave.open(str(audio), "rb") as track:
            tempo = max(1, track.getnframes() / track.getframerate() / (duration - 0.4))

    output = video.with_suffix(".narrated.mp4")
    subprocess.run(
        [get_ffmpeg_exe(), "-loglevel", "error", "-i", str(video), "-i", str(audio),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", f"atempo={tempo:.4f},apad",
         "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", str(output)],
        check=True, timeout=12, capture_output=True,
    )
    output.replace(video)
