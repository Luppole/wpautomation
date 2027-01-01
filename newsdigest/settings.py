"""Settings, from `newsdigest.toml` in the current folder or the ones that come with the program."""

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT = Path(__file__).with_name("default.toml")
LOCAL = Path("newsdigest.toml")
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


class SettingsError(Exception):
    """Something in the settings file has to be fixed by the user."""


@dataclass(frozen=True)
class Feed:
    name: str
    url: str


@dataclass(frozen=True)
class Category:
    key: str
    title: str
    feeds: tuple[Feed, ...]
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class Settings:
    categories: tuple[Category, ...]
    title: str = "News digest"
    hours: float = 24
    per_category: int = 12
    exclude: tuple[str, ...] = ()
    server: str = "smtp.gmail.com"
    port: int = 465
    time: str = "08:00"
    days: tuple[str, ...] = field(default=DAYS)


def load(path: Path | None = None) -> Settings:
    path = path or (LOCAL if LOCAL.exists() else DEFAULT)
    try:
        return read(tomllib.loads(path.read_text(encoding="utf-8")))
    except OSError as error:
        raise SettingsError(f"Can't read {path}: {error.strerror}.") from error
    except tomllib.TOMLDecodeError as error:
        raise SettingsError(f"{path} isn't valid TOML: {error}.") from error


def read(data: dict) -> Settings:
    categories = []
    for key, value in data.get("categories", {}).items():
        try:
            feeds = tuple(Feed(f["name"], f["url"]) for f in value["feeds"])
        except (KeyError, TypeError) as error:
            raise SettingsError(f"Every feed of [categories.{key}] needs name and url.") from error
        for feed in feeds:
            if not feed.url.startswith(("http://", "https://")):
                raise SettingsError(f"The address of {feed.name} has to start with https://.")
        categories.append(
            Category(key, value.get("title", key), feeds, tuple(value.get("keywords", ())))
        )
    if not categories:
        raise SettingsError("Add at least one [categories.…] section with feeds.")

    digest, email = data.get("digest", {}), data.get("email", {})
    known = {
        **{k: digest[k] for k in ("title", "hours", "per_category") if k in digest},
        **{k: email[k] for k in ("server", "port", "time") if k in email},
    }
    days = tuple(day.lower()[:3] for day in email.get("days", DAYS))
    if not re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", str(known.get("time", "08:00"))):
        raise SettingsError('`time` looks like "08:00".')
    if not days or set(days) - set(DAYS):
        raise SettingsError(f"`days` is a list of these: {', '.join(DAYS)}.")
    return Settings(tuple(categories), exclude=tuple(digest.get("exclude", ())), days=days, **known)
