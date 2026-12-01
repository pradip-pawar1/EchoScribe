from config import ExecutionTest
from pathlib import Path

obj = ExecutionTest()
# data = obj.collect_config()

result = {
    'transcription': 'single file', 
    'source': 'C:\\Users\\pradip\\Videos\\rawFootage\\Day 052.mp4', 
    'output': 'C:\\Users\\pradip\\Videos\\rawFootage\\trans', 
    'model': 'small', 
    'device': 'cpu', 
    'compute_type': 'int8', 
    'available_devices': {'cpu': ['float32', 'int8', 'int8_float32']}
    }

# print(data["transcription"])
# print(data["model"])
# print(data["device"])

# print(data)
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".mp3"}

path = Path(r"C:\\Users\\pradip\\Videos\\rawFootage\\Day 052.mp4")
print(path.stem)