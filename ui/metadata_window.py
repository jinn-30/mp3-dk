from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton
)
from PyQt6.QtCore import Qt
import mutagen

class MetadataWindow(QDialog):
    def __init__(self, filepath):
        super().__init__()
        self.setWindowTitle("Editar Metadatos")
        self.filepath = filepath

        self.setFixedSize(350, 300)

        layout = QVBoxLayout()

        self.title_edit = QLineEdit()
        self.artist_edit = QLineEdit()
        self.album_edit = QLineEdit()
        self.year_edit = QLineEdit()
        self.genre_edit = QLineEdit()

        layout.addWidget(QLabel("Título"))
        layout.addWidget(self.title_edit)

        layout.addWidget(QLabel("Artista"))
        layout.addWidget(self.artist_edit)

        layout.addWidget(QLabel("Álbum"))
        layout.addWidget(self.album_edit)

        layout.addWidget(QLabel("Año"))
        layout.addWidget(self.year_edit)

        layout.addWidget(QLabel("Género"))
        layout.addWidget(self.genre_edit)

        save_btn = QPushButton("Guardar")
        save_btn.clicked.connect(self.save_metadata)
        layout.addWidget(save_btn)

        self.setLayout(layout)

        self.load_metadata()

    def load_metadata(self):
        audio = mutagen.File(self.filepath, easy=True)
        if not audio:
            return

        self.title_edit.setText(audio.get("title", [""])[0])
        self.artist_edit.setText(audio.get("artist", [""])[0])
        self.album_edit.setText(audio.get("album", [""])[0])
        self.year_edit.setText(audio.get("date", [""])[0])
        self.genre_edit.setText(audio.get("genre", [""])[0])

    def save_metadata(self):
        from mutagen.id3 import ID3, TIT2, TPE1, TALB, TCON, TDRC
    
        try:
            audio = ID3(self.file_path)
        except:
        # Si no tiene ID3 tags, crearlos
            audio = ID3()

        title = self.title_edit.text()
        artist = self.artist_edit.text()
        album = self.album_edit.text()
        genre = self.genre_edit.text()
        year = self.year_edit.text()

        # Escribir frames ID3 correctamente
        audio["TIT2"] = TIT2(encoding=3, text=title)
        audio["TPE1"] = TPE1(encoding=3, text=artist)
        audio["TALB"] = TALB(encoding=3, text=album)
        audio["TCON"] = TCON(encoding=3, text=genre)
        if year:
            audio["TDRC"] = TDRC(encoding=3, text=year)

        audio.save(self.filepath)

        self.close()
