"""Chooses the stories: recent ones, without ads, and every story only once."""

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .feeds import Result, Story
from .settings import Settings

# Two headlines are about one story when they share this many words, and this part of the shorter.
ALIKE = ((4, 0.5), (3, 0.75))
PREFIXES = "והבלמשכ"


@dataclass
class Topic:
    """One story, and the other sites that have it too."""

    story: Story
    also: list[Story] = field(default_factory=list)


@dataclass(frozen=True)
class Section:
    key: str
    title: str
    topics: list[Topic]


def words(text: str) -> frozenset[str]:
    """The words of a headline that say what it is about.

    Hebrew glues words like "in" and "the" to the next one, so the first letter of a long word is
    dropped when it can be one of those. It is done to every headline, so they still compare well.
    """
    found = re.findall(r"\w+", re.sub(r"[\"'״׳’]", "", text.lower()))
    return frozenset(
        w[1:] if len(w) > 4 and w[0] in PREFIXES else w for w in found if len(w) > 2
    )


def alike(one: frozenset[str], other: frozenset[str]) -> bool:
    shared, shorter = len(one & other), min(len(one), len(other))
    return any(shared >= count and shared >= part * shorter for count, part in ALIKE)


def group(stories: list[Story]) -> list[Topic]:
    """Newest first. The same story from another site is attached to the newest one."""
    topics: list[tuple[Topic, frozenset[str]]] = []
    links = set()
    for story in sorted(stories, key=lambda s: s.published, reverse=True):
        if story.link in links:
            continue
        links.add(story.link)
        about = words(story.title)
        for topic, topic_words in topics:
            if story.title == topic.story.title or alike(about, topic_words):
                if story.source not in {topic.story.source, *(s.source for s in topic.also)}:
                    topic.also.append(story)
                    break
                if story.title == topic.story.title:
                    break
        else:
            topics.append((Topic(story), about))
    return [topic for topic, _ in topics]


def mentions(story: Story, terms: tuple[str, ...]) -> bool:
    text = f"{story.title} {story.summary}".lower()
    return any(term.lower() in text for term in terms)


def build(results: list[Result], settings: Settings, now: datetime) -> list[Section]:
    oldest = now - timedelta(hours=settings.hours)
    sections = []
    for category in settings.categories:
        stories = [
            story
            for result in results
            if result.category == category.key
            for story in result.stories
            if story.published >= oldest
            and not mentions(story, settings.exclude)
            and (not category.keywords or mentions(story, category.keywords))
        ]
        sections.append(Section(category.key, category.title, group(stories)))
    return sections


def search(topics: list[Topic], term: str) -> list[Topic]:
    """The topics with this text in the headline, the summary or the name of the site."""
    term = term.lower()
    return [
        t for t in topics if term in f"{t.story.title} {t.story.summary} {t.story.source}".lower()
    ]


def followed_first(sections: list[Section], terms: list[str], title: str) -> list[Section]:
    """A section with the stories about followed topics, which then leave the other sections."""
    links = {
        topic.story.link
        for section in sections
        for term in terms
        for topic in search(section.topics, term)
    }
    chosen, seen, others = [], set(), []
    for section in sections:
        for topic in section.topics:
            # The same story can be in two categories.
            if topic.story.link in links - seen:
                seen.add(topic.story.link)
                chosen.append(topic)
        left = [topic for topic in section.topics if topic.story.link not in links]
        others.append(Section(section.key, section.title, left))
    chosen.sort(key=lambda topic: topic.story.published, reverse=True)
    return [Section("followed", title, chosen), *others] if chosen else others


def highlights(sections: list[Section], limit: int) -> list[Section]:
    """For the email: stories that several sites have come first, then the newest ones."""
    return [
        Section(s.key, s.title, sorted(s.topics, key=lambda t: -len(t.also))[:limit])
        for s in sections
        if s.topics
    ]
