from faster_whisper import WhisperModel
# from config import ExecutionTest

# execuation = ExecutionTest()
# configs = execuation.collect_config()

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

        print(f"Transcript saved: {transcript_file.name}")
        print(f"Transcription completed in ")

        return {
            "status": "completed",
            "file": self.source.name,
            "transcript": str(transcript_file),
            "lanuage": info.language,
            "duration": info.duration,
            # "elapsed_time": round(elapsed, 2)
        }


if __name__ == "__main__":
    from config import ExecutionTest

    execution = ExecutionTest()
    configs = execution.collect_config()

    engine = SingleFile(configs)
    result = engine.transcription()

    print("\nTranscription Result:")
    print(result)
