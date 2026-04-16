from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must start with http:// or https://")


def extract_article_from_html(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("article") or soup
    title_node = root.find("h1") or soup.find("title")
    title = title_node.get_text(strip=True) if title_node else "未命名文章"
    paragraphs = [p.get_text(strip=True) for p in root.find_all("p") if p.get_text(strip=True)]
    return {"title": title, "paragraphs": paragraphs}


def fetch_and_extract(url: str) -> dict:
    validate_url(url)
    with httpx.Client(timeout=8.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
    return extract_article_from_html(response.text)
