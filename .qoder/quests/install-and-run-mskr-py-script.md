# Installation und Ausführung des mskr.py-Skripts

## Übersicht

Dieses Dokument beschreibt, wie man alle erforderlichen Abhängigkeiten für das mskr.py-Skript installiert und das Skript erfolgreich ausführt. Das Skript automatisiert das Herunterladen von YouTube-Videos mit Untertiteln, verarbeitet diese und erstellt daraus separate Videodateien basierend auf den Untertiteln.

## Erforderliche Abhängigkeiten

Das mskr.py-Skript benötigt folgende Python-Bibliotheken und Systemtools:

### Python-Bibliotheken:
1. `imaplib` - Für den Zugriff auf E-Mails (bereits in der Standardbibliothek enthalten)
2. `email` - Für das Parsen von E-Mails (bereits in der Standardbibliothek enthalten)
3. `yt_dlp` - Für das Herunterladen von YouTube-Videos und Untertiteln
4. `numpy` - Für numerische Operationen
5. `subprocess` - Für das Ausführen von Systembefehlen (bereits in der Standardbibliothek enthalten)
6. `re` - Für reguläre Ausdrücke (bereits in der Standardbibliothek enthalten)
7. `os` - Für Dateisystemoperationen (bereits in der Standardbibliothek enthalten)
8. `shutil` - Für Dateioperationen (bereits in der Standardbibliothek enthalten)
9. `sys` - Für Systemoperationen (bereits in der Standardbibliothek enthalten)

### Systemtools:
1. `ffmpeg` - Für die Videobearbeitung
2. `yt-dlp` - Für das Herunterladen von YouTube-Inhalten

## Installation der Abhängigkeiten

### 1. Python-Bibliotheken installieren

```bash
pip install yt-dlp numpy
```

### 2. Systemtools überprüfen

Da ffmpeg bereits installiert ist, müssen Sie nur sicherstellen, dass es im PATH verfügbar ist:

```bash
ffmpeg -version
```

Wenn dieser Befehl erfolgreich ausgeführt wird und Versionsinformationen anzeigt, ist ffmpeg korrekt installiert und einsatzbereit.

### 3. yt-dlp installieren (falls nicht über pip möglich)
```bash
pip install yt-dlp
```

Oder alternativ:
```bash
curl -L https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp -o /usr/local/bin/yt-dlp
chmod a+rx /usr/local/bin/yt-dlp
```

## Konfiguration des Skripts

### 1. Pfade anpassen
Das Skript verwendet feste Pfade, die an das lokale System angepasst werden müssen:

- `yt_dir = '/home/pipi/YT/'` - Zielverzeichnis für heruntergeladene Videos
- `tmp_dir = '/home/pipi/tmp/'` - Temporäres Verzeichnis für Zwischendateien

Diese sollten an die entsprechenden Verzeichnisse auf Ihrem System angepasst werden.

### 2. E-Mail-Zugangsdaten
Das Skript enthält fest codierte E-Mail-Zugangsdaten:
```python
mail.login('bestcaseszenario@gmail.com', 'ouhc sbex qafa pdyr')
```

Diese sollten durch Ihre eigenen Gmail-Zugangsdaten ersetzt werden. Es wird empfohlen, diese als Umgebungsvariablen oder über eine sichere Konfigurationsdatei zu laden.

## Ausführung des Skripts

### 1. Vor der Ausführung sicherstellen:
- Die erforderlichen Verzeichnisse existieren (`yt_dir` und `tmp_dir`)
- Die E-Mail-Zugangsdaten korrekt sind
- Alle Abhängigkeiten installiert sind

### 2. Skript ausführen:
```bash
python mskr.py
```

## Fehlerbehebung

### Häufige Probleme und Lösungen:

#### 1. Import-Fehler
**Fehlermeldung:** `ModuleNotFoundError: No module named 'yt_dlp'` oder `ModuleNotFoundError: No module named 'numpy'`

**Lösung:** Stellen Sie sicher, dass alle Python-Abhängigkeiten installiert sind:
```bash
pip install yt-dlp numpy
```

#### 2. FFmpeg nicht gefunden
**Fehlermeldung:** `OSError: [Errno 7] Argument list too long` oder `ffmpeg: command not found`

**Lösung:** Stellen Sie sicher, dass FFmpeg installiert ist und im PATH verfügbar ist:
```bash
ffmpeg -version
```

#### 3. E-Mail-Authentifizierung fehlgeschlagen
**Fehlermeldung:** `imaplib.IMAP4.error: [AUTHENTICATIONFAILED]`

**Lösung:** Überprüfen Sie die E-Mail-Zugangsdaten und stellen Sie sicher, dass:
- Die Gmail-Adresse korrekt ist
- Das Passwort korrekt ist
- Die zweistufige Authentifizierung aktiviert ist und ein App-Passwort verwendet wird

#### 4. Berechtigungsfehler beim Dateisystemzugriff
**Fehlermeldung:** `PermissionError: [Errno 13] Permission denied`

**Lösung:** Stellen Sie sicher, dass das Skript über die notwendigen Berechtigungen für die Verzeichnisse verfügt:
```bash
chmod 755 /home/pipi/YT/
chmod 755 /home/pipi/tmp/
```

#### 5. Netzwerkprobleme beim Herunterladen
**Fehlermeldung:** `yt_dlp.utils.DownloadError: ERROR: Unable to download webpage`

**Lösung:**
- Überprüfen Sie die Internetverbindung
- Stellen Sie sicher, dass die YouTube-URLs gültig sind
- Versuchen Sie, die Cookies oder Proxy-Einstellungen zu aktualisieren

## Sicherheitshinweise

1. **E-Mail-Zugangsdaten:** Speichern Sie niemals Passwörter im Klartext im Code. Verwenden Sie Umgebungsvariablen oder sichere Konfigurationsdateien.

2. **Dateibereinigung:** Das Skript erstellt viele temporäre Dateien. Stellen Sie sicher, dass diese regelmäßig bereinigt werden, um Speicherplatz zu sparen.

3. **Systemzugriff:** Das Skript führt Systembefehle mit `sudo` aus. Stellen Sie sicher, dass dies sicher ist und keine schädlichen Befehle ausgeführt werden.

## Anpassung für andere Systeme

Wenn Sie das Skript auf einem anderen System als dem ursprünglichen verwenden möchten:

1. Ändern Sie die Pfade `yt_dir` und `tmp_dir` entsprechend
2. Passen Sie die E-Mail-Zugangsdaten an
3. Stellen Sie sicher, dass alle erforderlichen Tools installiert sind
4. Überprüfen Sie die Berechtigungen für die verwendeten Verzeichnisse