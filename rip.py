import os
import mariadb

# Verbindung zur DB
mydb = mariadb.connect(
  host="localhost",
  user="root",
  password="poplpopl",
  database="mysql"
)

# Tabelle leeren
mycursor = mydb.cursor()
mycursor.execute("DELETE FROM videos")

# Ordner mit MP4 Dateien
root_folder = "/var/www/html/videos/yt/"

# Maximale Länge für die Spalte 'path'
max_path_length = 255  # Anpassen, falls erforderlich

# Alle Dateien im Ordner und Unterordnern iterieren
for root, dirs, files in os.walk(root_folder):
    for filename in files:
        # Nur MP4 Dateien
        if filename.endswith(".mp4"):
            # Dateiname ohne Endung
            name = os.path.splitext(filename)[0]

            # Voller Dateipfad
            path = os.path.join(root, filename)

            # Überprüfen, ob der Dateipfad zu lang ist
            if len(path) > max_path_length:
                print(f"Dateipfad zu lang: {path}")
                continue  # Überspringen und mit nächster Datei fortfahren

            print(path)

            # SQL Query vorbereiten
            sql = "INSERT INTO videos (name, path) VALUES (%s, %s)"
            values = (name, path)

            # Query ausführen
            mycursor = mydb.cursor()
            mycursor.execute(sql, values)

            # Änderungen committen
            mydb.commit()

print("Import abgeschlossen")