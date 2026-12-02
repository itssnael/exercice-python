import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/catalogue/category/books/sequential-art_5/index.html"


def scrape_books():
    url = BASE_URL
    books = []
    while url:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Tous les livres de la page
        for book in soup.select("article.product_pod"):
            # Titre complet
            title = book.h3.a["title"]
            # Prix
            price_text = book.select_one("p.price_color").text.strip()
            price = float(price_text.replace("£", "").replace("Â", ""))
            # Disponibilité
            availability = book.select_one("p.instock").text.strip()

            # Filtre sur le prix
            if price < 20:
                books.append({
                    "Titre": title,
                    "Prix": f"£{price:.2f}",
                    "Disponibilité": availability,
                })

        # Recherche de la page suivante
        next_button = soup.select_one("li.next a")
        if next_button:
            url = urljoin(url, next_button["href"])
        else:
            url = None

    return books


def save_to_txt(books, filename="livres_sequential_art.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("Livres de la catégorie 'Sequential Art'\n")
        f.write("Prix inférieur à £20\n")
        f.write("=" * 60 + "\n\n")

        for i, book in enumerate(books, start=1):
            f.write(f"Livre {i}\n")
            f.write(f"Titre         : {book['Titre']}\n")
            f.write(f"Prix          : {book['Prix']}\n")
            f.write(f"Disponibilité : {book['Disponibilité']}\n")
            f.write("-" * 60 + "\n")

        f.write(f"\nNombre total de livres: {len(books)}\n")


if __name__ == "__main__":
    livres = scrape_books()
    # Sauvegarde dans un fichier texte
    save_to_txt(livres)
    print(f"{len(livres)} livre(s) trouvé(s).")
    print("Les résultats ont été enregistrés dans 'livres_sequential_art.txt'.")