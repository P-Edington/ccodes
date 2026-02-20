import logging

from telegram import Update
from telegram.ext import ContextTypes

from config import FEED_SOURCES, SOURCE_MAP
from database import get_latest_articles
from formatter import format_article_short

logger = logging.getLogger(__name__)

HELP_TEXT = """📡 *FED Research Bot*

미국 연방준비은행 리서치 피드를 한 곳에서 확인하세요.

*명령어:*
/latest — 최신 기사 (전체)
/nyfed — 뉴욕 연준
/sffed — 샌프란시스코 연준
/stlfed — 세인트루이스 연준
/help — 도움말

봇은 30분마다 자동으로 새 기사를 확인합니다.
"""


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


async def latest_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    articles = get_latest_articles(limit=10)
    if not articles:
        await update.message.reply_text("아직 수집된 기사가 없습니다. 잠시 후 다시 시도해 주세요.")
        return
    header = "📰 최신 FED 리서치 기사\n\n"
    body = "\n\n".join(format_article_short(a) for a in articles)
    await update.message.reply_text(header + body, disable_web_page_preview=True)


async def source_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generic handler for per-source commands (/nyfed, /sffed, /stlfed)."""
    cmd = update.message.text.strip("/").split("@")[0]
    source = SOURCE_MAP.get(cmd)
    if not source:
        await update.message.reply_text("알 수 없는 명령어입니다.")
        return

    articles = get_latest_articles(source_key=source.key, limit=5)
    if not articles:
        await update.message.reply_text(f"{source.emoji} {source.name}\n\n수집된 기사가 없습니다.")
        return

    header = f"{source.emoji} {source.name}\n\n"
    body = "\n\n".join(format_article_short(a) for a in articles)
    await update.message.reply_text(header + body, disable_web_page_preview=True)
