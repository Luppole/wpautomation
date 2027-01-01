"""The digest as a page on your own computer."""

import threading
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from flask import Flask, abort, redirect, render_template, request, url_for

from .digest import Section, Topic, build
from .feeds import Result, read_all
from .library import Library
from .settings import Settings

FRESH = timedelta(minutes=10)


class News:
    """The sections, read again when they are older than ten minutes."""

    def __init__(self, settings: Settings, fetch: Callable = read_all):
        self.settings, self.fetch = settings, fetch
        self.lock = threading.Lock()
        self.at: datetime | None = None
        self.sections: list[Section] = []
        self.failed: list[Result] = []

    def get(self, again: bool = False) -> list[Section]:
        with self.lock:
            now = datetime.now(UTC)
            if again or self.at is None or now - self.at > FRESH:
                results = self.fetch(self.settings.categories, now)
                self.failed = [r for r in results if r.problem]
                self.sections = build(results, self.settings, now)
                self.at = now
            return self.sections

    def story(self, link: str):
        for section in self.sections:
            for topic in section.topics:
                for story in (topic.story, *topic.also):
                    if story.link == link:
                        return story
        return None


def ago(then: datetime, now: datetime) -> str:
    """How long ago, in Hebrew."""
    minutes = int((now - then).total_seconds() // 60)
    if minutes < 1:
        return "עכשיו"
    if minutes < 60:
        return "לפני דקה" if minutes == 1 else f"לפני {minutes} דקות"
    hours = minutes // 60
    if hours < 24:
        return {1: "לפני שעה", 2: "לפני שעתיים"}.get(hours, f"לפני {hours} שעות")
    days = hours // 24
    return {1: "אתמול", 2: "לפני יומיים"}.get(days, f"לפני {days} ימים")


def create_app(settings: Settings, library: Library, fetch: Callable = read_all) -> Flask:
    app = Flask(__name__)
    news = News(settings, fetch)

    @app.before_request
    def only_from_here():
        # Other sites must not be able to change the lists, so a change has to come from this page.
        site = request.headers.get("Sec-Fetch-Site", "same-origin")
        if request.method == "POST" and site not in ("same-origin", "none"):
            abort(403)

    @app.get("/")
    def page():
        sections = news.get()
        chosen, query = request.args.get("category", ""), request.args.get("q", "").strip()
        saved = chosen == "saved"
        if saved:
            topics = [Topic(story) for story in reversed(library.saved.values())]
        else:
            topics = [t for s in sections if chosen in ("", s.key) for t in s.topics]
            topics.sort(key=lambda topic: topic.story.published, reverse=True)
        if query:
            found = query.lower()
            topics = [
                t
                for t in topics
                if found in f"{t.story.title} {t.story.summary} {t.story.source}".lower()
            ]
        now = datetime.now(UTC)
        return render_template(
            "page.html",
            title=settings.title, sections=sections, topics=topics, chosen=chosen, query=query,
            library=library, failed=news.failed, ago=lambda then: ago(then, now), at=news.at,
        )

    @app.post("/refresh")
    def refresh():
        news.get(again=True)
        return redirect(url_for("page", category=request.form.get("category") or None))

    @app.post("/read")
    def read():
        if story := news.story(request.form.get("link", "")):
            library.mark_read(story.link)
        return "", 204

    @app.post("/save")
    def save():
        link = request.form.get("link", "")
        story = library.saved.get(link) or news.story(link)
        if not story:
            abort(404)
        library.toggle_saved(story)
        if request.headers.get("X-Requested-With"):
            return "", 204
        return redirect(request.referrer or url_for("page"))

    return app
