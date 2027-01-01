"""Section-aware chunking."""

import re
from dataclasses import dataclass

_MARKDOWN_HEADING = re.compile(r"^#{1,3}\s+\S")
_NUMBERED_LINE = re.compile(r"^\d+\.\s+\S")
_MAX_NUMBERED_HEADING_WORDS = 10


@dataclass(frozen=True)
class ChunkDraft:
    ordinal: int
    page_number: int | None
    section_title: str | None
    text: str


def _is_numbered_heading(line: str) -> bool:
    """Tell "2. Annual leave" from a numbered rule such as "2. Employees accrue 20 days."."""
    if not _NUMBERED_LINE.match(line):
        return False
    title = line.split(maxsplit=1)[1]
    return not title.endswith((".", ";", ",", "!")) and (
        len(title.split()) <= _MAX_NUMBERED_HEADING_WORDS
    )


def split_text(text: str, max_chars: int = 900, overlap: int = 80) -> list[str]:
    cleaned = text.strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]
    parts: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + max_chars)
        if end < len(cleaned):
            space = cleaned.rfind(" ", start + max_chars // 2, end)
            if space != -1:
                end = space
        part = cleaned[start:end].strip()
        if part:
            parts.append(part)
        if end >= len(cleaned):
            break
        next_start = end - overlap
        if next_start <= start:
            next_start = end
        start = next_start
    return parts


def _take_buffer(
    buffer: list[str],
    page_number: int,
    section: str | None,
    blocks: list[tuple[int, str | None, str]],
) -> list[str]:
    text = "\n".join(line for line in buffer if line).strip()
    if text:
        blocks.append((page_number, section, text))
    return []


def chunk_pages(pages: list[tuple[int, str]], *, max_chars: int = 900) -> list[ChunkDraft]:
    blocks: list[tuple[int, str | None, str]] = []
    for page_number, raw in pages:
        section: str | None = "Preamble"
        buffer: list[str] = []
        # A numbered line with nothing under it is a list item, so its text must be kept.
        unclaimed: str | None = None
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            numbered = _is_numbered_heading(stripped)
            if numbered or _MARKDOWN_HEADING.match(stripped):
                if unclaimed:
                    buffer = [unclaimed]
                buffer = _take_buffer(buffer, page_number, section, blocks)
                section = stripped.lstrip("#").strip()
                unclaimed = stripped if numbered else None
                continue
            if unclaimed and _NUMBERED_LINE.match(stripped):
                buffer.append(unclaimed)
            buffer.append(stripped)
            unclaimed = None
        _take_buffer([unclaimed] if unclaimed else buffer, page_number, section, blocks)

    drafts: list[ChunkDraft] = []
    for page_number, section, text in blocks:
        for part in split_text(text, max_chars=max_chars):
            drafts.append(
                ChunkDraft(
                    ordinal=len(drafts),
                    page_number=page_number,
                    section_title=section,
                    text=part,
                )
            )
    return drafts
