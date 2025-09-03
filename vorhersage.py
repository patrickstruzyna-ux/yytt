import random
import sys
import mariadb
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# Plattformspezifischer Import für Tastatureingabe ohne Enter
if sys.platform.startswith('win'):
    import msvcrt
else:
    import termios
    import tty

def getch():
    if sys.platform.startswith('win'):
        return msvcrt.getch().decode('utf-8')
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

class SubdomainRecommender:
    def __init__(self, subdomains):
        self.subdomains = subdomains
        self.vectorizer = CountVectorizer(analyzer='char', ngram_range=(1, 3))
        self.classifier = MultinomialNB()
        self.X = self.vectorizer.fit_transform(self.subdomains)
        self.y = [0] * len(self.subdomains)
        # Initialisiere das Modell mit beiden Klassen
        self.classifier.partial_fit(self.X, self.y, classes=[0, 1])

    def update_model(self, subdomain, liked):
        X_new = self.vectorizer.transform([subdomain])
        y_new = [1 if liked else 0]
        self.classifier.partial_fit(X_new, y_new)

    def get_recommendations(self, n=50):
        probas = self.classifier.predict_proba(self.X)[:, 1]
        sorted_indices = probas.argsort()[::-1]
        return [self.subdomains[i] for i in sorted_indices[:n]]

def get_subdomains_from_db():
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

    query = "SELECT domain FROM domains ORDER BY LENGTH(domain) ASC, domain ASC"

    try:
        cursor.execute(query)
        subdomains = [domain[0] for domain in cursor]
    except mariadb.Error as e:
        print(f"Fehler bei der Ausführung der Abfrage: {e}")
        subdomains = []

    cursor.close()
    conn.close()

    return subdomains

def main():
    subdomains = get_subdomains_from_db()

    if not subdomains:
        print("Keine Subdomains gefunden. Beende das Programm.")
        return

    recommender = SubdomainRecommender(subdomains)

    while True:
        current_subdomain = random.choice(subdomains)

        print("\n" + "=" * 50)
        print(f"\n{current_subdomain:^50}\n")
        print("Gefällt Ihnen diese Subdomain?")
        print("1. Ja")
        print("2. Nein")
        print("3. Beenden")

        print("Drücken Sie 1, 2 oder 3: ", end='', flush=True)
        choice = getch()
        print(choice)  # Zeigt die gedrückte Taste an

        if choice == '3':
            break
        elif choice in ['1', '2']:
            liked = choice == '1'
            recommender.update_model(current_subdomain, liked)

            recommendations = recommender.get_recommendations()
            print("\nTop 50 Empfehlungen:")
            for i, rec in enumerate(recommendations, 1):
                print(f"{i:2d}. {rec}")
        else:
            print("Ungültige Eingabe. Bitte wählen Sie 1, 2 oder 3.")

if __name__ == "__main__":
    main()