import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "http://quotes.toscrape.com"

quotes_data = []
authors_data = []


def get_soup(url):
    """Fetch HTML content and return soup object."""
    response = requests.get(url)
    return BeautifulSoup(response.text, "html.parser")


def scrape_quotes():
    """Scrape quotes, authors and tags from all pages."""
    page = 1
    while True:
        print(f"Scraping quotes from page {page}...")
        url = f"{BASE_URL}/page/{page}/"
        soup = get_soup(url)

        quotes = soup.find_all("div", class_="quote")
        if not quotes:  # No more pages
            break

        for quote in quotes:
            text = quote.find("span", class_="text").get_text(strip=True)
            author = quote.find("small", class_="author").text
            tags = [t.text for t in quote.find_all("a", class_="tag")]
            author_link = BASE_URL + quote.find("a")["href"]

            quotes_data.append({
                "Quote": text,
                "Author": author,
                "Tags": ", ".join(tags),
                "Author_Link": author_link
            })

        page += 1
        time.sleep(1)  # Prevents fast requests


def scrape_author_details():
    """Scrape author biography, birth details, and other info."""
    processed = set()

    for item in quotes_data:
        author_url = item["Author_Link"]
        if author_url in processed:
            continue

        print(f"Scraping author profile: {author_url}")
        soup = get_soup(author_url)

        name = soup.find("h3", class_="author-title").text.strip()
        birth_date = soup.find("span", class_="author-born-date").text.strip()
        birth_place = soup.find("span", class_="author-born-location").text.strip()
        description = soup.find("div", class_="author-description").text.strip()

        authors_data.append({
            "Name": name,
            "Birth Date": birth_date,
            "Birth Place": birth_place,
            "Description": description,
            "Profile Link": author_url
        })

        processed.add(author_url)
        time.sleep(1)


def save_to_csv():
    """Save scraped data to CSV files."""
    df_quotes = pd.DataFrame(quotes_data)
    df_quotes.to_csv("quotes.csv", index=False)
    print("Quotes saved to quotes.csv")

    df_authors = pd.DataFrame(authors_data)
    df_authors.to_csv("authors.csv", index=False)
    print("Authors saved to authors.csv")


def main():
    print("\nIntelligent Quote Aggregation Started...\n")
    scrape_quotes()
    scrape_author_details()
    save_to_csv()
    print("\nScraping completed successfully!")


if __name__ == "__main__":
    main()
