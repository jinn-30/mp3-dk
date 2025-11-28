from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3, APIC

class MetadataEditor:

    def edit_metadata(self, filepath, title=None, artist=None, album=None, genre=None, year=None, cover_path=None):

        audio = EasyID3(filepath)

        if title:
            audio["title"] = title
        if artist:
            audio["artist"] = artist
        if album:
            audio["album"] = album
        if genre:
            audio["genre"] = genre
        if year:
            audio["date"] = year

        audio.save()

        # Añadir carátula si se envía
        if cover_path:
            audio2 = ID3(filepath)
            with open(cover_path, "rb") as f:
                audio2["APIC"] = APIC(
                    encoding=3,
                    mime="image/jpeg",
                    type=3,
                    desc="Cover",
                    data=f.read(),
                )
            audio2.save()
