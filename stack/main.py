"""
El Faro - Unified Vision, Chat & Voice API
Exposes local endpoints for image analysis, text chat, and speech-to-text,
all in one server (single port: 8000, HTTPS).

- Vision/Chat: elfaro3-mini (Moondream, output capped ~80 tokens) via Ollama
- Voice (STT): whisper.cpp (compiled C++ binary) via subprocess + ffmpeg

Designed for offline deployment in crisis zones and rural areas.

This is the NODE #2 deployment version:
  * MODEL_NAME = "elfaro3-mini"   (9s warm, validated)
  * whisper.cpp instead of Python whisper (lighter on 2011 hardware)
  * uvicorn with SSL (mobile browsers require HTTPS for the microphone)

Paths you may need to edit per machine are grouped under "Configuration".
"""

import base64
import os
import subprocess
import tempfile
import httpx
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

# ─── Configuration ────────────────────────────────────────────────────────────
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "elfaro3-mini"

# whisper.cpp paths — adjust if you cloned/built it elsewhere.
WHISPER_BIN = "/home/el-faro/whisper.cpp/build/bin/whisper-cli"
WHISPER_MODEL = "/home/el-faro/whisper.cpp/models/ggml-base.bin"

# TLS certificate (self-signed) — must sit next to this file.
# Generate with the openssl command in the deployment guide.
SSL_CERT = "cert.pem"
SSL_KEY = "key.pem"

DEFAULT_PROMPT = (
    "Analyze the image and describe what you observe. "
    "If it shows a plant or crop, identify its condition and give simple, practical advice. "
    "If it shows a person, wound, or health situation, provide basic first-aid guidance. "
    "Be concise and use accessible language."
)
ALLOWED_AUDIO_TYPES = {
    "audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3",
    "audio/webm", "audio/ogg", "audio/m4a", "audio/x-m4a", "audio/mp4"
}

# ─── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="El Faro Unified API",
    description="Local vision, chat, and voice endpoints for rural and crisis zone deployment.",
    version="2.0.0",
)

# Allow the frontend (HTML file served from a different origin/port)
# to call this API from the browser without CORS errors.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Response Schemas ─────────────────────────────────────────────────────────
class AnalysisResponse(BaseModel):
    status: str
    model: str
    analysis: dict


# ─── Health Check ─────────────────────────────────────────────────────────────
@app.get("/health")
async def health_check():
    """Verify that the API and Ollama are ready."""
    ollama_ok = False
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get("http://localhost:11434/api/tags")
            ollama_ok = r.status_code == 200
    except Exception:
        pass

    if ollama_ok:
        return {
            "status": "ok",
            "ollama": "reachable",
            "model": MODEL_NAME,
            "whisper": "whisper.cpp (base)"
        }
    return JSONResponse(
        status_code=503,
        content={"status": "error", "detail": "Ollama is not reachable at localhost:11434"}
    )


# ─── Text-Only Chat Endpoint ──────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    status: str
    model: str
    response: dict


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    """
    Text-only conversation with the El Faro model (no image required).
    Used by the Chat Assistant tab and the voice pipeline
    (whisper.cpp transcript -> here -> response displayed in frontend).
    """
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    ollama_payload = {
        "model": MODEL_NAME,
        "prompt": message,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            ollama_response = await client.post(OLLAMA_URL, json=ollama_payload)
            ollama_response.raise_for_status()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Make sure it is running: `ollama serve`"
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. The model may still be loading."
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama returned an error: {e.response.text}"
        )

    raw = ollama_response.json()
    response_text = raw.get("response", "").strip()

    return ChatResponse(
        status="success",
        model=MODEL_NAME,
        response={
            "text": response_text,
            "message_received": message,
            "tokens_evaluated": raw.get("eval_count"),
            "duration_ms": round(raw.get("total_duration", 0) / 1_000_000),
        }
    )


# ─── Voice Transcription Endpoint (whisper.cpp) ───────────────────────────────
class TranscriptionResponse(BaseModel):
    status: str
    text: str


def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribe an audio file to text using whisper.cpp (compiled C++ binary).

    Pipeline: incoming audio -> ffmpeg converts to 16kHz mono WAV ->
    whisper-cli transcribes -> read the .txt it writes -> clean up temp files.

    Requires ffmpeg on PATH and whisper.cpp built at WHISPER_BIN.
    """
    wav_path = audio_file_path + ".converted.wav"
    convert_cmd = [
        "ffmpeg", "-y", "-i", audio_file_path,
        "-ar", "16000", "-ac", "1", "-f", "wav", wav_path,
    ]
    subprocess.run(convert_cmd, capture_output=True, check=True)

    whisper_cmd = [
        WHISPER_BIN, "-m", WHISPER_MODEL, "-f", wav_path,
        "-nt", "-otxt", "-l", "en",
    ]
    subprocess.run(whisper_cmd, capture_output=True, check=True)

    txt_path = wav_path + ".txt"
    try:
        with open(txt_path, "r") as f:
            text = f.read().strip()
    finally:
        for p in (wav_path, txt_path):
            if os.path.exists(p):
                os.remove(p)
    return text


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(audio: UploadFile = File(..., description="Audio file to transcribe")):
    """
    Receive an audio file and return its transcription.

    - **audio**: The audio file (multipart/form-data) — WAV, MP3, WEBM, OGG, or M4A
    """
    audio_type_base = (audio.content_type or "").split(";")[0].strip()
    if audio_type_base not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported audio type: {audio.content_type}. "
                   f"Use WAV, MP3, WEBM, OGG, or M4A."
        )

    suffix = os.path.splitext(audio.filename or "")[1] or ".wav"
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await audio.read()
            tmp.write(content)
            tmp_path = tmp.name
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not save audio file: {str(e)}")

    try:
        text = transcribe_audio(tmp_path)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Transcription pipeline failed: {e.stderr.decode('utf-8', 'ignore')[:300]}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    return TranscriptionResponse(status="success", text=text.strip())


# ─── Vision / Crop Diagnosis Endpoint ────────────────────────────────────────
@app.post("/analyze-image", response_model=AnalysisResponse)
async def analyze_image(
    image: UploadFile = File(..., description="Image file to analyze (JPG, PNG, WEBP)"),
    prompt: Optional[str] = Form(
        default=None,
        description="Optional custom prompt. Falls back to the default agricultural/health prompt."
    )
):
    """
    Receive an image and return a structured analysis from the El Faro local model.
    """
    allowed_types = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type: {image.content_type}. Use JPG, PNG or WEBP."
        )

    try:
        image_bytes = await image.read()
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read image: {str(e)}")

    active_prompt = prompt if prompt else DEFAULT_PROMPT
    payload = {
        "model": MODEL_NAME,
        "prompt": active_prompt,
        "images": [base64_image],
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            ollama_response = await client.post(OLLAMA_URL, json=payload)
            ollama_response.raise_for_status()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Make sure it is running: `ollama serve`"
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. The model may still be loading."
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama returned an error: {e.response.text}"
        )

    raw = ollama_response.json()
    response_text = raw.get("response", "").strip()

    return AnalysisResponse(
        status="success",
        model=MODEL_NAME,
        analysis={
            "response": response_text,
            "prompt_used": active_prompt,
            "image_filename": image.filename,
            "tokens_evaluated": raw.get("eval_count"),
            "duration_ms": round(raw.get("total_duration", 0) / 1_000_000),
        }
    )


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # HTTPS is required so mobile browsers allow microphone access (getUserMedia).
    # cert.pem / key.pem must sit in this same directory.
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        ssl_keyfile=SSL_KEY,
        ssl_certfile=SSL_CERT,
    )
