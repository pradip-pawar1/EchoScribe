import sys
from pathlib import Path
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QComboBox, QFrame, QProgressBar,
    QMessageBox, QStackedWidget, QScrollArea
)
from desktop.worker import TranscriptionWorker

APP_NAME = "EcoScribe"

class EcoLogo(QWidget):
    """Small custom EcoScribe mark: leaf + sound-wave motif."""
    def __init__(self, size=42, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#167D68"))
        p.drawRoundedRect(2, 2, self.width()-4, self.height()-4, 13, 13)
        p.setPen(QPen(QColor("#FFFFFF"), 2.3, Qt.SolidLine, Qt.RoundCap))
        # A simple leaf outline and central stem
        p.drawArc(11, 9, 22, 24, 25*16, 285*16)
        p.drawLine(14, 29, 29, 14)
        p.setPen(QPen(QColor("#D8F4E9"), 2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(12, 22, 12, 25)
        p.drawLine(17, 18, 17, 28)
        p.drawLine(22, 14, 22, 23)
        p.end()

class ModeButton(QPushButton):
    def __init__(self, symbol, title, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setText(f"{symbol}\n{title}")
        self.setMinimumSize(112, 66)
        self.setCursor(Qt.PointingHandCursor)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        if getattr(sys, "frozen", False):
            icon_path = Path(sys._MEIPASS) / "assets" / "logo.ico"
        else:
            icon_path = Path(__file__).resolve().parent.parent / "assets" / "logo.ico"

        self.setWindowIcon(QIcon(str(icon_path)))
        self.setWindowTitle("EcoScribe")
        self.setMinimumSize(680, 720)
        self.resize(820, 900)
        self.source_path = None
        self.output_path = Path.home() / "Documents" / "EcoScribe Transcripts"
        self.worker = None
        self.mode = "single"

        central = QWidget()
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(20, 16, 20, 16)
        outer.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        outer.addWidget(scroll, 1)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.addStretch(1)

        card = QFrame()
        card.setObjectName("mainCard")
        card.setMaximumWidth(620)
        card.setMinimumWidth(0)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(34, 30, 34, 30)
        layout.setSpacing(16)

        header = QHBoxLayout()
        logo = EcoLogo(46)
        header.addWidget(logo)
        brand_col = QVBoxLayout()
        brand = QLabel("EcoScribe")
        brand.setObjectName("brand")
        tagline = QLabel("Private, offline transcription")
        tagline.setObjectName("muted")
        brand_col.addWidget(brand)
        brand_col.addWidget(tagline)
        header.addLayout(brand_col)
        header.addStretch()
        layout.addLayout(header)

        title = QLabel("What would you like to transcribe?")
        title.setObjectName("heading")
        layout.addWidget(title)

        modes = QHBoxLayout()
        modes.setSpacing(10)
        self.single_btn = ModeButton("▤", "Single file")
        self.batch_btn = ModeButton("▱", "Folder")
        self.single_btn.setChecked(True)
        self.single_btn.clicked.connect(lambda: self.set_mode("single"))
        self.batch_btn.clicked.connect(lambda: self.set_mode("batch"))
        modes.addWidget(self.single_btn)
        modes.addWidget(self.batch_btn)
        modes.addStretch()
        layout.addLayout(modes)

        self.source_label = QLabel("No file selected")
        self.source_label.setObjectName("selection")
        self.source_label.setWordWrap(True)
        layout.addWidget(self.source_label)

        choose_row = QHBoxLayout()
        self.choose_btn = QPushButton("Choose file")
        self.choose_btn.setObjectName("secondary")
        self.choose_btn.clicked.connect(self.choose_source)
        choose_row.addWidget(self.choose_btn)
        choose_row.addStretch()
        layout.addLayout(choose_row)

        layout.addWidget(self.field_label("Transcription model"))
        self.model_combo = QComboBox()
        self.model_combo.addItems(["base", "tiny", "small", "medium", "large-v3"])
        self.model_combo.setCurrentText("base")
        layout.addWidget(self.model_combo)

        layout.addWidget(self.field_label("Save transcripts to"))
        output_row = QHBoxLayout()
        self.output_label = QLabel(str(self.output_path))
        self.output_label.setObjectName("pathLabel")
        self.output_label.setWordWrap(True)
        output_row.addWidget(self.output_label, 1)
        self.output_btn = QPushButton("Change")
        self.output_btn.setObjectName("secondary")
        self.output_btn.clicked.connect(self.choose_output)
        output_row.addWidget(self.output_btn)
        layout.addLayout(output_row)

        self.transcribe_btn = QPushButton("Start transcription")
        self.transcribe_btn.setObjectName("primary")
        self.transcribe_btn.setMinimumHeight(48)
        self.transcribe_btn.clicked.connect(self.start_transcription)
        layout.addWidget(self.transcribe_btn)

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.hide()
        layout.addWidget(self.progress)

        self.status = QLabel("Your files stay on this device.")
        self.status.setObjectName("muted")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)

        content_layout.addWidget(card, 0, Qt.AlignHCenter)
        content_layout.addStretch(1)

        scroll.setWidget(content)

        footer = QLabel("Runs locally on your computer • No cloud upload")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignCenter)
        outer.addWidget(footer)

        self.apply_style()

    def field_label(self, text):
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        return label

    def apply_style(self):
        self.setStyleSheet("""
        QMainWindow, QWidget { background: #F4F7F6; color: #1E2C29; font-family: 'Segoe UI'; font-size: 10pt; }
        QFrame#mainCard { background: #FFFFFF; border: 1px solid #E5ECE9; border-radius: 20px; }
        QLabel#brand { font-size: 20pt; font-weight: 700; color: #173D34; }
        QLabel#muted { color: #788782; font-size: 9pt; }
        QLabel#heading { font-size: 15pt; font-weight: 600; margin-top: 10px; }
        QLabel#fieldLabel { color: #3B514A; font-weight: 600; margin-top: 5px; }
        QLabel#selection { background: #F1F7F4; border: 1px dashed #B9CEC5; border-radius: 10px; padding: 14px; color: #557068; }
        QLabel#pathLabel { color: #61736D; }
        QLabel#footer { color: #91A09B; font-size: 9pt; padding-top: 12px; }
        QPushButton { border: 0; border-radius: 10px; padding: 10px 16px; font-weight: 600; }
        QPushButton#secondary { background: #EDF3F0; color: #31584C; }
        QPushButton#secondary:hover { background: #E1ECE6; }
        QPushButton#primary { background: #167D68; color: white; font-size: 11pt; }
        QPushButton#primary:hover { background: #116B59; }
        QPushButton:disabled { background: #AABBB4; color: #F5F7F6; }
        QPushButton:checked { background: #E0F1EA; color: #126B56; border: 1px solid #83BBA5; }
        QComboBox { background: #F8FAF9; border: 1px solid #DCE6E1; border-radius: 9px; padding: 11px; }
        QComboBox::drop-down { border: 0; width: 25px; }
        QProgressBar { background: #E9F0EC; border: 0; border-radius: 5px; height: 8px; }
        QProgressBar::chunk { background: #167D68; border-radius: 5px; }
        """)

    def set_mode(self, mode):
        self.mode = mode
        self.single_btn.setChecked(mode == "single")
        self.batch_btn.setChecked(mode == "batch")
        self.source_path = None
        self.source_label.setText("No file selected" if mode == "single" else "No folder selected")
        self.choose_btn.setText("Choose file" if mode == "single" else "Choose folder")
        self.status.setText("Select one media file." if mode == "single" else "Select a folder containing media files.")

    def choose_source(self):
        if self.mode == "single":
            path, _ = QFileDialog.getOpenFileName(
                self, "Select media file", str(Path.home()),
                "Media files (*.mp3 *.wav *.m4a *.mp4 *.mkv *.mov *.webm);;All files (*.*)"
            )
        else:
            path = QFileDialog.getExistingDirectory(self, "Select folder", str(Path.home()))
        if path:
            self.source_path = Path(path)
            self.source_label.setText(str(self.source_path))
            self.status.setText("Ready to transcribe.")

    def choose_output(self):
        path = QFileDialog.getExistingDirectory(self, "Choose output folder", str(self.output_path))
        if path:
            self.output_path = Path(path)
            self.output_label.setText(str(self.output_path))

    def start_transcription(self):
        if not self.source_path:
            QMessageBox.information(self, "Select a source", "Choose a file or folder first.")
            return
        if self.mode == "single" and not self.source_path.is_file():
            QMessageBox.warning(self, "Invalid file", "The selected file no longer exists.")
            return
        if self.mode == "batch" and not self.source_path.is_dir():
            QMessageBox.warning(self, "Invalid folder", "The selected folder no longer exists.")
            return

        self.transcribe_btn.setEnabled(False)
        self.choose_btn.setEnabled(False)
        self.output_btn.setEnabled(False)
        self.model_combo.setEnabled(False)
        self.progress.setRange(0, 0)
        self.progress.show()
        self.status.setText("Preparing local transcription engine…")

        self.worker = TranscriptionWorker(
            self.source_path, self.output_path, self.model_combo.currentText(), self.mode
        )
        self.worker.status_changed.connect(self.status.setText)
        self.worker.progress_changed.connect(self.progress.setValue)
        self.worker.finished_ok.connect(self.on_finished)
        self.worker.failed.connect(self.on_failed)
        self.worker.start()

    def restore_controls(self):
        self.progress.setRange(0, 100)
        self.transcribe_btn.setEnabled(True)
        self.choose_btn.setEnabled(True)
        self.output_btn.setEnabled(True)
        self.model_combo.setEnabled(True)

    def on_finished(self, message):
        self.restore_controls()
        self.status.setText(message)
        self.progress.setValue(100)
        QMessageBox.information(self, "Transcription complete", message)

    def on_failed(self, message):
        self.restore_controls()
        self.status.setText("Transcription failed.")
        QMessageBox.critical(self, "Transcription error", message)

def main():
    from desktop.api_server import ApiServerThread

    api_server = ApiServerThread()
    api_server.start()
    if not api_server.wait_until_ready():
        raise RuntimeError("EcoScribe API could not start on 127.0.0.1:8765")

    app = QApplication(sys.argv)
    app.setApplicationName("EcoScribe")
    window = MainWindow()
    window.show()
    try:
        exit_code = app.exec()
    finally:
        api_server.stop()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
