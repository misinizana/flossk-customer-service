import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://flossk.org"

# -----------------------
# LIMITS (CONTROL HERE)
# -----------------------
LIMITS = {
    "blog": 20,
    "events": 10,
    "projects": 10,
    "static": 3
}


# -----------------------
# 1. BLOG (no clicking)
# -----------------------
def scrape_blog():
    url = f"{BASE_URL}/blog/"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    data = []

    items = soup.select("div.item-content.entry-content")

    for item in items:
        title_tag = item.select_one("h4.entry-title a")
        title = title_tag.get_text(strip=True) if title_tag else None
        link = title_tag["href"] if title_tag else None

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

    return data[:LIMITS["blog"]]


# -----------------------
# 2. EVENT LIST (links)
# -----------------------
def get_event_links():
    url = f"{BASE_URL}/events/"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    links = set()

    for a in soup.select("a.abs-link"):
        href = a.get("href")
        if href:
            links.add(href)

    return list(links)


# -----------------------
# 3. EVENT DETAIL
# -----------------------
def scrape_event(url):
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    title_tag = soup.select_one("h1.entry-title")
    title = title_tag.get_text(strip=True) if title_tag else None

    date_tag = soup.select_one("time.entry-date")
    date = date_tag.get_text(strip=True) if date_tag else None

    paragraphs = soup.select("div.entry-content p")
    content = "\n".join(
        p.get_text(" ", strip=True)
        for p in paragraphs
        if p.get_text(strip=True)
    )

    return {
        "type": "event",
        "title": title,
        "date": date,
        "content": content,
        "url": url
    }


# -----------------------
# 4. PROJECT LIST (links)
# -----------------------
def get_project_links():
    url = f"{BASE_URL}/project-category/projects/"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    links = set()

    for a in soup.select(".widget_portfolio-item h4 a"):
        href = a.get("href")
        if href:
            links.add(href)

    return list(links)


# -----------------------
# 5. PROJECT DETAIL (FIXED)
# -----------------------
def scrape_project(url):
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    title_tag = soup.select_one("h1.entry-title")
    title = title_tag.get_text(strip=True) if title_tag else None

    paragraphs = soup.select("div.item-content.entry-content p")

    content = "\n".join(
        p.get_text(" ", strip=True)
        for p in paragraphs
        if p.get_text(strip=True)
    )

    # IMPORTANT: NO FIELD EXTRACTION (this was your bug)
    return {
        "type": "project",
        "title": title,
        "content": content,
        "url": url
    }


# -----------------------
# 6. STATIC PAGES
# -----------------------
def scrape_static_page(url, page_type):
    res = requests.get(url)
    soup = BeautifulSoup(res.text, "html.parser")

    text = soup.get_text("\n", strip=True)

    return {
        "type": "static",
        "page": page_type,
        "content": text,
        "url": url
    }


# -----------------------
# 7. RUN PIPELINE
# -----------------------
def run():
    all_data = []

    # BLOG
    all_data.extend(scrape_blog())

    # EVENTS
    event_links = get_event_links()[:LIMITS["events"]]
    for url in event_links:
        try:
            all_data.append(scrape_event(url))
        except:
            pass

    # PROJECTS
    project_links = get_project_links()[:LIMITS["projects"]]
    for url in project_links:
        try:
            all_data.append(scrape_project(url))
        except:
            pass

    # STATIC PAGES
    static_pages = [
        ("https://flossk.org/about/", "about"),
        ("https://flossk.org/contacts/", "contacts"),
        ("https://flossk.org/support/", "support"),
    ]

    for url, page_type in static_pages[:LIMITS["static"]]:
        try:
            all_data.append(scrape_static_page(url, page_type))
        except:
            pass

    # SAVE OUTPUT
    with open("flossk_full_dataset.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=4, ensure_ascii=False)

    print("DONE:", len(all_data), "items")


run()