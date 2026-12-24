"""Codex recent chat list with a three-row minimum."""
import re

MARKER = b'header.recentTasks.seeAll",defaultMessage'
LIMIT = re.compile(rb'\.slice\(0,Math\.max\(([1-9][0-9]*),[\w$]+\.length\)\)')


def _match(content):
    if content.count(MARKER) != 1:
        return None
    end = content.index(MARKER)
    hits = list(LIMIT.finditer(content, max(0, end - 2200), end))
    if len(hits) != 1:
        return None
    start = hits[0].start()
    if b"hasUnreadTurn" not in content[max(0, start - 700):start]:
        return None
    return hits[0]


def detect(content: bytes) -> bool:
    return _match(content) is not None


def current(content: bytes) -> int:
    hit = _match(content)
    if not hit:
        raise ValueError("Unrecognized chat list")
    return int(hit[1])


def apply(content: bytes, limit: int) -> bytes:
    hit = _match(content)
    if not hit:
        raise ValueError("Unrecognized chat list")
    start, stop = hit.span(1)
    return content[:start] + str(limit).encode() + content[stop:]


def original(content: bytes) -> bytes:
    return apply(content, 3)
