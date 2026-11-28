from pathlib import Path
from typing import ClassVar

class Support:
    '''This class provides some helper funcinality to API'''
    MODELS: ClassVar[dict[int, str]] = {
        1: "tiny",
        2: "base",
        3: "small",
        4: "medium",
        5: "large"
    }

    @classmethod
    def choose_model(cls) -> str:
        for key, val in cls.MODELS.items():
            print(f"{key} : {val}")

        model = int(input("Choose the model you want to use: "))
        return cls.MODELS[model]   

    @classmethod
    def take_location(cls) -> Path:
        fields = ["File", "Folder"]
        transcription_type = input(f"Enter transcraption type ({fields}):-> ")
        file_path = input("Enter the file path:-> ")
        destination = input("Enter the transcription destination path: -> ")
        return Path(str(file_path)), Path(str(destination))

    @classmethod
    def ask(cls) -> dict:
        file_or_folder = input("what do you want to transcript: {singal file or Folder}:-> ")
        print("Enter the file Path:-> ")
        location = cls.take_location()
    

# check = Support()