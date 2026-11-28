from fastapi import FastAPI

app = FastAPI()

@app.get('/')
def home() -> dict:
    return {
        "Wlecome to Whisper Transcript"
    }

    