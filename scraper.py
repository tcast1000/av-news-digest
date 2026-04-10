"""
Scraper: fetches articles from Google News RSS for each configured section.
No API key required — uses publicly available RSS feeds.
"""

import feedparser
import requests
import logging
from datetime import datetime, timezone
from config import GOOGLE_NEWS_RSS, ARTICLES_PER_SECTION, TRENDING_SECTION, COMPANY_SECTIONS

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def _parse_feed(section: dict, limit: int = ARTICLES_PER_SECTION) -> list[dict]:
    """Fetch and parse a Google News RSS feed for the given section query."""
    url = GOOGLE_NEWS_RSS.format(query=section["query"])
    log.info("Fetching: %s", url)

    try:
        # feedparser handles encoding and redirect transparently
        feed = feedparser.parse(url)
    except Exception as exc:
        log.error("Failed to parse feed for '%s': %s", section["label"], exc)
        return []

    articles = []
    for entry in feed.entries[:limit]:
        # Google News titles are often "Headline - Source"
        title = entry.get("title", "No title")
        link = entry.get("link", "")
        summary = entry.get("summary", "")
        published = entry.get("published", "")

        # Strip residual HTML from summary
        try:
            from bs4 import BeautifulSoup
            summary = BeautifulSoup(summary, "html.parser").get_text(separator=" ", strip=True)
        except Exception:
            pass

        # Truncate long summaries
        if len(summary) > 300:
            summary = summary[:297] + "..."

        articles.append({
            "title": title,
            "link": link,
            "summary": summary,
            "published": published,
        })

    return articles


def fetch_all_sections() -> dict:
    """
    Returns a dict keyed by section id, value is a dict with label, color, articles list.
    """
    results = {}

    # Trending / general section
    results[TRENDING_SECTION["id"]] = {
        "label": TRENDING_SECTION["label"],
        "color": TRENDING_SECTION["color"],
        "articles": _parse_feed(TRENDING_SECTION),
    }

    # Company-specific sections
    for section in COMPANY_SECTIONS:
        results[section["id"]] = {
            "label": section["label"],
            "color": section["color"],
            "articles": _parse_feed(section),
        }

    return results


if __name__ == "__main__":
    data = fetch_all_sections()
    for section_id, section_data in data.items():
        print(f"\n{'='*60}")
        print(f"  {section_data['label']}")
        print(f"{'='*60}")
        for art in section_data["articles"]:
            print(f"  • {art['title']}")
            print(f"    {art['link']}")
            if art["summary"]:
                print(f"    {art['summary'][:120]}...")
