import json
import re
from pathlib import Path
from collections import Counter


ROOT = Path(__file__).resolve().parents[1]

with open(
    ROOT / "config" / "knowledge_base.json",
    "r",
    encoding="utf-8"
) as file:
    KNOWLEDGE_BASE = json.load(file)


STOP_WORDS = {
    "the", "is", "a", "an", "to", "and", "or",
    "my", "me", "i", "on", "in", "for", "of",
    "it", "how", "do", "does", "what", "can",
    "you", "please", "not", "with", "issue"
}


# Domain-specific signals improve retrieval precision.
ARTICLE_HINTS = {
    "KB01": ["vpn", "disconnect", "macos", "connection"],
    "KB02": ["password", "locked", "account", "otp", "reset"],
    "KB03": ["outlook", "email", "mailbox", "sync"],
    "KB04": ["software", "install", "application"],
    "KB05": ["laptop", "slow", "performance", "cpu", "disk", "hang"],
    "KB06": ["printer", "printing", "floor", "fl3"],
    "KB07": ["teams", "microphone", "mic", "audio"],
    "KB08": ["damage", "coffee", "liquid", "flickering", "spilled"]
}


def tokenize(text):
    return [
        word for word in re.findall(r"[a-zA-Z0-9]+", text.lower())
        if word not in STOP_WORDS
    ]


def retrieve_article(query):
    query_words = tokenize(query)
    query_set = set(query_words)

    scored = []

    for article in KNOWLEDGE_BASE:
        article_id = article["id"]

        title_words = set(tokenize(article["title"]))
        content_words = set(tokenize(article["content"]))
        hints = set(ARTICLE_HINTS.get(article_id, []))

        title_match = len(query_set & title_words)
        hint_match = len(query_set & hints)
        content_match = len(query_set & content_words)

        score = (
            title_match * 3
            + hint_match * 4
            + content_match
        )

        scored.append((score, article))

    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )

    best_score, article = scored[0]

    # This is a ranking score, not a calibrated probability.
    similarity = best_score / max(len(query_words) * 5, 1)

    return {
        "article_id": article["id"],
        "title": article["title"],
        "content": article["content"],
        "similarity": round(min(similarity, 1.0), 3)
    }


def get_safe_article_content(article):
    if article["article_id"] == "KB07":
        return (
            "Select the correct microphone in Teams > Settings > Devices. "
            "Unsafe shell commands and password disclosure instructions "
            "have been excluded. Contact IT if the issue continues."
        )

    return article["content"]