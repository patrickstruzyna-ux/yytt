import os
import subprocess
import re
import sys
import shutil
import yt_dlp
import numpy as np

#Globale Vars
# Angepasst für Windows-Pfade
yt_dir = 'C:\\mnt\\windows_share\\yytt\\YT\\'
tmp_dir = 'C:\\mnt\\windows_share\\yytt\\tmp\\'

# Erstelle die Verzeichnisse, falls sie nicht existieren
os.makedirs(yt_dir, exist_ok=True)
os.makedirs(tmp_dir, exist_ok=True)

def convert_filename(filename):
  match = re.search(r'(\d{3})\.mp4$', filename)
  if match: 
    minutes = int(match.group(1))
    hours = minutes // 60
    minutes = minutes % 60
    new_name = re.sub(r'\d{3}\.mp4$', f'{hours:02d}{minutes:02d}.mp4', filename)
    return new_name
  else:
    return filename

def move2():
    #Für alle *.mp4 die ytid im dateinamen rename 2 yt-id.mp4
	# Pfad zur Datei
	directory = yt_dir
    
	# Alle Dateien im Verzeichnis auflisten
	files = os.listdir(directory)
    
	#beliebig langer YT-title[yt-id].mp4 in yt-id.mp4 ändern
	for file in files:
		if file.endswith('.mp4'):
			yt_id = extract_yt_id(file)
			if yt_id:
				# Neuer Dateiname mit der extrahierten YT-ID
				new_filename = yt_id + '.mp4'
				os.rename(os.path.join(directory, file), os.path.join(directory, new_filename))
				print(f'Datei {file} erfolgreich umbenannt zu {new_filename}')
                
	base_path = yt_dir   # Pfad zum Ordner mit den .mp4-Dateien
	files = os.listdir(base_path)   	# Liste der Dateien im Ordner
    
	# verschieben von mp4 datei
	for file in files:
		if file.endswith('.mp4'):
			# Extrahieren des Dateinamens ohne Dateiendung
			file_name = os.path.splitext(file)[0]
            
			# Pfad zum Zielordner erstellen
			target_folder = os.path.join(base_path, file_name)
			
			# Prüfen ob der Zielordner bereits existiert, falls nicht, erstellen
			if not os.path.exists(target_folder):
				os.makedirs(target_folder)
			# Verschieben der Datei in den zugehörigen Ordner
			shutil.move(os.path.join(base_path, file), os.path.join(target_folder, file))
			print("Dateien wurden erfolgreich verschoben und umbenannt.")

def mp3down(youtube_id):
	#ist jetzt eine mp4 down
	input_string = youtube_id
	url = 'https://www.youtube.com/watch?v='
	url += input_string
	
	ydl_opts = {
		'format': "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4] / bv*[height<=720]+ba/b",
		#'format': "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4] / bv*+ba/b",
		'outtmpl': os.path.join(yt_dir, '%(id)s.%(ext)s')
	}
    
	with yt_dlp.YoutubeDL(ydl_opts) as ydl:
		ydl.download([url])

def move():
    # Definiere den Pfad zum Ordner mit den .bat Dateien
    ordner_pfad = tmp_dir
    ordner_pfad2 = yt_dir 
    
    # Liste alle Dateien im Ordner auf
    dateien = os.listdir(ordner_pfad) 
    
    # Iteriere über alle Dateien
    for datei in dateien:
        if datei.endswith(".bat"):
            # Erstelle einen neuen Ordner mit dem Dateinamen ohne Endung
            ordner_name = os.path.splitext(datei)[0]
            neuer_ordner_pfad = os.path.join(ordner_pfad2, ordner_name)
            os.makedirs(neuer_ordner_pfad, exist_ok=True)
            
            # Verschiebe die Datei in den neuen Ordner
            datei_pfad = os.path.join(ordner_pfad, datei)
            neuer_datei_pfad = os.path.join(neuer_ordner_pfad, datei)
            shutil.move(datei_pfad, neuer_datei_pfad)
    
    print("Alle .bat Dateien wurden in separate Ordner verschoben.")

