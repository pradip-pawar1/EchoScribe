import ctranslate2
import torch


class Ask:
    '''Takes essential data from user'''
    def trans_type(self) -> str:
        fields = ["single file", "batch folder"]
        print(f"1 -> {fields[0]}\n2 -> {fields[1]}")

        while True:
            try:
                choice = int(input("Enter your transcription type: -> "))
                if 1 <= choice <= len(fields):
                    return fields[choice - 1]
                print("Please enter a valid option (1 or 2)...")
            except ValueError:
                print("Please enter a valid number...")

    def source(self) -> str:
        '''Returns the source path'''
        location = input("Enter the path of the file -> ")
        return location

    def destination(self) -> str:
        '''Returns the destination path'''
        location = input("Enter the path to save trasncription -> ")
        return location

    def select_model(self) -> str:
        '''Returns the model chosen to transcribe'''
        MODELS: dict = {
                1: "tiny",
                2: "base",
                3: "small",
                4: "medium",
                5: "large"
            }

        for key, val in MODELS.items():
            print(f"{key} : {val}")

        while True:
            try:
                choice = int(input("Enter your transcription model: -> "))
                if 1 <= choice <= len(MODELS):
                    return MODELS[choice]
                print("Please enter a valid option (1 or 5)...")
            except ValueError:
                print("Please enter a valid number...")
    
    def get_hardware_options():
        """Returns available devices and their supported compute types."""
        devices = {}
        
        devices["cpu"] = sorted(
            ctranslate2.get_supported_compute_types("cpu")
        )

        if torch.cuda.is_available():
            devices["cuda"] = sorted(
                ctranslate2.get_supported_compute_types("cuda")
            )

        priority = ["int8", "int8_float16", "float16",
                    "int8_float32", "float32"]

        device = "cuda" if "cuda" in devices else "cpu"

        compute_type = next(
            (item for item in priority if item in devices[device]),
            None
        )

        return {
            "devices": devices,
            "default_device": device,
            "default_compute_type": compute_type
        }
        

class ExecuationTest:
    '''Runs a configuration test before starting the run'''
    obj = Ask()
    hardware = obj.get_hardware_options()

    config = {
        "transcription" : obj.trans_type(),
        "source" : obj.source(),
        "output" : obj.destination(),
        "model" : obj.select_model(),
        "device" : hardware["default_device"],
        "compute_type" : hardware["default_compute_type"]
    }
