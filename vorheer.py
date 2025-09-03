import random
import sys
import mariadb
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from difflib import SequenceMatcher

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
        self.classifier.partial_fit(self.X, self.y, classes=[0, 1])

    def update_model(self, subdomain, liked):
        X_new = self.vectorizer.transform([subdomain])
        y_new = [1 if liked else 0]
        self.classifier.partial_fit(X_new, y_new)

    def get_recommendations(self, n=50):
        probas = self.classifier.predict_proba(self.X)[:, 1]
        sorted_indices = probas.argsort()[::-1]
        return [self.subdomains[i] for i in sorted_indices[:n]]

    def find_similar_domains(self, query, n=50):
        similarities = [(domain, SequenceMatcher(None, query, domain).ratio()) for domain in self.subdomains]
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [domain for domain, _ in similarities[:n]]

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
        print("\n" + "=" * 50)
        print("1. Ähnliche Domains suchen")
        print("2. Beenden")
        print("Wählen Sie eine Option: ", end='', flush=True)
        choice = getch()
        print(choice)

        if choice == '2':
            break
        elif choice == '1':
            query = input("\nGeben Sie Ihre gewünschte Subdomain ein: ")
            similar_domains = recommender.find_similar_domains(query)

            print("\nTop 50 ähnliche Domains:")
            for i, domain in enumerate(similar_domains, 1):
                print(f"{i:2d}. {domain}")
            
            print("\nMöchten Sie diese Domains bewerten? (j/n): ", end='', flush=True)
            rate_choice = getch().lower()
            print(rate_choice)

            if rate_choice == 'j':
                print("\nBewerten Sie jede Domain mit j (ja) oder n (nein). Drücken Sie q zum Beenden der Bewertung.")
                for domain in similar_domains:
                    print(f"\n{domain}")
                    print("Gefällt Ihnen diese Domain? (j/n/q): ", end='', flush=True)
                    like_choice = getch().lower()
                    print(like_choice)
                    if like_choice == 'q':
                        print("Bewertung beendet.")
                        break
                    elif like_choice in ['j', 'n']:
                        recommender.update_model(domain, like_choice == 'j')
                    else:
                        print("Ungültige Eingabe. Überspringen dieser Domain.")

                print("\nAktualisierte Top 50 Empfehlungen basierend auf Ihren Bewertungen:")
                updated_recommendations = recommender.get_recommendations()
                for i, rec in enumerate(updated_recommendations, 1):
                    print(f"{i:2d}. {rec}")
            else:
                print("Bewertung übersprungen.")
        else:
            print("Ungültige Eingabe. Bitte wählen Sie 1 oder 2.")

if __name__ == "__main__":
    main()