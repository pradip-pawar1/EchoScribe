from pathlib import Path
import requests
from PySide6.QtCore import QThread, Signal

API_BASE_URL = "http://127.0.0.1:8765"


class TranscriptionWorker(QThread):
    status_changed = Signal(str)
    progress_changed = Signal(int)
    finished_ok = Signal(str)
    failed = Signal(str)

    def __init__(self, source: Path, output: Path, model_name: str, mode: str):
        super().__init__()
        self.source = Path(source)
        self.output = Path(output)
        self.model_name = model_name
        self.mode = mode

    def run(self):
        endpoint = "/transcribe/singlefile" if self.mode == "single" else "/transcribe/batchfile"
        payload = {
            "source": str(self.source),
            "destination": str(self.output),
            "model": self.model_name,
        }
        try:
            self.status_changed.emit("Sending job to the local EcoScribe API…")
            self.progress_changed.emit(10)
            response = requests.post(
                f"{API_BASE_URL}{endpoint}", json=payload, timeout=None
            )
            if not response.ok:
                try:
                    detail = response.json().get("detail", response.text)
                except ValueError:
                    detail = response.text
                raise RuntimeError(detail)

            result = response.json()
            self.progress_changed.emit(100)
            if self.mode == "single":
                if result.get("status") == "skipped":
                    message = f"Transcript already exists:\n{result['transcript']}"
                else:
                    message = f"Transcript saved:\n{result['transcript']}\n\nLanguage: {result.get('language') or 'unknown'}"
            else:
                message = (
                    f"Batch completed.\n\n"
                    f"Completed: {result.get('completed', 0)}\n"
                    f"Skipped: {result.get('skipped', 0)}\n"
                    f"Failed: {result.get('failed', 0)}\n\n"
                    f"Saved to: {self.output}"
                )
            self.finished_ok.emit(message)
        except requests.RequestException as exc:
            self.failed.emit(f"Could not communicate with the local API: {exc}")
        except Exception as exc:
            self.failed.emit(str(exc))
