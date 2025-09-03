# Projekt Summary - Python Skript Sammlung

## Übersicht
Dieses Projekt besteht aus einer Sammlung von Python-Skripten für YouTube-Video-Verarbeitung, Audio-Analyse, Untertitel-Bearbeitung und Domain-Management. Die Skripte sind miteinander vernetzt und bilden eine automatisierte Pipeline für Medienverarbeitung.

## Skript-Kategorien und Zusammenhänge

### 1. YouTube-Download und Grundverarbeitung
**Hauptskript:** `mskr.py` (Master Control Script)
- **Zweck:** Zentrale Steuerung der gesamten Pipeline
- **Funktionen:**
  - E-Mail-Überwachung für YouTube-Links
  - Download von Untertiteln und Videos
  - Orchestrierung anderer Skripte
- **Ruft auf:** `email-ytquery.py`, `whisp-test2.py` (auskommentiert)
- **Abhängigkeiten:** `yt-dlp`, `imaplib`, `mariadb`

**Unterstützende Skripte:**
- `yt-query.py`: YouTube-Suche und Video-ID-Extraktion
  - **Ruft auf:** `email-ytquery.py`
  - **Zweck:** Sucht Videos nach Begriffen und sendet IDs per E-Mail
- `email-ytquery.py`: E-Mail-Versand für Video-IDs
- `pytube-test.py`: Alternative YouTube-Download-Funktion
- `zuzu.py`: Untertitel-Download ohne Video

### 2. Audio- und Video-Verarbeitung
**Whisper-basierte Transkription:**
- `whisp-test2.py`: Erweiterte Wort-basierte Audio-Segmentierung
  - **Zweck:** Erstellt einzelne Audio-Dateien für jedes erkannte Wort
  - **Ausgabe:** `word_audio_files/` Verzeichnis
- `check-whisp.py`: Audio-zu-Text-Konvertierung für Dateiumbenennung
  - **Zweck:** Benennt Dateien basierend auf erkanntem Inhalt um

**Media-Splitting:**
- `split_via_lyrics.py`: Audio-Splitting basierend auf Liedtexten
- `split_via_video.py`: Video-Splitting mit Wort-Timestamps
  - **Ausgabe:** `word_media_files/` Verzeichnis
- `alersen.py`: Batch-Verarbeitung für Video-Splitting
  - **Ruft auf:** `split_via_video.py` für alle MP4-Dateien

**Lyrics-Integration:**
- `get_lyrics_from_mp3.py`: Musik-Erkennung und Liedtext-Download
  - **Abhängigkeiten:** Shazam API, Genius API

### 3. Datei-Management und Bereinigung
- `remove-1kb+yt-id.py`: Löscht kleine Dateien und YouTube-ID-Dateien
- `remove-mp4ohneaudio.py`: Entfernt Videos ohne Audio-Stream
- `renamp4.py`: Dateiumbenennung basierend auf Whisper-Transkription
- `web-teiler.py`: Video-Segmentierung und FFmpeg-Optimierung

### 4. Domain-Management (Separate Funktionalität)
- `subdomcheck.py`: Web-Scraping für FreeDNS-Domains
  - **Zweck:** Sammelt Domain-Daten in MariaDB
- `count.py`: Domain-Längen-Analyse
- `vorhersage.py`: ML-basierte Domain-Empfehlungen (Naive Bayes)
- `vorheer.py`: Erweiterte Domain-Suche mit Ähnlichkeitsmatching
- `rip.py`: Video-Datenbank-Import für Webserver

## Skript-Aufrufreihenfolge und Abhängigkeiten

### Hauptpipeline:
```
1. yt-query.py → email-ytquery.py (YouTube-Suche und E-Mail-Versand)
2. mskr.py (E-Mail-Überwachung) → download_subs() → process_subs() → test() → move() → mp3down() → move2()
3. Optional: whisp-test2.py (Wort-Segmentierung)
```

### Parallele Verarbeitungswege:
```
alersen.py → split_via_video.py (für alle MP4-Dateien)
get_lyrics_from_mp3.py (eigenständig)
split_via_lyrics.py (eigenständig)
```

### Bereinigungsskripte (unabhängig):
```
remove-1kb+yt-id.py
remove-mp4ohneaudio.py  
renamp4.py
```

### Domain-Management-Pipeline:
```
subdomcheck.py → count.py / vorhersage.py / vorheer.py
```

## Externe Abhängigkeiten
- **FFmpeg:** Audio-/Video-Konvertierung und -segmentierung
- **yt-dlp:** YouTube-Download
- **Whisper:** Audio-Transkription
- **MariaDB:** Domain- und Video-Datenbank
- **APIs:** YouTube Data API, Genius API, Shazam API

## Verzeichnisstruktur
- `/home/pipi/YT/`: Haupt-Video-Verzeichnis
- `/home/pipi/tmp/`: Temporäre Dateien und Skripte
- `/home/pipi/WOERTER/`: Wort-basierte Audio-Segmente
- `word_audio_files/`: Generierte Wort-Audio-Dateien
- `word_media_files/`: Generierte Wort-Video-Dateien
- `/var/www/html/videos/`: Webserver-Video-Verzeichnis

## Wichtige Erkenntnisse
1. **Zentrale Steuerung:** `mskr.py` ist das Hauptskript, das die meisten anderen koordiniert
2. **Pipeline-Architektur:** Automatisierte Verarbeitung von E-Mail-Eingabe bis zur finalen Ausgabe
3. **Modulare Struktur:** Jedes Skript hat eine spezifische Aufgabe
4. **Parallele Verarbeitung:** Verschiedene Analyse-Methoden (Whisper, Lyrics, Video-Splitting)
5. **Datenbank-Integration:** MariaDB für Domain- und Video-Management