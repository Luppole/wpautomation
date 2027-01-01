from datetime import UTC, datetime, timedelta

import feedparser
import pytest

from newsdigest import atom, settings
from newsdigest.digest import Topic
from newsdigest.feeds import Result, Story
from newsdigest.library import Library
from newsdigest.web import ago, create_app

FEEDS = [{"name": "A", "url": "https://a"}, {"name": "Down", "url": "https://down"}]


@pytest.fixture
def library(tmp_path):
    return Library(tmp_path / "library.json")


@pytest.fixture
def client(library):
    chosen = settings.read({"categories": {"news": {"title": "News", "feeds": FEEDS}}})

    def fetch(categories, now):
        good, down = categories[0].feeds
        stories = (
            Story("New <i>bridge</i>", "https://a/1", "A", now),
            Story("Rain today", "https://a/2", "A", now - timedelta(hours=2)),
        )
        return [Result("news", good, stories), Result("news", down, problem="no answer")]

    return create_app(chosen, library, fetch).test_client()


def test_page_shows_stories_safely(client):
    page = client.get("/").text
    assert "New &lt;i&gt;bridge&lt;/i&gt;" in page
    assert "לפני שעתיים" in page
    assert "Down" in page


def test_search(client):
    page = client.get("/?q=RAIN").text
    assert "Rain today" in page and "bridge" not in page
    assert "ניקוי החיפוש" in client.get("/?q=snow").text


def test_saved_stories_stay(client, library):
    client.get("/")
    client.post("/save", data={"link": "https://a/2"})
    assert "Rain today" in client.get("/?category=saved").text
    assert "https://a/2" in Library(library.path).saved
    client.post("/save", data={"link": "https://a/2"})
    assert not Library(library.path).saved


def test_read_stories_are_remembered(client, library):
    client.get("/")
    client.post("/read", data={"link": "https://a/1"})
    client.post("/read", data={"link": "https://unknown"})
    assert list(Library(library.path).read) == ["https://a/1"]


def test_other_sites_cannot_change_anything(client, library):
    client.get("/")
    headers = {"Sec-Fetch-Site": "cross-site"}
    answer = client.post("/save", data={"link": "https://a/2"}, headers=headers)
    assert answer.status_code == 403 and not library.saved


def test_a_damaged_library_is_kept_aside(tmp_path):
    (tmp_path / "library.json").write_text("{broken")
    assert not Library(tmp_path / "library.json").saved
    assert (tmp_path / "library.damaged").read_text() == "{broken"


def test_ago():
    now = datetime(2026, 5, 4, 12, tzinfo=UTC)
    times = [0, 1, 30, 60, 300, 1500, 3000]
    assert [ago(now - timedelta(minutes=m), now) for m in times] == [
        "עכשיו", "לפני דקה", "לפני 30 דקות", "לפני שעה", "לפני 5 שעות", "אתמול", "לפני יומיים",
    ]


def test_followed_topics_show_what_is_unread(client, library):
    assert "מעקב אחרי ״<bdi>rain</bdi>״" in client.get("/?q=rain").text
    client.post("/follow", data={"topic": " rain "})
    assert Library(library.path).followed == ["rain"]
    assert "1 שלא נקראו" in client.get("/").text
    client.post("/read", data={"link": "https://a/2"})
    assert "שלא נקראו" not in client.get("/").text
    client.post("/follow", data={"topic": "RAIN"})
    assert library.followed == []


def test_following_has_limits(library):
    assert not library.toggle_followed("  ")
    for i in range(40):
        library.toggle_followed(f"{i} " + "x" * 100)
    assert len(library.followed) == 30
    assert max(map(len, library.followed)) == 60


def test_feed(client):
    answer = client.get("/feed.xml?q=bridge")
    assert answer.mimetype == "application/atom+xml"
    read = feedparser.parse(answer.data)
    assert read.feed.title == "News digest, bridge"
    assert [e.link for e in read.entries] == ["https://a/1"]
    assert len(feedparser.parse(client.get("/feed.xml?category=news").data).entries) == 2
    assert client.get("/feed.xml?category=nothing").status_code == 404


def test_a_feed_survives_strange_characters():
    now = datetime(2026, 5, 4, 12, tzinfo=UTC)
    topic = Topic(Story("A\x00\x0b & <b>", "https://a/?x=1&y=2", "A", now, "\ufffe ok"))
    entry = feedparser.parse(atom.write("News", [topic], now, "urn:x")).entries[0]
    assert (entry.link, entry.summary) == ("https://a/?x=1&y=2", "ok")
