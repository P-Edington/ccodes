from config import SOURCE_MAP


def format_article(article: dict) -> str:
    """Format an article for Telegram (plain text with emoji)."""
    source = SOURCE_MAP.get(article["source_key"])
    emoji = source.emoji if source else "📰"
    name = source.name if source else article["source_key"]

    lines = [f"{emoji} {name}", ""]
    lines.append(f"📄 {article['title']}")
    lines.append("")

    if article.get("author"):
        lines.append(f"✍️ {article['author']}")
    if article.get("published"):
        lines.append(f"📅 {article['published']}")

    if article.get("summary"):
        lines.append("")
        lines.append(article["summary"])

    lines.append("")
    lines.append(f"🔗 전문 읽기\n{article['link']}")

    return "\n".join(lines)


def format_article_short(article: dict) -> str:
    """Compact format for /latest list view."""
    source = SOURCE_MAP.get(article["source_key"])
    emoji = source.emoji if source else "📰"
    date = article.get("published", "")
    date_str = f" ({date})" if date else ""

    return f"{emoji} {article['title']}{date_str}\n{article['link']}"
