import whisper
import os
import re
import subprocess

def get_unique_filename(base_filename, directory):
    counter = 1
    filename, extension = os.path.splitext(base_filename)
    unique_filename = filename + extension
    print("1:", unique_filename)

    while os.path.exists(unique_filename):
        filename, _ = os.path.splitext(base_filename)
        unique_filename = f"{filename}_{counter}{extension}"
        counter += 1
        print(unique_filename)  # Ausgabe


    return unique_filename

def split_audio_by_words(audio_file, lyrics_file):
    # Laden des Whisper-Modells (genaueres Modell)
    model = whisper.load_model("small", device="cpu")  # Verwenden Sie "cpu" für CPU-Ausführung

    # Laden der Audiodatei
    audio = whisper.load_audio(audio_file)

    # Laden der Lyrics aus der Textdatei
    with open(lyrics_file, "r") as f:
        lyrics = f.read()

    # Transkription mit Zeitstempeln und Lyrics
    result = model.transcribe(audio, task="transcribe", condition_on_previous_text=True, initial_prompt=lyrics, word_timestamps=True, language="de")
    print(result)  # Ausgabe der Transkriptionsergebnisse

    # Erstellen des Ausgabeverzeichnisses
    output_dir = "word_audio_files"
    os.makedirs(output_dir, exist_ok=True)

    # Extrahieren der Wort-Audiodateien
    for segment in result["segments"]:
        for word in segment["words"]:
            start = word["start"]
            end = word["end"]
            word_text = word["word"].strip()
            print(f"Wort: {word_text}, Start: {start}, Ende: {end}")  # Ausgabe der Wort-Zeitstempel

            # Extrahieren des Wort-Audiosegments mit ffmpeg
            start_time = f"{int(start // 60):02d}:{int(start % 60):02d}.{int(start * 1000) % 1000:03d}"
            end_time = f"{int(end // 60):02d}:{int(end % 60):02d}.{int(end * 1000) % 1000:03d}"
            base_word_filename = os.path.join(output_dir, f"{word_text}.wav")
            word_filename = get_unique_filename(base_word_filename, output_dir)

            # Ermitteln der Audiocodec-Informationen der Eingabedatei
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "default=nokey=1:noprint_wrappers=1", audio_file], capture_output=True, text=True)
            input_codec = probe.stdout.strip()

            subprocess.run(["ffmpeg", "-ss", start_time, "-to", end_time, "-i", audio_file, "-c:a", input_codec, word_filename])

    print(f"Wort-Audiodateien wurden im Verzeichnis '{output_dir}' gespeichert.")

# Beispielaufruf
split_audio_by_words("unn.mp4", "lyrics.txt")
