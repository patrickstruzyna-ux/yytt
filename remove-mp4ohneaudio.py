import os
import subprocess

def has_audio_stream(file_path):
    """
    Überprüft, ob eine Videodatei einen Audio-Stream enthält.
    """
    cmd = f"ffprobe -v error -select_streams a -show_entries stream=codec_name -of default=nw=1 '{file_path}'"
    result = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output = result.stdout.decode().strip()
    if output == '':
        return False
    else:
        return True

def delete_files_without_audio(directory):
    """
    Löscht alle MP4-Dateien ohne Audio-Stream in einem bestimmten Verzeichnis.
    """
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.mp4'):
                file_path = os.path.join(root, file)
                if not has_audio_stream(file_path):
                    print(f"Lösche Datei ohne Audio-Stream: {file_path}")
                    os.remove(file_path)

# Beispielaufruf
delete_files_without_audio('/var/www/html/videos/')
