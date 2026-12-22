"""Tests for web_info_extractor using stubbed HTTP responses."""

import sys

import pytest
import requests

from web_info_extractor import DEFAULT_TIMEOUT, WebInfoExtractor, main, parse_html
from web_info_extractor import extractor as extractor_module


class FakeResponse:
    """Minimal stand-in for requests.Response."""

    def __init__(self, text: str = "", error: Exception | None = None) -> None:
        self.text = text
        self._error = error

    def raise_for_status(self) -> None:
        if self._error is not None:
            raise self._error


@pytest.fixture
def fake_get(monkeypatch):
    """Replace requests.get with a stub and return the recorded calls."""
    calls = []

    def _install(text: str = "", error: Exception | None = None):
        def _get(url, timeout):
            calls.append((url, timeout))
            return FakeResponse(text, error)

        monkeypatch.setattr(extractor_module.requests, "get", _get)
        return calls

    return _install


def test_parse_html_normal_page():
    html = """<html><head><title>Example Page</title></head><body>
    <a href="/docs">Documentation</a>
    <a href="https://example.com/about">About</a>
    <a href="/docs">Documentation</a>
    </body></html>"""
    assert parse_html(html, "https://example.com/") == (
        "Example Page",
        ["https://example.com/docs", "https://example.com/about"],
    )


def test_parse_html_missing_title():
    html = "<html><body><p>no title</p></body></html>"
    assert parse_html(html, "https://example.com/") == ("", [])


def test_parse_html_no_valid_links():
    html = """<html><body>
    <a href="   ">blank</a>
    <a href="mailto:someone@example.com">mail</a>
    <a href="javascript:void(0)">js</a>
    <a href="http://">broken</a>
    <p>plain text</p>
    </body></html>"""
    assert parse_html(html, "https://example.com/") == ("", [])


def test_extractor_fetch_and_format(fake_get):
    html = """<html><head><title>Home</title></head><body>
    <a href="/a">A</a></body></html>"""
    calls = fake_get(text=html)
    extractor = WebInfoExtractor(timeout=3.0)

    assert extractor.fetch("https://example.com/") == html
    assert extractor.format_result("https://example.com/") == (
        "Title: Home\nLinks: 1\n- https://example.com/a"
    )
    assert calls == [("https://example.com/", 3.0)] * 2


def test_default_timeout():
    assert WebInfoExtractor().timeout == DEFAULT_TIMEOUT


def test_extractor_raises_on_http_error(fake_get):
    fake_get(error=requests.HTTPError("404 Not Found"))
    with pytest.raises(requests.HTTPError, match="404 Not Found"):
        WebInfoExtractor().fetch("https://example.com/missing")


def test_main_with_argv(fake_get, monkeypatch, capsys):
    fake_get(text="<html><head><title>CLI</title></head><body></body></html>")
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.com/"])

    main()

    assert capsys.readouterr().out.strip() == "Title: CLI\nLinks: 0"


def test_main_with_input(fake_get, monkeypatch, capsys):
    fake_get(text="<html><head><title>Input</title></head><body></body></html>")
    monkeypatch.setattr(sys, "argv", ["web-info-extractor"])
    monkeypatch.setattr("builtins.input", lambda prompt="": "https://example.com/")

    main()

    assert "Title: Input\nLinks: 0" in capsys.readouterr().out


def test_main_handles_request_exception(fake_get, monkeypatch, capsys):
    fake_get(error=requests.ConnectionError("connection refused"))
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "http://127.0.0.1:1/"])

    main()

    assert "Error: connection refused" in capsys.readouterr().out