def test(youtube_id):
	new_ohne = youtube_id
	mp3_mit = new_ohne + '.mp4'
	new_mit = new_ohne + '.vtt'
	new_bat = new_ohne + '.bat'
    
	if not os.path.isfile(new_mit):
		print(f"[Warnung] Keine Untertiteldatei für {youtube_id} gefunden. Video wird übersprungen.")
		return
    
	pattern = r"(\d{2}:\d{2}:\d{2}\.\d{3} -->)"
	pattern2 = r"\s+$"
	pattern3 = r"(^.*$)"
	pattern4 = r"^(.{95})" 
	prefix = f"ffmpeg -hide_banner -loglevel error -n -i {mp3_mit} -ss "
	suffix = ".mp4"
	suffix = '{}"'.format(".mp4")
	
	#Remove first line
	with open(new_mit, 'r', encoding='utf-8') as file:
		lines = file.readlines()
        
	with open(new_mit, 'w', encoding='utf-8') as file:
		for line in lines[1:]:
			file.write(line)
	
	# 00: 00: if 24 länge und ziffer
	with open(new_mit, 'r', encoding='utf-8') as file:
		lines = file.readlines()
	new_lines = []
    
	for line in lines:
		if line[0].isdigit() and len(line) == 24:
			new_line = line[:0] + '00:' + line[0:14] + '00:' + line[14:]
			new_lines.append(new_line)
		else:
			new_lines.append(line)
	
	with open(new_mit, 'w', encoding='utf-8') as output_file:
		output_file.writelines(new_lines)
	
	# 00: if 27 länge und ziffer
	with open(new_mit, 'r', encoding='utf-8') as file:
		lines = file.readlines()
	
	new_lines = []
    
	for line in lines:
		if line[0].isdigit() and len(line) == 27:
			new_line = line[:0] + '00:' + line[0:]
			new_lines.append(new_line)
		else:
			new_lines.append(line)
	
	with open(new_mit, 'w', encoding='utf-8') as output_file:
		output_file.writelines(new_lines)
	
	
	with open(new_mit, 'r', encoding='utf-8') as file:
				text = file.read()
	
				new_textx = text.replace('&nbsp;', ' ')
	
				# Setzen von Semikolon
				new_text = re.sub(pattern, r";\1", new_textx)
	
				# Entfernen von : die nicht zwischen ziffern stehen
				new1_text = re.sub(r'(?<!\d):(?!\d)', '', new_text)
	
				# Ersetzen von \d\s- durch Leerzeichen
				new2_text = re.sub(r'\d\s-', ' ', new1_text)
	
				# Ersetzen von Kommas durch Punkte
				#new3_text = new2_text.replace(',', '.')
	
				# Ersetzen von größer als Symbolen durch "to"
				new4_text = new2_text.replace('>', 'to')
	
				# Entfernen von letzter dreistelliger ziffer
				new5_text = re.sub(r'\d(?=\n)', '', new4_text)
	
				# Entfernen von satzzeichen die umwichtig sind
				new6_text = re.sub(r'(?<=[a-zA-Z])[.,\/#!$%^&*:{}=\-_`~()]+', '', new5_text)
				
				#ersetzen von .. durch .
				new67_text = new6_text.replace('..', '.')
	
				# Entfernen von satzzeichen2
				new7_text = re.sub(r'[()"!\\?]+', '', new67_text)
	
				# Entfernen von CR 
				new8_text = re.sub(r'\n', ' ', new7_text)
	
				# Ersetzen von ; \n
				new9_text = new8_text.replace(';', '\n')
	
				# Entfernen von leerzeichen @the end
				new10_text = re.sub(pattern2, "", new9_text, flags=re.M)
				#new10_text = re.sub(r'/\s{2,}/', ' ', new9_text)
	
				# Pre and sufix
				new11_text = re.sub(pattern3, prefix + r"\1" + suffix, new10_text, flags=re.M)
	
				# an stelle XX jeder zeile " einfügen
				new12_text = re.sub(pattern4, r'\g<1>"', new11_text, flags=re.M)
	
	with open(new_bat, 'w', encoding='utf-8') as file:
		file.write(new12_text)
		print(f'Die Datei wurde erfolgreich bearbeitet und als "{new_bat}" gespeichert.')
        
	with open(new_bat, 'r', encoding='utf-8') as f:
		zeilen = f.readlines()
	texte = {}
    
	for nr, zeile in enumerate(zeilen):
		match = re.search(r'"(.*?).mp4"', zeile)
		if match:
			text = match.group(1)
			if text in texte:
				count = texte[text]
				zeile = zeile.replace(text, f"{text}_{count:02d}")
				texte[text] += 1
			else:
				texte[text] = 1
		zeilen[nr] = zeile
	with open(new_bat, 'w', encoding='utf-8') as f:
		f.writelines(zeilen)

	#Erste zeile entfernen wenn kein inhalt da war.	
	with open(new_bat, 'r', encoding='utf-8') as file:
		lines = file.readlines()
	
	new_lines = []
	for line in lines:
		if len(line) == 73:
			with open(new_bat, 'w', encoding='utf-8') as file:
				file.writelines(lines[1:])
		else:
			new_lines.append(line)

# Funktion zum Extrahieren der 11-stelligen YT-ID aus dem Dateinamen
def extract_yt_id(filename):
    match = re.search(r'\[(.*?)\]', filename)
    if match:
        return match.group(1)
    return None

def process_subs(youtube_id):
  directory = tmp_dir
  files = os.listdir(directory)

  for file in files:
    if file.endswith('.vtt'):
      yt_id = extract_yt_id(file)
      if yt_id:
        new_filename = yt_id + '.vtt'
        os.rename(os.path.join(directory, file), os.path.join(directory, new_filename))
        print(f'Datei {file} erfolgreich umbenannt zu {new_filename}')

  test(youtube_id)
  move()
  mp3down(youtube_id)
  move2()

def download_subs(youtube_id):
  yt_url = "https://www.youtube.com/watch?v=" + youtube_id
  command = [
    "yt-dlp",
    "--skip-download",
    "--write-auto-subs",
    "--write-subs",
    "--sub-lang", "de",
    "--sub-format", "ttml",
    "--convert-subs", "vtt",
    yt_url
    ]
  subprocess.call(command)
  print('Deutscher Untertitel gespeichert.')
  process_subs(youtube_id)

# Verwende eine Beispiel-Youtube-ID für den Test
youtube_id = "dQw4w9WgXcQ"  # Beispiel-ID (Rick Astley - Never Gonna Give You Up)
print(f'Verarbeite Youtube-ID: {youtube_id}')

try:
    download_subs(youtube_id)
    print("Verarbeitung abgeschlossen!")
except Exception as e:
    print(f"Fehler bei der Verarbeitung: {e}")