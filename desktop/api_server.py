import threading
import time

import uvicorn
from PySide6.QtCore import QThread


class ApiServerThread(QThread):
    """Runs the existing FastAPI app inside the desktop process."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.server = uvicorn.Server(
            uvicorn.Config(
                "api.main:app",
                host="127.0.0.1",
                port=8765,
                log_level="warning",
                access_log=False,
                log_config=None,
            )
        )
        self.ready = threading.Event()

    def run(self):
        self.server.install_signal_handlers = lambda: None
        original_startup = self.server.startup

        async def startup_with_signal(sockets=None):
            await original_startup(sockets=sockets)
            self.ready.set()

        self.server.startup = startup_with_signal
        self.server.run()

    def wait_until_ready(self, timeout=15):
        return self.ready.wait(timeout)

    def stop(self):
        self.server.should_exit = True
        self.wait(5000)
