from faster_whisper import WhisperModel
import time

class SingleFile:
    '''Transcribe the single file'''

    VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}

    def __init__(self, configurations: dict):
        self.configs = configurations
        self.source = configurations["source"]
        self.output = configurations["output"]

        self.model = None

    def load_model(self):
        '''Loads the whisper model.'''
        print(f"Loading {self.configs['model']} model...")

        self.model = WhisperModel(
            self.configs['model'],
            device=self.configs["device"],
            compute_type=self.configs["compute_type"]
        )

    def transcription(self):
        '''single file trasncription engine'''

        if not self.source.is_file():
            raise FileNotFoundError(
                f"Source not found: {self.source}"
            )

        transcript_file = self.output / f"{self.source.stem}.txt" 
 
        if self.model is None:
            self.load_model()

        print(f"preparing transcription for file {self.source.name}")

        file_start = time.perf_counter()
        segments, info = self.model.transcribe(
            str(self.source),
            beam_size=1,
            vad_filter=True
        )

        with open(transcript_file, "w", encoding="utf-8") as file:
            for segment in segments:
                text = (
                    f"[{segment.start:.2f}s - "
                    f"{segment.end:.2f}s] {segment.text}\n"
                )
                file.write(text)
        elapsed = time.perf_counter() - file_start

        print(f"Transcript saved: {transcript_file.name}")
        print(f"Transcription completed in {elapsed:.2f}S")

        return {
            "file": self.source.name,
            "time": elapsed,
            "transcript": str(transcript_file),
            "lanuage": info.language,
            "duration": info.duration,
        }

class BatchFolder:
    '''This class will transcribe in bulk'''
    VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}
    
    def __init__(self, configurations: dict):
        self.configs = configurations
        self.source = configurations["source"]
        self.output = configurations["output"]

        self.model = None

    def load_model(self):
        '''Loads the whisper model.'''
        print(f"Loading {self.configs['model']} model...")

        self.model = WhisperModel(
            self.configs['model'],
            device=self.configs["device"],
            compute_type=self.configs["compute_type"]
        )

    def transcription(self):
        """Transcribes all supported files in the source folder."""

        if not self.source.is_dir():
            raise FileNotFoundError(
                f"Source folder not found: {self.source}"
            )

        if self.model is None:
            self.load_model()

        self.output.mkdir(parents=True, exist_ok=True)

        files = [
            file_path
            for file_path in self.source.iterdir()
            if file_path.is_file()
            and file_path.suffix.lower() in self.VIDEO_EXTENSIONS
        ]

        if not files:
            print("No supported file found")
            return

        for file_path in files:
            transcript_file = self.output / f"{file_path.stem}.txt"

            if transcript_file.exists():
                print(f"Skipping (already exists): {file_path.name}")
                continue

            print(f"Transcribing: {file_path.name}...")

            file_start = time.perf_counter()
            segments, info = self.model.transcribe(
                str(file_path),
                beam_size=1,
                vad_filter=True
            )

            with open(transcript_file, "w", encoding="utf-8") as file:
                for segment in segments:
                    text = (
                        f"[{segment.start:.2f}s - "
                        f"{segment.end:.2f}s] {segment.text}\n"
                    )
                    file.write(text)
            elapsed = (time.perf_counter() - file_start)/60
            print(f"Completed : {file_path.name}, Time : {elapsed:.2f}Min")

        return {
            "time": elapsed,
            "transcript": files,
            "lanuage": info.language,
            "duration": info.duration,
        }

if __name__ == "__main__":
    from config import ExecutionTest

    execution = ExecutionTest()
    configs = execution.collect_config()

    # engine1 = SingleFile(configs)
    engine2 = BatchFolder(configs)
    result = engine2.transcription()