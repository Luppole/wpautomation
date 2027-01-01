from datetime import UTC, datetime, timedelta

import pytest

from newsdigest import settings
from newsdigest.digest import Section, alike, build, followed_first, group, highlights, words
from newsdigest.feeds import Result, Story

NOW = datetime(2026, 5, 4, 12, tzinfo=UTC)


def story(title, source="A", hours=1, link=None, summary=""):
    link = link or f"https://{source}/{title}"
    return Story(title, link, source, NOW - timedelta(hours=hours), summary)


def one_category(**more):
    feeds = [{"name": "A", "url": "https://a"}]
    return settings.read({"digest": more, "categories": {"news": {"feeds": feeds}}})


@pytest.mark.parametrize(
    ("one", "other", "same"),
    [
        ("הרכבת הקלה בתל אביב תושבת ליומיים", "יומיים בלי הרכבת הקלה: תושבת בתל אביב", True),
        ("New bridge opens in Haifa after delay", "Haifa: new bridge opens", True),
        ("תל אביב: הסכם ב-752 מיליון שקל", "עיריית תל אביב תשלם קנס של כרבע מיליון שקל", False),
        ("Bridge opens", "Bridge opens", False),
    ],
)
def test_headlines_about_the_same_story(one, other, same):
    assert alike(words(one), words(other)) is same


def test_the_same_story_from_other_sites_is_shown_once():
    topics = group([
        story("Haifa: new bridge opens", "B", hours=2),
        story("New bridge opens in Haifa after delay", "A", hours=1),
        story("Something else entirely happened", "A", hours=3),
    ])
    assert [t.story.source for t in topics] == ["A", "A"]
    assert [s.source for s in topics[0].also] == ["B"]


def test_a_story_that_a_site_repeats_is_dropped():
    assert len(group([story("Rain today"), story("Rain today", link="https://a/2")])) == 1


def test_old_stories_and_ads_are_left_out():
    found = [story("Fresh"), story("Old", hours=30), story("Nice", summary="Sponsored content")]
    feed = one_category().categories[0].feeds[0]
    sections = build([Result("news", feed, tuple(found))], one_category(exclude=["sponsored"]), NOW)
    assert [t.story.title for t in sections[0].topics] == ["Fresh"]


def test_keywords_choose_stories():
    feeds = [{"name": "A", "url": "https://a"}]
    chosen = settings.read({"categories": {"news": {"feeds": feeds, "keywords": ["rain"]}}})
    result = Result("news", chosen.categories[0].feeds[0], (story("Rain today"), story("Sun")))
    assert [t.story.title for t in build([result], chosen, NOW)[0].topics] == ["Rain today"]


def test_the_email_starts_with_what_many_sites_have():
    topics = [
        story("Newest thing of all"),
        story("New bridge opens in Haifa after delay", "A", hours=2),
        story("Haifa: new bridge opens", "B", hours=3),
    ]
    result = Result("news", one_category().categories[0].feeds[0], tuple(topics))
    [section] = highlights(build([result], one_category(), NOW), 1)
    assert section.topics[0].story.title.startswith("New bridge")


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"categories": {"news": {"feeds": [{"name": "A"}]}}},
        {"categories": {"news": {"feeds": [{"name": "A", "url": "file:///etc/passwd"}]}}},
        {"categories": {"news": {"feeds": []}}, "email": {"days": ["someday"]}},
        {"categories": {"news": {"feeds": []}}, "email": {"time": "25:00"}},
    ],
)
def test_wrong_settings_are_explained(data):
    with pytest.raises(settings.SettingsError):
        settings.read(data)


def test_the_settings_that_come_with_it_are_right():
    assert len(settings.load(settings.DEFAULT).categories) == 4


def test_followed_topics_come_first_and_only_once():
    bridge, rain = story("Bridge opens", hours=3), story("Rain in Haifa", hours=1)
    other = story("Bridge closes", hours=2)
    sections = [
        Section("news", "News", group([bridge, rain])),
        Section("local", "Local", group([bridge, other])),
    ]
    found = followed_first(sections, ["bridge", "opens"], "Yours")
    assert [s.title for s in found] == ["Yours", "News", "Local"]
    assert [t.story for t in found[0].topics] == [other, bridge]
    assert [[t.story for t in s.topics] for s in found[1:]] == [[rain], []]
    assert followed_first(sections, ["snow"], "Yours") == sections
