"""What the reader did: the stories they read and the ones they saved for later."""

import json
import os
import threading
from datetime import datetime
from pathlib import Path

from .feeds import Story

KEEP_READ = 5000
MOST_FOLLOWED = 30
LONGEST_TOPIC = 60


def default_path() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or os.environ.get("APPDATA")
    return Path(base or Path.home() / ".local" / "share") / "newsdigest" / "library.json"


class Library:
    def __init__(self, path: Path | None = None):
        self.path = path or default_path()
        self.lock = threading.Lock()
        data = {}
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
            except ValueError:
                # Keep the damaged file, so that nothing is lost by writing a new one.
                self.path.replace(self.path.with_suffix(".damaged"))
        self.read: dict[str, None] = dict.fromkeys(data.get("read", []))
        self.saved: dict[str, Story] = {
            item["link"]: Story(**{**item, "published": datetime.fromisoformat(item["published"])})
            for item in data.get("saved", [])
        }
        self.followed: list[str] = list(data.get("followed", []))

    def mark_read(self, link: str) -> None:
        with self.lock:
            self.read.pop(link, None)
            self.read[link] = None
            for old in list(self.read)[:-KEEP_READ]:
                del self.read[old]
            self._write()

    def toggle_saved(self, story: Story) -> bool:
        """Saves a story or takes it off the list. True when it is saved now."""
        with self.lock:
            if story.link in self.saved:
                del self.saved[story.link]
            else:
                self.saved[story.link] = story
            self._write()
            return story.link in self.saved

    def toggle_followed(self, topic: str) -> bool:
        """Follows a topic or stops. True when it is followed now. Upper case doesn't matter."""
        topic = " ".join(topic.split())[:LONGEST_TOPIC]
        with self.lock:
            others = [t for t in self.followed if t.lower() != topic.lower()]
            add = len(others) == len(self.followed) and bool(topic)
            if add and len(others) >= MOST_FOLLOWED:
                return False
            self.followed = [*others, topic] if add else others
            self._write()
            return add

    def follows(self, topic: str) -> bool:
        return topic.lower() in (t.lower() for t in self.followed)

    def _write(self) -> None:
        saved = [{**vars(s), "published": s.published.isoformat()} for s in self.saved.values()]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fresh = self.path.with_suffix(".new")
        data = {"read": list(self.read), "saved": saved, "followed": self.followed}
        text = json.dumps(data, ensure_ascii=False, indent=1)
        fresh.write_text(text, encoding="utf-8")
        fresh.replace(self.path)
