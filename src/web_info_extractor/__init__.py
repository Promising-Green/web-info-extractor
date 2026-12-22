"""web-info-extractor: extract the title and links of a web page."""

import sys

import requests

from .extractor import DEFAULT_TIMEOUT, WebInfoExtractor, parse_html

__all__ = ["DEFAULT_TIMEOUT", "WebInfoExtractor", "parse_html", "main"]


def main() -> None:
    """CLI entry point: read a URL and print the extraction result."""
    url = sys.argv[1] if len(sys.argv) > 1 else input("URL: ")
    try:
        print(WebInfoExtractor().format_result(url))
    except requests.RequestException as exc:
        print(f"Error: {exc}")
