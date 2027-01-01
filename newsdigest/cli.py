"""The `newsdigest` command."""

import argparse
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from . import mail, settings
from .digest import build, highlights
from .feeds import read_all
from .library import Library


def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(prog="newsdigest")
    main.description = "Reads many news feeds at once and makes one page or one email of them."
    main.add_argument("--settings", type=Path, help="settings file (default: newsdigest.toml here)")
    commands = main.add_subparsers(dest="command", required=True, metavar="command")
    web = commands.add_parser("web", help="read the news on a page in your browser")
    web.add_argument("--port", type=int, default=8090)
    show = commands.add_parser("show", help="print the digest here")
    show.add_argument("category", nargs="?", help="only this category")
    send = commands.add_parser("send", help="email the digest now")
    send.add_argument("--preview", type=Path, metavar="FILE", help="write it to a file instead")
    commands.add_parser("schedule", help="keep running and email the digest at the set time")
    commands.add_parser("check", help="see which feeds work")
    commands.add_parser("init", help="make a newsdigest.toml that you can change")
    return main


def sections(chosen: settings.Settings, now: datetime):
    results = read_all(chosen.categories, now)
    for result in results:
        if result.problem:
            print(f"No stories from {result.feed.name}: {result.problem}", file=sys.stderr)
    return highlights(build(results, chosen, now), chosen.per_category)


def show(chosen: settings.Settings, only: str | None) -> int:
    keys = [category.key for category in chosen.categories]
    if only and only not in keys:
        raise settings.SettingsError(f"There is no category {only}. Choose from {', '.join(keys)}.")
    for section in sections(chosen, datetime.now(UTC)):
        if only in (None, section.key):
            print(f"\n{section.title}")
            for topic in section.topics:
                sources = ", ".join([topic.story.source, *(s.source for s in topic.also)])
                print(f"  {topic.story.title}\n    {sources}  {topic.story.link}")
    return 0


def send(chosen: settings.Settings, preview: Path | None = None) -> int:
    nobody = mail.Account("you@example.com", "", ("you@example.com",))
    to = nobody if preview else mail.account()
    found = sections(chosen, datetime.now(UTC))
    if not found:
        print("There are no stories to send.", file=sys.stderr)
        return 1
    message = mail.compose(found, chosen, to, datetime.now())
    if preview:
        preview.write_text(message.get_body(("html",)).get_content(), encoding="utf-8")
        print(f"Wrote {preview}.")
    else:
        mail.send(message, chosen, to)
        print(f"Sent to {', '.join(to.recipients)}.")
    return 0


def schedule(chosen: settings.Settings) -> int:
    mail.account()  # Complain about a missing password now and not tomorrow morning.
    while True:
        due = mail.next_time(chosen, datetime.now())
        print(f"The next digest goes out on {due:%A at %H:%M}. Press Ctrl+C to stop.", flush=True)
        # In short naps, so that it is still on time after the computer was asleep.
        while (left := (due - datetime.now()).total_seconds()) > 0:
            time.sleep(min(left, 30))
        try:
            send(chosen)
        except mail.MailError as error:
            print(error, file=sys.stderr)


def check(chosen: settings.Settings) -> int:
    results = read_all(chosen.categories, datetime.now(UTC))
    for result in results:
        state = "FAIL" if result.problem else "ok"
        found = result.problem or f"{len(result.stories)} stories"
        print(f"{state:4}  {result.category}: {result.feed.name}, {found}")
    return int(any(result.problem for result in results))


def init() -> int:
    if settings.LOCAL.exists():
        raise settings.SettingsError(f"{settings.LOCAL} is already here.")
    settings.LOCAL.write_bytes(settings.DEFAULT.read_bytes())
    print(f"Wrote {settings.LOCAL}. Change the feeds in it, then run `newsdigest check`.")
    return 0


def web(chosen: settings.Settings, port: int) -> int:
    from .web import create_app

    print(f"Open http://127.0.0.1:{port} in your browser. Press Ctrl+C to stop.", flush=True)
    create_app(chosen, Library()).run(port=port, threaded=True)
    return 0


def main(arguments: list[str] | None = None) -> int:
    options = parser().parse_args(arguments)
    if Path(".env").exists():
        for name, value in mail.read_env(Path(".env").read_text(encoding="utf-8")).items():
            os.environ.setdefault(name, value)
    try:
        if options.command == "init":
            return init()
        chosen = settings.load(options.settings)
        match options.command:
            case "web":
                return web(chosen, options.port)
            case "show":
                return show(chosen, options.category)
            case "send":
                return send(chosen, options.preview)
            case "schedule":
                return schedule(chosen)
            case _:
                return check(chosen)
    except (settings.SettingsError, mail.MailError) as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0
