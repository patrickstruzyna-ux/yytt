import whisper
import os
import re
import sys
import subprocess

def get_unique_filename(base_filename, directory):
    counter = 1
    filename, extension = os.path.splitext(base_filename)
    unique_filename = filename + extension

    while os.path.exists(os.path.join(directory, unique_filename)):
        unique_filename = f"{filename}_{counter}{extension}"
        counter += 1

    return unique_filename

def split_media_by_words(media_file):
    # Laden des Whisper-Modells
    model = whisper.load_model("small", device="cpu")

    # Extrahieren der Audiodaten aus der Mediendatei
    audio_file = os.path.splitext(media_file)[0] + ".wav"
    subprocess.run(["ffmpeg", "-i", media_file, "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", audio_file])

    # Laden der Audiodatei
    audio = whisper.load_audio(audio_file)

    # Transkription mit Zeitstempeln
    result = model.transcribe(audio, task="transcribe", word_timestamps=True, language="de")
    print(result)  # Ausgabe der Transkriptionsergebnisse

    # Erstellen des Ausgabeverzeichnisses
    output_dir = "word_media_files"
    os.makedirs(output_dir, exist_ok=True)

    # Extrahieren der Wort-Mediendateien
    for segment in result["segments"]:
        for word in segment["words"]:
            start = word["start"]
            end = word["end"]
            word_text = word["word"].strip()
            print(f"Wort: {word_text}, Start: {start}, Ende: {end}")  # Ausgabe der Wort-Zeitstempel

            # Extrahieren des Wort-Mediensegments mit ffmpeg
            start_time = f"{int(start // 60):02d}:{int(start % 60):02d}.{int(start * 1000) % 1000:03d}"
            end_time = f"{int(end // 60):02d}:{int(end % 60):02d}.{int(end * 1000) % 1000:03d}"
            base_word_filename = os.path.join(output_dir, f"{word_text}{os.path.splitext(media_file)[1]}")
            word_filename = get_unique_filename(base_word_filename, output_dir)

            subprocess.run(["ffmpeg", "-ss", start_time, "-to", end_time, "-i", media_file, "-c", "copy", word_filename])

    print(f"Wort-Mediendateien wurden im Verzeichnis '{output_dir}' gespeichert.")

    # Löschen der temporären Audiodatei
    os.remove(audio_file)


    if len(sys.argv) < 2:
        print("Bitte Datei angeben")
        sys.exit(1)
path = sys.argv[1]
# Beispielaufruf für eine einzelne Mediendatei
split_media_by_words(path)
