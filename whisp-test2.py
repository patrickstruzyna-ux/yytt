import sys
import math
import subprocess
import os
import string
import whisper_timestamped as whisper


def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)
        

def convert_audio(input_file, output_file):
    """
    Konvertiert die Audiodatei in ein für Whisper kompatibles Format (WAV, 16kHz, mono).
    """
    cmd = f"ffmpeg -hide_banner -loglevel error -y -i '{input_file}' -ar 16000 -ac 1 -c:a pcm_s16le '{output_file}'"
    subprocess.run(cmd, shell=True, check=True)

def rip_inwords(datei, yt_id):
    # Liste mit allen zu entfernenden Zeichen
    punctuations = string.punctuation + '«»“”'
    
    # Konvertiere die Audiodatei in ein kompatibles Format
    converted_audio = os.path.splitext(datei)[0] + '.wav'
    convert_audio(datei, converted_audio)
    
    audio = whisper.load_audio(converted_audio)
    model = whisper.load_model("tiny", device="cpu")
    result = whisper.transcribe(model, audio, language="de")
    word_timestamps = []
    #print (result)
    for segment in result['segments']:
      for word in segment['words']:
        if 0.8 <= word['confidence'] <= 1.0:
          #print("Confidence ist hoch genug") 
          # weitere Anweisungen hier
          text = word['text']
          start = word['start']
          end = word['end']
          word_timestamps.append([text, start, end])
    for word in word_timestamps:
      text = word[0]
      start = word[1]
      end = word[2]
      no_punct = ""
      for char in text:
          if char not in punctuations:
            no_punct = no_punct + char
      text = no_punct
      datadir = "/home/pipi/WOERTER/" + yt_id + "/" + text
      ensure_dir(datadir)
      
      var1 = len( os.listdir( datadir ) )
      newdatname = text + str(var1)
      start_min = math.floor(start / 60)
      start_sec = start % 60
      end_min = math.floor(end / 60) 
      end_sec = end % 60
    
      start_time = f"00:{start_min:02.0f}:{start_sec:05.2f}"
      end_time = f"00:{end_min:02.0f}:{end_sec:05.02f}"
    
      ffmpeg_command = f"ffmpeg -hide_banner -loglevel error -n -i \"{datei}\" -ss {start_time} -to {end_time} \"{datadir}/{newdatname}.mp4\""
      #print(ffmpeg_command)
      subprocess.run(ffmpeg_command, shell=True)

root_folder = '/home/pipi/YT/'
min_size = 10 * 1024 # 10 KB
for root, dirs, files in os.walk(root_folder):
    for file in files:
        if file.endswith('.mp4'):
            filename = os.path.basename(file)
            dir_name = os.path.basename(root)
            
            if dir_name not in filename:
                
                file_path = os.path.join(root, file)
                size = os.path.getsize(file_path)
                if size > min_size:
                    print(file_path)
                    rip_inwords(file_path, dir_name)
                else:
                    print("Datei zu klein!")