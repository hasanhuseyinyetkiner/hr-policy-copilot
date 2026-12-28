"""Shared tokenizer for indexing and queries."""

import re

_TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

STOPWORDS = frozenset(
    {
        "a",
        "an",
        "the",
        "of",
        "and",
        "or",
        "to",
        "for",
        "in",
        "on",
        "at",
        "by",
        "with",
        "from",
        "is",
        "are",
        "was",
        "were",
        "be",
        "as",
        "that",
        "this",
        "it",
        "its",
        "if",
        "not",
        "no",
        "do",
        "does",
        "how",
        "what",
        "when",
        "where",
        "who",
        "which",
        "many",
        "much",
        "per",
        "our",
        "their",
        "they",
        "we",
        "you",
        "your",
        "each",
        "must",
        "can",
        "about",
        "into",
        "than",
        "then",
        "also",
        "any",
        "all",
    }
)


# Words that carry the question's phrasing rather than its topic. They stay in the
# index; only the full-coverage check ignores them.
QUESTION_FILLER = frozenset(
    {
        "am",
        "could",
        "gets",
        "get",
        "give",
        "given",
        "got",
        "had",
        "happen",
        "happens",
        "has",
        "have",
        "im",
        "long",
        "me",
        "my",
        "need",
        "often",
        "should",
        "soon",
        "take",
        "there",
        "us",
        "used",
        "want",
        "will",
        "would",
    }
)


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for raw in _TOKEN.findall(text.lower()):
        if raw in STOPWORDS:
            continue
        if len(raw) < 2 and not raw.isdigit():
            continue
        tokens.append(raw)
    return tokens


def unique_tokens(text: str) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for token in tokenize(text):
        if token in seen:
            continue
        seen.add(token)
        ordered.append(token)
    return ordered


def _singular(token: str) -> str:
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def covers_question(question: str, text: str) -> bool:
    """True when every topic word of the question occurs in the text."""
    topic = {_singular(token) for token in tokenize(question) if token not in QUESTION_FILLER}
    return bool(topic) and topic <= {_singular(token) for token in tokenize(text)}
