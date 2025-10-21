"""
Task 2: Web Scraping and SQLite Database
work done by Bali Reddy
Description:
This script extracts "BUSINESS" articles from the Indian Express homepage
and stores the following information in a SQLite database:
- Title
- Author 
- Publication date and time
- Content/body of the article
"""

import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime

# -----------------------------
# first we need to Connect to SQLite DB
# -----------------------------
conn = sqlite3.connect('business_articles.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    publication_date TEXT,
    content TEXT
)
''')
conn.commit()

# -----------------------------
# website homepage
# -----------------------------
BASE_URL = "https://indianexpress.com/"

try:
    response = requests.get(BASE_URL)
    response.raise_for_status()
except Exception as e:
    print(f"Error loading homepage: {e}")
    exit()

soup = BeautifulSoup(response.content, "html.parser")

# we need to Find all links containing '/business/'
links = set()
for a_tag in soup.find_all('a', href=True):
    href = a_tag['href']
    if "/business/" in href:
        links.add(href)

print(f"Found {len(links)} business article links.")

# -----------------------------
# now we are Extracting the article info
# -----------------------------
for link in links:
    try:
        article_resp = requests.get(link)
        article_resp.raise_for_status()
        article_soup = BeautifulSoup(article_resp.content, "html.parser")

        # the main Title
        title_tag = article_soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else "No Title"

        # we are mentioning the Author
        author_tag = article_soup.find('span', class_='author')
        author = author_tag.get_text(strip=True) if author_tag else "Unknown"

        # Publication Date
        date_tag = article_soup.find('time')
        pub_date = date_tag.get('datetime') if date_tag else None
        if pub_date:
            try:
                # we need to Convert to readable format
                pub_date = datetime.fromisoformat(pub_date).strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass

        #  we are checking Content
        paragraphs = article_soup.find_all('p')
        content = "\n".join([p.get_text(strip=True) for p in paragraphs])
        if not content.strip():
            content = "Content not available"

        # now we are Savig this to database
        cursor.execute('''
        INSERT INTO articles (title, author, publication_date, content)
        VALUES (?, ?, ?, ?)
        ''', (title, author, pub_date, content))
        conn.commit()

        print(f"Saved article: {title[:50]}...")

    except Exception as e:
        print(f"Error processing {link}: {e}")

# -----------------------------
# finally we Close database
# -----------------------------
conn.close()
print("All articles saved to business_articles.db")
