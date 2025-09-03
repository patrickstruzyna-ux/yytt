from googleapiclient.discovery import build
import os
import subprocess

# API-Schlüssel für die YouTube Data API
API_KEY = 'AIzaSyAjgbpwtrBlzNC7gvqIeurJ8PCwCLdiMPI'

# YouTube Data API-Client erstellen
youtube = build('youtube', 'v3', developerKey=API_KEY)

# Suchparameter
query = 'vier feinde'
language = 'de'
duration = 'short'  # Videos kürzer als 4 Minuten

# Ausgabedatei
output_file = 'video_ids.txt'

try:
    # Suchbegriff und Parameter für die API-Anfrage
    request = youtube.search().list(
        q=query,
        type='video',
        videoDefinition='high',
        videoDuration=duration,
        videoEmbeddable='true',
        relevanceLanguage=language,
        maxResults=10,
        part='id',  # Hinzugefügt
        fields='items(id(videoId))'
    )

    # Ergebnisse abrufen
    response = request.execute()

    # Video-IDs in die Datei schreiben
    with open(output_file, 'w', encoding='utf-8') as file:
        for item in response['items']:
            video_id = item['id']['videoId']
            file.write("https://www.youtube.com/watch?v=" + video_id + '\n')

    print(f'Video-IDs wurden in die Datei "{output_file}" geschrieben.')


except Exception as e:
    print(f'Fehler: {e}')


subprocess.run(["python3", "/home/pipi/tmp/email-ytquery.py"])
