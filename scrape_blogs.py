import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://flossk.org"

def scrape_blog():
    url = f"{BASE_URL}/blog/"
    
    # 1. Get page
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")
    
    data = []

    # 2. Find blog items
    items = soup.select("div.item-content.entry-content")

    # 3. Extract fields
    for item in items:
        title_tag = item.select_one("h4.entry-title a")
        print(f'title_tag: {title_tag}')
        title = title_tag.get_text(strip=True) if title_tag else None
        print(f'title: {title}')
        link = title_tag["href"] if title_tag else None
        print(f'link: {link}')

        content_tag = item.select_one("div.entry-content")
        content = content_tag.get_text(" ", strip=True) if content_tag else None

        date_tag = item.select_one("time.entry-date")
        date = date_tag.get_text(strip=True) if date_tag else None

        data.append({
            "type": "blog",
            "title": title,
            "content": content,
            "date": date,
            "url": link
        })

    return data


# 4. Run scraper
blogs = scrape_blog()

# 5. Save to file
with open("blogs_dataset.json", "w", encoding="utf-8") as f:
    json.dump(blogs, f, indent=4, ensure_ascii=False)

print(f"Saved {len(blogs)} blog posts!")