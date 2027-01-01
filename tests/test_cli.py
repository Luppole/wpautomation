from datetime import timedelta

import feedparser
import pytest

from newsdigest import cli
from newsdigest.feeds import Result, Story

SETTINGS = """
[categories.news]
title = "News"
feeds = [{ name = "A", url = "https://a" }]
[categories.sport]
title = "Sport"
feeds = [{ name = "B", url = "https://b" }]
"""


@pytest.fixture(autouse=True)
def here(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    (tmp_path / "newsdigest.toml").write_text(SETTINGS)

    def read_all(categories, now):
        news, sport = categories
        both = Story("Marathon closes roads", "https://a/1", "A", now - timedelta(hours=1))
        final = Story("The final is tonight", "https://b/2", "B", now)
        return [
            Result("news", news.feeds[0], (both,)),
            Result("sport", sport.feeds[0], (both, final)),
        ]

    monkeypatch.setattr(cli, "read_all", read_all)
    return tmp_path


def test_feed_file(here, capsys):
    assert cli.main(["feed", "all.xml"]) == 0
    assert "Wrote 2 stories" in capsys.readouterr().out
    assert cli.main(["feed", "sport.xml", "--category", "sport"]) == 0
    read = feedparser.parse((here / "sport.xml").read_bytes())
    assert read.feed.title == "News digest, Sport"
    assert cli.main(["feed", "x.xml", "--category", "nothing"]) == 1


def test_followed_topics_lead_the_email(here, capsys):
    assert cli.main(["follow", "the", "final"]) == 0
    assert cli.main(["send", "--preview", "mail.html"]) == 0
    page = (here / "mail.html").read_text(encoding="utf-8")
    assert page.index("הנושאים שלך") < page.index("The final is tonight") < page.index("Marathon")
    assert page.count("The final is tonight") == 1
    cli.main(["follow", "The final"])
    assert "You don't follow any topics yet." in capsys.readouterr().out
