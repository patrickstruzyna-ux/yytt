import mariadb
import sys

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

# SQL-Abfrage, um die 100 kürzesten Domains zu erhalten
query = """
SELECT domain, LENGTH(domain) as domain_length
FROM domains
ORDER BY domain_length ASC, domain ASC
"""

try:
    cursor.execute(query)
    
    # Ergebnisse ausgeben
    print("Die kürzesten Domains:")
    print("----------------------")
    for i, (domain, length) in enumerate(cursor, 1):
        print(f"{domain}", end=", ")
        if i % 20 == 0:  # Zeilenumbruch nach jeweils 10 Domains
            print()  # Druckt einen Zeilenumbruch

    print()  # Druckt einen abschließenden Zeilenumbruch

except mariadb.Error as e:
    print(f"Fehler bei der Ausführung der Abfrage: {e}")

# Verbindung schließen
cursor.close()
conn.close()