import smtplib
from email.mime.text import MIMEText

# Textdatei öffnen und Inhalt lesen
with open('video_ids.txt', 'r', encoding='utf-8') as f:
    email_body = f.read()

# E-Mail-Nachricht erstellen
msg = MIMEText(email_body)
msg['Subject'] = 'Betreff der E-Mail'
msg['From'] = 'zu212zu212zu@gmail.com'
msg['To'] = 'zu212zu212zu@gmail.com'

# SMTP-Server-Verbindung herstellen
smtp_server = smtplib.SMTP('smtp.gmail.com', 587)
smtp_server.starttls()
smtp_server.login('zu212zu212zu@gmail.com', 'vqii bqpf fczu lzlb')

# E-Mail senden
smtp_server.send_message(msg)
print('E-Mail gesendet')

# SMTP-Server-Verbindung schließen
smtp_server.quit()
