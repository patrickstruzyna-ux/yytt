import os
import subprocess

def run_split_video_script(directory):
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".mp4"):
                file_path = os.path.join(root, file)
                print(f"Verarbeite Datei: {file_path}")
                subprocess.run(["python", "split_via_video.py", file_path])

# Beispielaufruf
run_split_video_script("/home/pipi/tmp/-nEZ8Fp0DiI")