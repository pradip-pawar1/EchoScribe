from faster_whisper import WhisperModel
from config import ExecutionTest

execuation = ExecutionTest()
configs = execuation.collect_config()

class SingleFile:
    '''Transcribe the single file'''

    VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}

    def __init__(self, configurations: dict):
        self.configs = configurations
        self.source = configurations["source"]
        self.output = configurations["output"]

    def transcribe(self):
        '''single file trasncription engine'''

        # load model 
        if self.source.suffix.lower() in self.VIDEO_EXTENSIONS:
            model = WhisperModel(
                self.configs["model"],
                device= self.configs["device"],
                compute_type= self.configs["compute_type"]
            )
            print(f"{self.configs["model"]} loaded succesfully")
        else:
            print("file type is not supported")

        print(f"preparing transcription for file {self.source.name}")

        segment, info = model.transcribe(
            str(self.source),
            beam_size=1,
            vad_filter=True
            )

        transcript_file = self.output / f"{self.source.stem}.txt"

        with open(transcript_file, "w", encoding="utf-8") as file:
            text = (
                f"[{segment.start:.2f}s - "
                f"{segment.end:.2f}s] {segment.text}\n"
            )
            file.write(text)


if __name__ == "__main__":
    obj = SingleFile(
        configurations= configs
    )