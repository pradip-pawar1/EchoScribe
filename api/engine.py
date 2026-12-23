from pathlib import Path
from time import perf_counter
from faster_whisper import WhisperModel

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".mp4", ".mkv", ".mov", ".webm"}


class TranscriptionEngine:
    """Shared transcription engine used by both API endpoints."""

    def __init__(self, configurations: dict):
        self.configs = configurations
        self.source = Path(configurations["source"]).expanduser()
        self.output = Path(configurations["output"]).expanduser()
        self.model = None

    def load_model(self):
        self.model = WhisperModel(
            self.configs["model"],
            device=self.configs["device"],
            compute_type=self.configs["compute_type"],
        )

    def _transcribe_file(self, source: Path, target_name: str | None = None) -> dict:
        target = self.output / (target_name or f"{source.stem}.txt")
        if target.exists():
            return {
                "file": source.name, 
                "status": "skipped", 
                "transcript": str(target)
                }

        started = perf_counter()
        segments, info = self.model.transcribe(
            str(source), 
            beam_size=1, 
            vad_filter=True
            )
        with target.open("w", encoding="utf-8") as output_file:
            output_file.write(f"Language: {info.language or 'unknown'}\n")
            output_file.write(f"Duration: {info.duration:.2f}s\n\n")
            for segment in segments:
                output_file.write(
                    f"[{segment.start:.2f}s - {segment.end:.2f}s] {segment.text.strip()}\n"
                )

        return {
            "file": source.name,
            "status": "completed",
            "time_seconds": round(perf_counter() - started, 2),
            "transcript": str(target),
            "language": info.language,
            "duration_seconds": info.duration,
        }

    def transcribe_single(self) -> dict:
        if not self.source.is_file():
            raise FileNotFoundError(f"Source file not found: {self.source}")
        if self.source.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {self.source.suffix}")

        self.output.mkdir(parents=True, exist_ok=True)
        self.load_model()
        return self._transcribe_file(self.source)

    def transcribe_folder(self) -> dict:
        if not self.source.is_dir():
            raise FileNotFoundError(f"Source folder not found: {self.source}")

        files = sorted(
            path for path in self.source.iterdir()
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )
        # Identify files having identical names but different extensions.
        stem_counts = {}

        for path in files:
            key = path.stem.casefold()
            stem_counts[key] = stem_counts.get(key, 0) + 1
        if not files:
            return {"files_found": 0, "completed": 0, "skipped": 0, "results": []}

        self.output.mkdir(parents=True, exist_ok=True)
        self.load_model()
        results = []
        for path in files:
            try:
                target_name = None

                if stem_counts[path.stem.casefold()] > 1:
                    target_name = f"{path.stem}_{path.suffix.lstrip('.').lower()}.txt"

                results.append(
                    self._transcribe_file(path, target_name)
                )
            except Exception as exc:
                # One corrupt media file should not stop the remaining batch.
                results.append({"file": path.name, "status": "failed", "error": str(exc)})

        return {
            "files_found": len(files),
            "completed": sum(item["status"] == "completed" for item in results),
            "skipped": sum(item["status"] == "skipped" for item in results),
            "failed": sum(item["status"] == "failed" for item in results),
            "results": results,
        }


# Keep the existing class names available for existing scripts/imports.
class SingleFile(TranscriptionEngine):
    def transcription(self):
        return self.transcribe_single()


class BatchFolder(TranscriptionEngine):
    def transcription(self):
        return self.transcribe_folder()
