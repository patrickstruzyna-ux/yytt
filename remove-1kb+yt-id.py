import os
import re
import sys

# Maximale Dateigröße in Bytes (1 KB = 1024 Bytes)
max_size = 1024

# Regulärer Ausdruck zur Erkennung von YouTube-IDs im Dateinamen
yt_id_pattern = r'^[a-zA-Z0-9_-]{11}.*\.mp4$'

# Funktion zum rekursiven Löschen von kleinen MP4-Dateien
def delete_small_mp4_files(directory):
    for root, dirs, files in os.walk(directory):
        for filename in files:
            if filename.endswith('.mp4'):
                file_path = os.path.join(root, filename)
                file_size = os.path.getsize(file_path)
                if file_size < max_size:
                    try:
                        os.remove(file_path)
                        print(f"Gelöscht: {file_path} ({file_size} Bytes)")
                    except Exception as e:
                        print(f"Fehler beim Löschen von {file_path}: {e}")

# Funktion zum Löschen von MP4-Dateien mit YouTube-ID im Dateinamen
def delete_mp4_files_with_yt_id(directory):
    for root, dirs, files in os.walk(directory):
        for filename in files:
            if re.match(yt_id_pattern, filename):
                file_path = os.path.join(root, filename)
                try:
                    os.remove(file_path)
                    print(f"Gelöscht: {file_path} (YouTube-ID im Dateinamen)")
                except Exception as e:
                    print(f"Fehler beim Löschen von {file_path}: {e}")

# Hauptfunktion
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Bitte geben Sie einen Pfad an.")
        sys.exit(1)

    main_dir = sys.argv[1]
    delete_small_mp4_files(main_dir)
    delete_mp4_files_with_yt_id(main_dir)
    print("Vorgang abgeschlossen.")