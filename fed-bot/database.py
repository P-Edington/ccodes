import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "fed_articles.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS articles (
            guid TEXT UNIQUE,
            source_key TEXT NOT NULL,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            author TEXT,
            published TEXT,
            summary TEXT,
            posted_to_channel INTEGER DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


def insert_article(article: dict) -> bool:
    """Insert an article. Returns True if newly inserted, False if duplicate."""
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT OR IGNORE INTO articles
                (guid, source_key, title, link, author, published, summary, posted_to_channel)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (
                article["guid"],
                article["source_key"],
                article["title"],
                article["link"],
                article.get("author"),
                article.get("published"),
                article.get("summary"),
            ),
        )
        conn.commit()
        return conn.total_changes > 0
    finally:
        conn.close()


def get_unposted_articles():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM articles WHERE posted_to_channel = 0 ORDER BY published ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mark_as_posted(guid: str):
    conn = get_connection()
    conn.execute(
        "UPDATE articles SET posted_to_channel = 1 WHERE guid = ?", (guid,)
    )
    conn.commit()
    conn.close()


def get_latest_articles(source_key: str = None, limit: int = 5):
    conn = get_connection()
    if source_key:
        rows = conn.execute(
            "SELECT * FROM articles WHERE source_key = ? ORDER BY published DESC LIMIT ?",
            (source_key, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM articles ORDER BY published DESC LIMIT ?", (limit,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
