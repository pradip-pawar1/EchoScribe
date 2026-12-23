from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from api.config import Ask
from api.engine import SingleFile, BatchFolder

app = FastAPI(title="EcoScribe API", version="0.2.0")
hardware = Ask().get_hardware_options()


class TranscriptRequest(BaseModel):
    source: Path = Field(..., description="Absolute path to a media file or source folder")
    destination: Path = Field(..., description="Folder where transcript files will be saved")
    model: str = Field("base", description="Faster-Whisper model name")

    @field_validator("model")
    @classmethod
    def validate_model(cls, value: str) -> str:
        allowed = {"tiny", "base", "small", "medium", "large", "large-v2", "large-v3"}
        normalized = value.lower().strip()
        if normalized not in allowed:
            raise ValueError(f"Model must be one of: {', '.join(sorted(allowed))}")
        return normalized


def build_config(request: TranscriptRequest) -> dict:
    return {
        "source": request.source,
        "output": request.destination,
        "model": request.model,
        "device": hardware["default_device"],
        "compute_type": hardware["default_compute_type"],
    }


@app.get("/")
def home():
    return {
        "message": "EcoScribe API is running", 
        "hardware": hardware
        }


@app.post("/transcribe/singlefile")
def single_file(request: TranscriptRequest):
    try:
        return SingleFile(build_config(request)).transcription()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}") from exc


@app.post("/transcribe/batchfile")
def batch_file(request: TranscriptRequest):
    try:
        return BatchFolder(build_config(request)).transcription()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Batch transcription failed: {exc}") from exc
