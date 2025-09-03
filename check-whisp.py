import sys
import math
import subprocess
import os
import string
import whisper_timestamped as whisper

def convert_audio(input_file, output_file):
    #Konvertiert die Audiodatei in ein für Whisper kompatibles Format (WAV, 16kHz, mono).
    cmd = f"ffmpeg -hide_banner -loglevel error -y -i '{input_file}' -ar 16000 -ac 1 -c:a pcm_s16le '{output_file}'"
    subprocess.run(cmd, shell=True, check=True)

def rip_inwords(datei):
    # Liste mit allen zu entfernenden Zeichen
    punctuations = string.punctuation + '«»“”'  
    audio = whisper.load_audio(datei)
    model = whisper.load_model("small")
    #model.download_languages("de")
    #model = whisper.load_model("tiny", device="cpu")
    #model = whisper.load_model("base.de", device="cpu")
    result = model.transcribe(audio, language="de", task="transcribe", fp16=False)
    #result = whisper.transcribe(model, audio, language="de", task="transcribe", condition_on_previous_text=True, fp16=False)
    #result = whisper.transcribe(model, audio, language="de")

    dateiname, erweiterung = os.path.splitext(os.path.basename(datei))
    
    # Entferne Interpunktion aus dem gesamten Text
    full_text = result['text']
    no_punct_text = ''.join(char for char in full_text if char not in punctuations)

    if no_punct_text:
        print(f"Original  Text: {dateiname}")
        print(f"Erkannter Text: {no_punct_text}")
        directory, filename = os.path.split(datei)
        base, ext = os.path.splitext(filename)

        # Konstruiere den neuen Dateinamen
        new_filename = no_punct_text + ext

        # Konstruiere den alten und neuen Dateipfad
        old_path = os.path.join(directory, filename)
        new_path = os.path.join(directory, new_filename)

        # Benenne die Datei um
        #os.rename(old_path, new_path)
        #print(f"Datei umbenannt: {old_path} -> {new_path}")
    else:
        print("Kein Text erkannt.")

root_folder = '/home/pipi/YT/oll/'
min_size = 10 * 1024 # 10 KB
for root, dirs, files in os.walk(root_folder):
    for file in files:
        if file.endswith('.mp4'):
            file_path = os.path.join(root, file)
            dir_name = os.path.basename(root)
            size = os.path.getsize(file_path)
            if size > min_size:
                #print(file_path)
                rip_inwords(file_path)
            else:
                print(f"Datei {file_path} zu klein!")