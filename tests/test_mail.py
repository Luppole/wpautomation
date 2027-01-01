from datetime import UTC, datetime

import pytest

from newsdigest import mail, settings
from newsdigest.digest import Section, Topic
from newsdigest.feeds import Story

NOW = datetime(2026, 5, 4, 12)  # A Monday.
FEEDS = {"news": {"feeds": [{"name": "A", "url": "https://a"}]}}
ACCOUNT = mail.Account("me@example.com", "secret", ("a@example.com", "b@example.com"))


def test_account_says_what_is_missing():
    with pytest.raises(mail.MailError, match="EMAIL_PASSWORD, EMAIL_RECIPIENT"):
        mail.account({"EMAIL_SENDER": "me@example.com"})


def test_env_file():
    text = "# mail\nEMAIL_SENDER=me@example.com\nEMAIL_PASSWORD = \"ab=cd\"\nnothing"
    assert mail.read_env(text) == {"EMAIL_SENDER": "me@example.com", "EMAIL_PASSWORD": "ab=cd"}


def test_email_has_text_and_safe_html():
    first = Story("A <b>new</b> bridge", "https://a/1", "A", NOW.replace(tzinfo=UTC), "Short")
    other = Story("Bridge", "https://b/1", "B", NOW.replace(tzinfo=UTC))
    sections = [Section("news", "News", [Topic(first, [other])])]
    message = mail.compose(sections, settings.read({"categories": FEEDS}), ACCOUNT, NOW)
    text = message.get_body(("plain",)).get_content()
    page = message.get_body(("html",)).get_content()
    assert message["To"] == "a@example.com, b@example.com"
    assert "A <b>new</b> bridge\nA, B\nhttps://a/1" in text
    assert "A &lt;b&gt;new&lt;/b&gt; bridge" in page and 'href="https://b/1"' in page


@pytest.mark.parametrize(
    ("email", "due"),
    [
        ({"time": "13:30"}, datetime(2026, 5, 4, 13, 30)),
        ({"time": "08:00"}, datetime(2026, 5, 5, 8)),
        ({"time": "08:00", "days": ["mon"]}, datetime(2026, 5, 11, 8)),
        ({"time": "08:00", "days": ["Sunday", "fri"]}, datetime(2026, 5, 8, 8)),
    ],
)
def test_next_time(email, due):
    chosen = settings.read({"categories": FEEDS, "email": email})
    assert mail.next_time(chosen, NOW) == due
