import re
import logging
from datetime import datetime
from email.utils import parsedate_to_datetime

import feedparser

from config import FEED_SOURCES, SUMMARY_MAX_LENGTH

logger = logging.getLogger(__name__)


def _strip_html(text: str) -> str:
    """Remove HTML tags from a string."""
    return re.sub(r"<[^>]+>", "", text).strip()


def _truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rsplit(" ", 1)[0] + "…"


def _parse_date(entry) -> str:
    """Try to extract a published date string (ISO format)."""
    for field in ("published", "updated"):
        raw = entry.get(field, "")
        if raw:
            try:
                dt = parsedate_to_datetime(raw)
                return dt.strftime("%Y-%m-%d")
            except Exception:
                pass
    struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if struct:
        try:
            return datetime(*struct[:6]).strftime("%Y-%m-%d")
        except Exception:
            pass
    return ""


def _parse_author(entry) -> str:
    """Extract author, handling dc:creator and other variations."""
    author = entry.get("author", "")
    if not author:
        # feedparser maps dc:creator to author automatically,
        # but sometimes it's in authors list
        authors = entry.get("authors", [])
        if authors:
            names = [a.get("name", "") for a in authors if a.get("name")]
            author = ", ".join(names)
    return author.strip()


def _parse_guid(entry, source_key: str) -> str:
    """Get a unique identifier for the entry."""
    return entry.get("id", "") or entry.get("link", "") or f"{source_key}:{entry.get('title', '')}"


def _parse_summary(entry) -> str:
    raw = entry.get("summary", "") or entry.get("description", "")
    text = _strip_html(raw)
    # collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return _truncate(text, SUMMARY_MAX_LENGTH)


def fetch_feed(source) -> list:
    """Fetch and parse a single feed source. Returns list of article dicts."""
    logger.info("Fetching feed: %s (%s)", source.name, source.feed_url)
    try:
        feed = feedparser.parse(source.feed_url)
    except Exception as e:
        logger.error("Failed to fetch %s: %s", source.key, e)
        return []

    if feed.bozo and not feed.entries:
        logger.warning("Feed %s returned bozo error: %s", source.key, feed.bozo_exception)
        return []

    articles = []
    for entry in feed.entries:
        article = {
            "guid": _parse_guid(entry, source.key),
            "source_key": source.key,
            "title": entry.get("title", "").strip(),
            "link": entry.get("link", ""),
            "author": _parse_author(entry),
            "published": _parse_date(entry),
            "summary": _parse_summary(entry),
        }
        articles.append(article)

    logger.info("Parsed %d articles from %s", len(articles), source.key)
    return articles


def fetch_all_feeds() -> list:
    """Fetch all configured feed sources. Returns combined list of articles."""
    all_articles = []
    for source in FEED_SOURCES:
        all_articles.extend(fetch_feed(source))
    return all_articles
