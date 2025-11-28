from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QProgressBar, QComboBox
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import sys

from downloader import Downloader
from ui.metadata_window import MetadataWindow


# ---- THREAD PARA DESCARGA ----
class DownloadThread(QThread):
    progress_changed = pyqtSignal(int)
    finished = pyqtSignal(str)

    def __init__(self, url, fmt, downloader: Downloader):
        super().__init__()
        self.url = url
        self.fmt = fmt
        self.downloader = downloader

    def run(self):
        for p in self.downloader.download_with_progress(self.url, self.fmt):
            self.progress_changed.emit(p)
        self.finished.emit("DESCARGA COMPLETADA")


# ---- VENTANA PRINCIPAL ----
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.downloader = Downloader()

        self.setWindowTitle("mp3 dk")
        self.setFixedSize(400, 600)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # TÍTULO PRINCIPAL
        self.title_label = QLabel("MP3 DK DOWNLOADER")
        self.title_label.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            margin-bottom: 10px;
        """)
        layout.addWidget(self.title_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # CAMPO DE URL
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Pega la URL de YouTube...")
        self.url_input.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.url_input)

        # BOTÓN BUSCAR INFORMACIÓN
        self.search_btn = QPushButton("Buscar información")
        self.search_btn.setStyleSheet("padding: 10px; font-size: 14px;")
        self.search_btn.clicked.connect(self.load_info)
        layout.addWidget(self.search_btn)

        # MINIATURA
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(300, 170)
        self.thumbnail_label.setStyleSheet("""
            background: #DDD;
            border-radius: 12px;
        """)
        self.thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.thumbnail_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # INFO EXTRAÍDA
        self.title_info = QLabel("Título: ---")
        self.artist_info = QLabel("Artista: ---")
        self.duration_info = QLabel("Duración: ---")

        info_labels = [self.title_info, self.artist_info, self.duration_info]
        for lbl in info_labels:
            lbl.setStyleSheet("font-size: 14px; margin-top: 4px;")

        layout.addWidget(self.title_info)
        layout.addWidget(self.artist_info)
        layout.addWidget(self.duration_info)


        # COMBOBOX FORMATO
        self.format_label = QLabel("Formato de descarga")
        self.format_combo = QComboBox()
        self.format_combo.addItems(["mp3", "m4a", "wav", "flac"])
        self.format_combo.setStyleSheet("padding: 6px; font-size: 14px;")
        layout.addWidget(self.format_label)
        layout.addWidget(self.format_combo)
        self.format_label.setStyleSheet("margin-top: 20px")

        # BOTÓN EDITAR METADATOS
        self.edit_btn = QPushButton("Editar Metadatos")
        self.edit_btn.setEnabled(False)
        self.edit_btn.setStyleSheet("padding: 10px; font-size: 14px;")
        self.edit_btn.clicked.connect(self.open_metadata_editor)
        layout.addWidget(self.edit_btn)

        # BOTÓN DESCARGAR
        self.download_btn = QPushButton("Descargar")
        self.download_btn.setEnabled(False)
        self.download_btn.clicked.connect(self.start_download)
        self.download_btn.setStyleSheet("padding: 10px; font-size: 14px;")
        layout.addWidget(self.download_btn)

        # BARRA DE PROGRESO
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.setLayout(layout)

        # Variables para guardar data
        self.current_title = None
        self.current_format = None

    # ---- CARGAR INFORMACIÓN ----
    def load_info(self):
        url = self.url_input.text()
        if not url:
            return

        info = self.downloader.get_info(url)

        # Imagen miniatura
        pix = QPixmap()
        pix.loadFromData(info["thumbnail_data"])
        self.thumbnail_label.setPixmap(
            pix.scaled(300, 170, Qt.AspectRatioMode.KeepAspectRatio)
        )

        # Datos
        self.current_title = info["title"]
        self.title_info.setText(f"Título: {info['title']}")
        self.artist_info.setText(f"Artista: {info['artist']}")
        self.duration_info.setText(f"Duración: {info['duration']}")

        # Activar botones
        self.download_btn.setEnabled(True)
        self.edit_btn.setEnabled(False)  # Se activa después de descargar

    # ---- DESCARGA ----
    def start_download(self):
        url = self.url_input.text()
        fmt = self.format_combo.currentText()
        self.current_format = fmt

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        self.thread = DownloadThread(url, fmt, self.downloader)
        self.thread.progress_changed.connect(self.progress_bar.setValue)
        self.thread.finished.connect(self.download_complete)
        self.thread.start()

    # ---- CUANDO TERMINA LA DESCARGA ----
    def download_complete(self, msg):
        print(msg)
        self.edit_btn.setEnabled(True)

    # ---- ABRIR EDITOR DE METADATOS ----
    def open_metadata_editor(self):
        if not self.current_title:
            return

        filepath = f"downloads/{self.current_title}.{self.current_format}".replace(":", "")
        editor = MetadataWindow(filepath)
        editor.exec()


# ---- INICIO DE APP ----
def start_app():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
