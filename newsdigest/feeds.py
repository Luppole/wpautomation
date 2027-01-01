"""Downloads feeds and reads the stories in them."""

import html
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime

import feedparser

from .settings import Category, Feed

TIMEOUT = 15
LARGEST = 10 * 1024 * 1024
SUMMARY = 280


@dataclass(frozen=True)
class Story:
    title: str
    link: str
    source: str
    published: datetime
    summary: str = ""


@dataclass(frozen=True)
class Result:
    """What came back from one feed: its stories, or why there are none."""

    category: str
    feed: Feed
    stories: tuple[Story, ...] = ()
    problem: str = ""


def download(url: str) -> bytes:
    request = urllib.request.Request(  # noqa: S310 - settings only allow http and https
        url, headers={"User-Agent": "Mozilla/5.0 (compatible; newsdigest/2.0)"}
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310
        return response.read(LARGEST)


def plain(text: str, limit: int | None = None) -> str:
    """Text without markup, cut at a word."""
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = " ".join(text.split())
    if limit and len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0].rstrip(" ,.;:-") + "…"
    return text


def parse(content: bytes, feed: Feed, now: datetime) -> tuple[Story, ...]:
    stories = []
    for entry in feedparser.parse(content).entries:
        title, link = plain(entry.get("title", "")), entry.get("link", "")
        if not title or not link.startswith(("http://", "https://")):
            continue
        parsed = entry.get("published_parsed") or entry.get("updated_parsed")
        published = datetime(*parsed[:6], tzinfo=UTC) if parsed else now
        summary = plain(entry.get("summary", ""), SUMMARY)
        if summary == title:
            summary = ""
        # Some sites write their local time as if it were UTC, which ends up in the future.
        stories.append(Story(title, link, feed.name, min(published, now), summary))
    return tuple(stories)


def read_feed(
    category: str, feed: Feed, now: datetime, get: Callable[[str], bytes] = download
) -> Result:
    try:
        stories = parse(get(feed.url), feed, now)
    except urllib.error.HTTPError as error:
        return Result(category, feed, problem=f"the site answered {error.code}")
    except (OSError, ValueError) as error:
        return Result(category, feed, problem=str(getattr(error, "reason", error)) or "no answer")
    return Result(category, feed, stories, "" if stories else "there are no stories there")


def read_all(
    categories: tuple[Category, ...], now: datetime, get: Callable[[str], bytes] = download
) -> list[Result]:
    """All feeds at the same time, in the order of the settings."""
    jobs = [(category.key, feed) for category in categories for feed in category.feeds]
    with ThreadPoolExecutor(max_workers=16) as pool:
        return list(pool.map(lambda job: read_feed(*job, now, get), jobs))
