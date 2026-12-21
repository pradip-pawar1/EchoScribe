from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pydantic import Field, field_validator
from pathlib import Path

from engine import SingleFile, BatchFolder
from config import Ask

inputs = Ask()
app = FastAPI()

class TranscriptRequest(BaseModel):
    source      : Path = Field(..., examples=["c:user/xyz/documents.mp4"])
    destination : Path = Field(..., examples=["c:user/xyz/saves"])
    model       : str = Field("base", examples=["tiny", "small", "medium", "large"])

    @field_validator("model")
    @classmethod
    def verify_models(cls, value):
        '''verifys the model is valid or not'''

        MODELS = ["tiny", "base", "small", "medium", "large"]
        if not value.lower() in MODELS:
            raise ValueError(
                f"model must be from {MODELS}"
            )
        return value.lower()
    

@app.get('/')
def home() -> dict:
    return {
        "message":"Wlecome to Whisper Transcript"
    }

@app.post('/transcribe/singlefile')
def single_file(requests: TranscriptRequest):
    '''Method will transcribe the single file'''

    hardware = inputs.get_hardware_options()
    configs = {
        "source"        : requests.source,
        "output"        : requests.destination,
        "model"         : requests.model,
        "device"        : hardware["default_device"],
        "compute_type"  : hardware["default_compute_type"]
    }

    engine = SingleFile(configs)
    
    try:
        result = engine.transcription()
    except FileNotFoundError as exp:
        raise HTTPException(
            status_code=404,
            detail=f"file not found \n{str(exp)}"
        )

    return {
        "transcription status": result,
    }


@app.post('/transcribe/batchfile')
def batch_file(requests:TranscriptRequest):
    '''Method will transcribe the Complete folder'''

    hardware = inputs.get_hardware_options()
    configs = {
        "source"        : requests.source,
        "output"        : requests.destination,
        "model"         : requests.model,
        "device"        : hardware["default_device"],
        "compute_type"  : hardware["default_compute_type"]
    }
    
    engine = BatchFolder(configs)

    try:
        result = engine.transcription()

    except FileNotFoundError as exp:
        raise HTTPException(
            status_code=404,
            detail=f"File not found \n{str(exp)}"
        )

    return {
        "transcription status" : result
    }
