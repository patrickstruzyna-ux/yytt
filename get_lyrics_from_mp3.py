import os
import asyncio
from shazamio import Shazam
import lyricsgenius

# Genius API Token erforderlich (kostenlos zu erstellen auf https://genius.com/api-clients)
genius = lyricsgenius.Genius("F9XfAqbFIWElICuKYADLklySoKfvvxa43d4ms0Dz98TZk89f26BElq0xNWOTcqYe")


async def get_lyrics_from_mp3(mp3_file):
    mp3_file_content = open(mp3_file, 'rb').read()
    shazam = Shazam()
    recognize_generator = await shazam.recognize(mp3_file_content)

    for response in recognize_generator:
        if 'track' in response and 'release' in response['track']:
            song_title = response['track']['share']['subject']
            artist_name = response['track']['share']['subtitle']
            break
    else:
        print("Konnte Titel und Künstler nicht erkennen.")
        return

    try:
        song = genius.search_song(song_title, artist_name)
        lyrics = song.lyrics
        lyrics_file = f"{song_title} - {artist_name}.txt"
        with open(lyrics_file, "w", encoding="utf-8") as f:
            f.write(lyrics)
        print(f"Lyrics wurden in '{lyrics_file}' gespeichert.")
    except Exception as e:
        print(f"Fehler beim Herunterladen der Lyrics: {e}")

async def main():
    await get_lyrics_from_mp3("uml.mp3")

if __name__ == "__main__":
    asyncio.run(main())