from faster_whisper import WhisperModel
import warnings
from pathlib import Path

from supports import Support

warnings.filterwarnings("ignore")

file_path, output_path = Support.take_location()
output_path.mkdir(exist_ok = True)

video_extensions = {".mp4", ".mkv", ".mov", ".webm", ".m4a"}
print(f"If video type is not of {video_extensions}, then whisper will not transcript it!")

