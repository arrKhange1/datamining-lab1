"""Загрузка страниц, извлечение текста и ключевых терминов."""

from __future__ import annotations

import re
import time
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from rutermextract import TermExtractor

USER_AGENT = (
    "datamining-lab1/1.0 (university lab; metallurgy graph; "
    "mailto:dev.arthurkh@gmail.com)"
)


def fetch_html(url: str, session: Optional[requests.Session] = None, timeout: float = 30.0) -> str:
    sess = session or requests.Session()
    resp = sess.get(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "ru,en;q=0.8"},
        timeout=timeout,
    )
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding or "utf-8"
    return resp.text


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        tag.decompose()

    # Wikipedia: основной контент
    root = soup.select_one("#mw-content-text") or soup.body or soup
    parts: List[str] = []
    for el in root.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li"]):
        text = " ".join(el.stripped_strings)
        if text:
            parts.append(text)
    text = " ".join(parts)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_title(html: str, url: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
        title = re.sub(r"\s*—\s*Википедия$", "", title)
        title = re.sub(r"\s*-\s*Wikipedia$", "", title)
        return title
    return urlparse(url).path.rsplit("/", 1)[-1] or url


def extract_terms(text: str, top_n: int = 25) -> List[str]:
    extractor = TermExtractor()
    terms = []
    seen: Set[str] = set()
    for term in extractor(text):
        norm = (term.normalized or "").strip().lower()
        if not norm or len(norm) < 3:
            continue
        if norm in seen:
            continue
        seen.add(norm)
        terms.append(norm)
        if len(terms) >= top_n:
            break
    return terms


def collect_resources(
    urls: List[str],
    pause: float = 0.4,
    top_n: int = 25,
) -> List[Dict[str, Any]]:
    session = requests.Session()
    results: List[Dict[str, Any]] = []

    for url in urls:
        try:
            html = fetch_html(url, session=session)
            text = extract_text(html)
            if len(text) < 200:
                print(f"skip (мало текста): {url}")
                continue
            title = extract_title(html, url)
            terms = extract_terms(text, top_n=top_n)
            if not terms:
                print(f"skip (нет терминов): {url}")
                continue
            results.append(
                {
                    "url": url,
                    "title": title,
                    "text_preview": text[:500],
                    "terms": terms,
                }
            )
            print(f"ok [{len(results)}]: {title} ({len(terms)} terms)")
        except Exception as exc:  # noqa: BLE001
            print(f"fail: {url} -> {exc}")
        time.sleep(pause)

    return results
