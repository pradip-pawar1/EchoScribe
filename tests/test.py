
from faster_whisper import WhisperModel
from pathlib import Path
import time


class SingleFile:
    """Transcribes a single audio/video file."""

    VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}

    def __init__(self, configurations: dict):
        self.configs = configurations
        self.source = Path(configurations["source"])
        self.output = Path(configurations["output"])

        self.model = None

    def load_model(self):
        """Loads the Whisper model."""

        print(f"Loading {self.configs['model']} model...")

        start = time.perf_counter()

        self.model = WhisperModel(
            self.configs["model"],
            device=self.configs["device"],
            compute_type=self.configs["compute_type"]
        )

        elapsed = time.perf_counter() - start

        print(f"Model loaded successfully in {elapsed:.2f}s")

    def transcribe(self):
        """Transcribes the source file and saves its transcript."""

        # Validate source
        if not self.source.is_file():
            raise FileNotFoundError(
                f"Source file not found: {self.source}"
            )

        if self.source.suffix.lower() not in self.VIDEO_EXTENSIONS:
            raise ValueError("File type is not supported.")

        # Prepare output file
        transcript_file = self.output / f"{self.source.stem}.txt"

        # Load model
        if self.model is None:
            self.load_model()

        print(f"Starting transcription: {self.source.name}")

        start = time.perf_counter()

        segments, info = self.model.transcribe(
            str(self.source),
            beam_size=1,
            vad_filter=True
        )

        # Write transcript
        with open(transcript_file, "w", encoding="utf-8") as file:
            for segment in segments:
                text = (
                    f"[{segment.start:.2f}s - "
                    f"{segment.end:.2f}s] {segment.text}\n"
                )
                file.write(text)

        elapsed = time.perf_counter() - start

        print(f"Transcript saved: {transcript_file.name}")
        print(f"Transcription completed in {elapsed:.2f}s")

        return {
            "status": "completed",
            "file": self.source.name,
            "transcript": str(transcript_file),
            "language": info.language,
            "duration": info.duration,
            "elapsed_time": round(elapsed, 2)
        }


if __name__ == "__main__":

    from config import ExecutionTest

    execution = ExecutionTest()
    configs = execution.collect_config()

    engine = SingleFile(configs)
    result = engine.transcribe()

    print("\nTranscription Result:")
    print(result)
