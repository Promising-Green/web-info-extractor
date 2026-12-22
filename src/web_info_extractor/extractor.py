"""HTML parsing and web page information extraction."""

from __future__ import annotations

from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_TIMEOUT = 10.0


def parse_html(html: str, base_url: str) -> tuple[str, list[str]]:
    """Extract the page title and deduplicated absolute HTTP(S) links."""
    soup = BeautifulSoup(html, "html.parser")
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""
    links: list[str] = []
    seen: set[str] = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href:
            continue
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            continue
        if absolute not in seen:
            seen.add(absolute)
            links.append(absolute)
    return title, links


class WebInfoExtractor:
    """Fetch a web page and extract its title and unique links."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT) -> None:
        self.timeout = timeout

    def fetch(self, url: str) -> str:
        """Download the HTML text of *url*, raising on HTTP errors."""
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.text

    def extract(self, url: str) -> tuple[str, list[str]]:
        """Fetch *url* and parse its title and links."""
        return parse_html(self.fetch(url), url)

    def format_result(self, url: str) -> str:
        """Return the human-readable extraction result for *url*."""
        title, links = self.extract(url)
        lines = [f"Title: {title}", f"Links: {len(links)}"]
        lines.extend(f"- {link}" for link in links)
        return "\n".join(lines)
