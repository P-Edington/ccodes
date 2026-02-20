import logging

from telegram.ext import ContextTypes

from config import FEED_SOURCES, CHANNEL_ID
from database import insert_article, get_unposted_articles, mark_as_posted
from feeds import fetch_feed
from formatter import format_article

logger = logging.getLogger(__name__)


async def poll_and_post(context: ContextTypes.DEFAULT_TYPE):
    """Periodic job: fetch all feeds, store new articles, post to channel."""
    logger.info("Starting scheduled feed poll")

    # Fetch and store new articles
    new_count = 0
    for source in FEED_SOURCES:
        articles = fetch_feed(source)
        for article in articles:
            if insert_article(article):
                new_count += 1

    logger.info("Found %d new articles", new_count)

    if not CHANNEL_ID:
        logger.warning("CHANNEL_ID not set, skipping channel posting")
        return

    # Post unposted articles to channel (oldest first)
    unposted = get_unposted_articles()
    for article in unposted:
        try:
            text = format_article(article)
            await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=text,
                disable_web_page_preview=False,
            )
            mark_as_posted(article["guid"])
            logger.info("Posted to channel: %s", article["title"])
        except Exception as e:
            logger.error("Failed to post article %s: %s", article["guid"], e)
            break  # stop on first failure to avoid flooding errors
