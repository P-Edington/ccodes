import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHANNEL_ID = os.getenv("CHANNEL_ID", "")

POLL_INTERVAL_MINUTES = 30
SUMMARY_MAX_LENGTH = 200


@dataclass
class FeedSource:
    key: str
    name: str
    feed_url: str
    command: str
    emoji: str


FEED_SOURCES = [
    FeedSource(
        key="nyfed",
        name="뉴욕 연준 | Liberty Street Economics",
        feed_url="https://libertystreeteconomics.newyorkfed.org/feed/",
        command="nyfed",
        emoji="🏦",
    ),
    FeedSource(
        key="sffed",
        name="샌프란시스코 연준 | Economic Letter",
        feed_url="https://www.frbsf.org/economic-research/economic-letter-rss-feed/",
        command="sffed",
        emoji="🌉",
    ),
    FeedSource(
        key="stlfed",
        name="세인트루이스 연준 | Research Blog",
        feed_url="https://www.stlouisfed.org/rss/page%20resources/publications/blog-entries",
        command="stlfed",
        emoji="🏛️",
    ),
]

SOURCE_MAP = {s.key: s for s in FEED_SOURCES}
