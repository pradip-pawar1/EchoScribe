from fastapi import FastAPI
from api.config import ExecuationTest

app = FastAPI()

@app.get('/')
def home() -> dict:
    return {
        "Wlecome to Whisper Transcript"
    }