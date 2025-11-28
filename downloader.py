import yt_dlp
import requests
import os
from pathlib import Path
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.wave import WAVE


class Downloader:

    def __init__(self):
        self.output_folder = Path("downloads")
        self.output_folder.mkdir(exist_ok=True)

    # ---------------------------------------------------------
    #   OBTENER INFORMACIÓN DEL VIDEO
    # ---------------------------------------------------------
    def get_info(self, url: str):
        ydl_opts = {"quiet": True, "skip_download": True}

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title", "Desconocido")
        artist = info.get("uploader", "Desconocido")
        duration_seconds = info.get("duration", 0)
        thumbnail_url = info.get("thumbnail", "")

        # Descargar la miniatura
        thumb_bytes = b""
        try:
            thumb_bytes = requests.get(thumbnail_url).content
        except:
            pass

        # Convertir duración a mm:ss
        minutes = duration_seconds // 60
        seconds = duration_seconds % 60
        duration_str = f"{minutes}:{seconds:02d}"

        return {
            "title": title,
            "artist": artist,
            "duration": duration_str,
            "duration_seconds": duration_seconds,
            "thumbnail_data": thumb_bytes
        }

    # ---------------------------------------------------------
    #   GENERADOR DE PROGRESO
    # ---------------------------------------------------------
    def download_with_progress(self, url: str, audio_format="mp3"):
        """
        Generator que yielda porcentajes de progreso.
        """

        outtmpl = str(self.output_folder / f"%(title)s.%(ext)s")

        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "quiet": True,

            # Capturar progreso
            "progress_hooks": [lambda d: None]
        }

        progress_data = {"percent": 0}

        def progress_hook(d):
            if d["status"] == "downloading":
                if d.get("_percent_str"):
                    percent_str = d["_percent_str"].replace("%", "").strip()
                    try:
                        progress_data["percent"] = int(float(percent_str))
                    except:
                        pass

        ydl_opts["progress_hooks"] = [progress_hook]

        # Descargar audio
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        # Yield progreso hasta el 100%
        for i in range(progress_data["percent"], 100):
            yield i
        yield 100

        # Convertir al formato deseado con ffmpeg
        final_path = self.convert_audio(file_path, audio_format)

        yield 100

        return final_path

    # ---------------------------------------------------------
    #   CONVERTIR AUDIO A FORMATO final (mp3, wav, flac, aac)
    # ---------------------------------------------------------
    def convert_audio(self, src_path: str, target_format: str):

        new_path = Path(src_path).with_suffix(f".{target_format}")

        # Usamos ffmpeg a través de yt-dlp (automático)
        os.system(f'ffmpeg -y -i "{src_path}" "{new_path}"')

        # Eliminar archivo original .webm/.m4a
        try:
            os.remove(src_path)
        except:
            pass

        return str(new_path)

