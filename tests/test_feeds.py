import urllib.error
from datetime import UTC, datetime

from newsdigest import settings
from newsdigest.feeds import parse, plain, read_all
from newsdigest.settings import Feed

NOW = datetime(2026, 5, 4, 12, tzinfo=UTC)
RSS = """<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>A</title>
<item><title>גשר חדש &amp;quot;נפתח&amp;quot;</title><link>https://a/1</link>
<pubDate>Mon, 04 May 2026 13:00:00 +0300</pubDate>
<description>&lt;img src="x"&gt;&lt;b&gt;Hello&lt;/b&gt; world</description></item>
<item><title>From the future</title><link>https://a/2</link>
<pubDate>Mon, 04 May 2026 14:30:00 GMT</pubDate></item>
<item><title>Bad link</title><link>javascript:alert(1)</link></item>
<item><link>https://a/4</link></item>
</channel></rss>""".encode()


def test_stories_are_read_from_a_feed():
    first, second = parse(RSS, Feed("A", "https://a"), NOW)
    assert first.title == 'גשר חדש "נפתח"'
    assert first.summary == "Hello world"
    assert first.published == datetime(2026, 5, 4, 10, tzinfo=UTC)
    assert second.published == NOW


def test_long_summaries_end_at_a_word():
    assert plain("one two, three", 9) == "one two…"


def test_one_broken_feed_does_not_stop_the_others():
    def get(url):
        if url == "https://down":
            raise urllib.error.HTTPError(url, 403, "Forbidden", None, None)
        return RSS if url == "https://a" else b"<html>A page</html>"

    feeds = [{"name": n, "url": f"https://{n}"} for n in ("down", "a", "page")]
    chosen = settings.read({"categories": {"news": {"feeds": feeds}}})
    down, good, page = read_all(chosen.categories, NOW, get)
    assert "403" in down.problem
    assert len(good.stories) == 2 and not good.problem
    assert page.problem
