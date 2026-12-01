
import ctranslate2
from pathlib import Path


class Ask:
    """Collects essential configuration from the user."""
    
    VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}

    def trans_type(self) -> str:
        '''collects the transcription type'''

        fields = ["single file", "batch folder"]
        print("1 -> Single file\n2 -> Batch folder")

        while True:
            try:
                choice = int(input("Enter transcription type: "))

                if 1 <= choice <= len(fields):
                    return fields[choice - 1]
                print("Please enter a valid option (1 or 2).")
            except ValueError:
                print("Please enter a valid number.")

    def source(self, trans_type: str) -> Path:
        """Returns a valid source file or folder."""

        while True:
            raw_path = input("Enter source path: ").strip().strip('"').strip("'")

            if not raw_path:
                print("Path cannot be empty.")
                continue

            candidate = Path(raw_path).expanduser()

            if trans_type == "single file":
                if candidate.is_file():
                    if candidate.suffix.lower() in self.VIDEO_EXTENSIONS:
                        return Path(candidate.resolve())

                    print("Unsupported file extension.")
                else:
                    print("File does not exist. Try again.")

            elif trans_type == "batch folder":
                if candidate.is_dir():
                    return Path(candidate.resolve())
                print("Invalid folder path. Try again.")

    def destination(self, trans_type: str) -> Path:
        """Validates and prepares the output location."""

        while True:
            raw_path = input("Enter destination path: ").strip().strip('"').strip("'")

            if not raw_path:
                print("Path cannot be empty.")
                continue

            candidate = Path(raw_path).expanduser()

            try:
                if trans_type == "single file":
                    if candidate.exists() and candidate.is_dir():
                        print("Please provide a transcript file path.")
                        continue

                    candidate.parent.mkdir(parents=True, exist_ok=True)

                else:
                    if candidate.exists() and not candidate.is_dir():
                        print("Destination must be a folder.")
                        continue

                    candidate.mkdir(parents=True, exist_ok=True)
                return Path(candidate.resolve())
            
            except OSError as exc:
                print(f"Invalid destination: {exc}")

    def select_model(self) -> str:
        """Returns the selected Whisper model."""

        models = {
            1: "tiny",
            2: "base",
            3: "small",
            4: "medium",
            5: "large"
        }

        for key, value in models.items():
            print(f"{key} -> {value}")

        while True:
            try:
                choice = int(input("Select Whisper model: "))
                if choice in models:
                    return models[choice]
                print("Please enter a valid option (1-5).")

            except ValueError:
                print("Please enter a valid number.")

    def get_hardware_options(self):
        """Detects available devices and supported compute types."""
        devices = {
            "cpu": sorted(ctranslate2.get_supported_compute_types("cpu"))
        }

        if ctranslate2.get_cuda_device_count() > 0:
            devices["cuda"] = sorted(ctranslate2.get_supported_compute_types("cuda"))

        priority = {
            "cpu": ["int8", "int8_float32", "float32"],
            "cuda": ["float16", "int8_float16", "int8", "float32"]
        }

        device = (
            "cuda"
            if devices.get("cuda")
            else "cpu"
        )

        compute_type = next(
            (
                item for item in priority[device]
                if item in devices[device]
            ),
            None
        )

        if compute_type is None:
            raise RuntimeError(
                f"No supported compute type found for {device}."
            )

        return {
            "devices": devices,
            "default_device": device,
            "default_compute_type": compute_type
        }


class ExecutionTest:
    """Collects and prepares the transcription configuration."""

    def __init__(self):
        self.ask = Ask()
        self.hardware = self.ask.get_hardware_options()

    def collect_config(self):

        trans_type = self.ask.trans_type()

        config = {
            "transcription": trans_type,
            "source": self.ask.source(trans_type),
            "output": self.ask.destination(trans_type),
            "model": self.ask.select_model(),
            "device": self.hardware["default_device"],
            "compute_type": self.hardware["default_compute_type"],
            "available_devices": self.hardware["devices"]
        }

        return config


if __name__ == "__main__":
    execution = ExecutionTest()
    config = execution.collect_config()

    print("\nConfiguration collected successfully!")
    for key, value in config.items():
        print(f"{key}: {value}")
