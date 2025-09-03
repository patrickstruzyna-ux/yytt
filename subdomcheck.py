import requests
from bs4 import BeautifulSoup
import mariadb
import sys
import time
import random
import re

# Verbindung zur MariaDB herstellen
try:
    conn = mariadb.connect(
        host="localhost",
        user="root",
        password="poplpopl",
        database="freedns_db"
    )
except mariadb.Error as e:
    print(f"Fehler bei der Verbindung zur MariaDB: {e}")
    sys.exit(1)

cursor = conn.cursor()

# Tabelle löschen, falls sie existiert
cursor.execute("DROP TABLE IF EXISTS domains")

# Tabelle neu erstellen mit der korrekten Struktur
cursor.execute('''
    CREATE TABLE domains (
        id INT AUTO_INCREMENT PRIMARY KEY,
        domain_id INT,
        domain VARCHAR(255),
        hosts_in_use VARCHAR(50),
        status VARCHAR(50),
        owner VARCHAR(255),
        age VARCHAR(255)
    )
''')

# Funktion zum Extrahieren der Daten von einer Seite
def extract_data(url):
    print(f"Verarbeite URL: {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Referer': 'http://freedns.afraid.org/domain/registry/',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Fehler beim Abrufen der URL {url}: {e}")
        return []

    print(f"Status Code: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Suche nach Zeilen mit den Klassen 'trd' oder 'trl'
    rows = soup.find_all('tr', class_=['trd', 'trl'])
    
    if not rows:
        print("Keine Zeilen mit den Klassen 'trd' oder 'trl' gefunden.")
        print("HTML-Inhalt:", response.text[:1000])  # Druckt die ersten 1000 Zeichen des HTML-Inhalts
        return []
    
    extracted_data = []
    
    for row in rows:
        cols = row.find_all('td')
        if len(cols) >= 4:
            try:
                domain_info = cols[0].find('a').text.strip()
                domain_id = int(re.search(r'edit_domain_id=(\d+)', cols[0].find('a')['href']).group(1))
                hosts_in_use = cols[0].find('span').text.split('(')[1].split(' ')[0] if cols[0].find('span') else "N/A"
                status = cols[1].text.strip()
                owner = cols[2].find('a').text.strip() if cols[2].find('a') else cols[2].text.strip()
                age = cols[3].text.strip()
                
                extracted_data.append((domain_id, domain_info, hosts_in_use, status, owner, age))
                
                try:
                    cursor.execute('''
                        INSERT INTO domains (domain_id, domain, hosts_in_use, status, owner, age)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (domain_id, domain_info, hosts_in_use, status, owner, age))
                except mariadb.Error as e:
                    print(f"Fehler beim Einfügen der Daten: {e}")
                    print(f"Versuchte Daten: {domain_id}, {domain_info}, {hosts_in_use}, {status}, {owner}, {age}")
            except Exception as e:
                print(f"Fehler beim Extrahieren der Daten aus einer Zeile: {e}")
                print("Problematische Zeile:", row)
    
    return extracted_data

# Funktion zum Ausgeben der extrahierten Daten
def print_extracted_data(data, page_number):
    print(f"\nAusgelesene Daten von Seite {page_number}:")
    for item in data:
        print(f"Domain ID: {item[0]}, Domain: {item[1]}, Hosts in use: {item[2]}, Status: {item[3]}, Owner: {item[4]}, Age: {item[5]}")
    print(f"Anzahl der Einträge auf Seite {page_number}: {len(data)}")

# Hauptschleife
for page in range(1, 266):
    url = f"http://freedns.afraid.org/domain/registry/?sort=5&page={page}"
    print(f"\nVerarbeite Seite {page}...")
    extracted_data = extract_data(url)
    print_extracted_data(extracted_data, page)
    conn.commit()
    time.sleep(random.uniform(2, 5))  # Zufällige Wartezeit zwischen 2 und 5 Sekunden

# Verbindung schließen
cursor.close()
conn.close()

print("\nFertig! Alle Daten wurden in die Datenbank geschrieben und in der Konsole ausgegeben.")