"""The digest as a feed of its own, for any feed reader."""

import re
from datetime import datetime
from xml.etree import ElementTree as ET

from .digest import Topic

ATOM = "http://www.w3.org/2005/Atom"
MOST = 200
# XML has no way to write these, and some feeds have them in their text.
FORBIDDEN = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def write(title: str, topics: list[Topic], now: datetime, address: str) -> bytes:
    """An Atom feed with the newest stories first. `address` tells this feed from others."""
    ET.register_namespace("", ATOM)
    feed = ET.Element(f"{{{ATOM}}}feed")

    def add(parent: ET.Element, name: str, text: str = "", **attributes: str) -> ET.Element:
        made = ET.SubElement(parent, f"{{{ATOM}}}{name}", attributes)
        made.text = FORBIDDEN.sub("", text) or None
        return made

    newest = sorted(topics, key=lambda topic: topic.story.published, reverse=True)[:MOST]
    add(feed, "id", address)
    add(feed, "title", title)
    add(feed, "updated", (newest[0].story.published if newest else now).isoformat())
    for topic in newest:
        story = topic.story
        link = FORBIDDEN.sub("", story.link)
        entry = add(feed, "entry")
        add(entry, "id", link)
        add(entry, "title", story.title)
        add(entry, "link", href=link)
        add(entry, "updated", story.published.isoformat())
        sources = ", ".join([story.source, *(other.source for other in topic.also)])
        add(add(entry, "author"), "name", sources)
        if story.summary:
            add(entry, "summary", story.summary)
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True)
