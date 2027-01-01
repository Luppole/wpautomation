"""The digest as an email."""

import os
import smtplib
import ssl
from dataclasses import dataclass
from datetime import datetime, timedelta
from email.message import EmailMessage

from jinja2 import Environment, PackageLoader

from .digest import Section
from .settings import DAYS, Settings

templates = Environment(loader=PackageLoader("newsdigest"), autoescape=True, trim_blocks=True)


class MailError(Exception):
    """The email couldn't be sent, with a reason for the user."""


@dataclass(frozen=True)
class Account:
    sender: str
    password: str
    recipients: tuple[str, ...]


def account(environment=os.environ) -> Account:
    names = ("EMAIL_SENDER", "EMAIL_PASSWORD", "EMAIL_RECIPIENT")
    missing = [name for name in names if not environment.get(name)]
    if missing:
        raise MailError(f"Set {', '.join(missing)} in the environment or in a .env file.")
    sender, password, to = (environment[name] for name in names)
    return Account(sender, password, tuple(a.strip() for a in to.split(",") if a.strip()))


def read_env(text: str) -> dict[str, str]:
    """The NAME=value lines of a .env file."""
    values = {}
    for line in text.splitlines():
        name, equals, value = line.strip().partition("=")
        if equals and not name.startswith("#"):
            values[name.strip()] = value.strip().strip("\"'")
    return values


def compose(
    sections: list[Section], settings: Settings, to: Account, now: datetime
) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = f"{settings.title}, {now:%d.%m.%Y}"
    message["From"] = to.sender
    message["To"] = ", ".join(to.recipients)
    context = {"title": settings.title, "sections": sections, "now": now}
    message.set_content(templates.get_template("email.txt").render(context))
    message.add_alternative(templates.get_template("email.html").render(context), subtype="html")
    return message


def send(message: EmailMessage, settings: Settings, to: Account) -> None:
    secure = ssl.create_default_context()
    try:
        if settings.port == 465:
            server = smtplib.SMTP_SSL(settings.server, settings.port, timeout=30, context=secure)
        else:
            server = smtplib.SMTP(settings.server, settings.port, timeout=30)
        with server:
            if settings.port != 465:
                server.starttls(context=secure)
            server.login(to.sender, to.password)
            server.send_message(message)
    except smtplib.SMTPAuthenticationError as error:
        raise MailError(
            "The mail server refused the password. Gmail needs an app password: "
            "https://myaccount.google.com/apppasswords"
        ) from error
    except (OSError, smtplib.SMTPException) as error:
        raise MailError(f"The email wasn't sent: {error}") from error


def next_time(settings: Settings, now: datetime) -> datetime:
    """When the next email is due, in the time zone of `now`."""
    hour, minute = (int(part) for part in settings.time.split(":"))
    for ahead in range(8):
        day = now + timedelta(days=ahead)
        due = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if due > now and DAYS[due.weekday()] in settings.days:
            return due
    raise AssertionError("settings always have a day")
