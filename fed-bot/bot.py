import logging

from telegram.ext import ApplicationBuilder, CommandHandler

from config import BOT_TOKEN, POLL_INTERVAL_MINUTES, FEED_SOURCES
from database import init_db
from handlers import help_command, latest_command, source_command
from scheduler import poll_and_post

logging.basicConfig(
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN is not set. Create a .env file with BOT_TOKEN=your-token")
        return

    init_db()
    logger.info("Database initialized")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Register command handlers
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("start", help_command))
    app.add_handler(CommandHandler("latest", latest_command))

    # Register per-source commands from config
    for source in FEED_SOURCES:
        app.add_handler(CommandHandler(source.command, source_command))

    # Schedule periodic feed polling
    job_queue = app.job_queue
    job_queue.run_repeating(
        poll_and_post,
        interval=POLL_INTERVAL_MINUTES * 60,
        first=10,  # first run 10 seconds after startup
    )
    logger.info("Scheduled feed polling every %d minutes", POLL_INTERVAL_MINUTES)

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
