# News digest

Reads 13 Israeli news feeds at once and puts them on one page, without the repeats and the ads. It can also email you the day's stories every morning.

![A Hebrew news page with tabs for categories, followed topics, a search box and bookmarks](docs/page.png)

*The stories and sites in this picture are made up.*

## What it does

- Reads all feeds at the same time, in two or three seconds
- **Shows every story once.** When several sites write about the same thing, you get one headline with links to the others
- Tabs for news, business, technology and English, with search
- **Follow a topic.** Search for it and press the button. You see how many new stories it has, and it comes first in the email
- Makes a feed of your digest or of any search, for your feed reader
- Saves stories for later and remembers which ones you read
- Sends a daily email that starts with the stories that most sites have
- Filters by age, by keywords you want, and by words you don't
- Works in Hebrew and English, in light and dark, and on a phone

## Install

You need Python 3.11 or newer.

```bash
git clone https://github.com/Luppole/wpautomation.git
cd wpautomation
pip install .
```

## Use it

```bash
newsdigest web                       # the page above, at http://127.0.0.1:8090
newsdigest show                      # the headlines in the terminal
newsdigest show technology           # only one category
newsdigest follow space exploration  # or stop following it
newsdigest feed news.xml             # the digest as an Atom feed
newsdigest check                     # which feeds work right now
```

While the page is open, its feed is at `http://127.0.0.1:8090/feed.xml`. Add `?category=technology` or `?q=space` for a part of it.

For the email, copy `.env.example` to `.env` and fill in your address and password. Gmail needs an [app password](https://myaccount.google.com/apppasswords).

```bash
newsdigest send --preview mail.html  # look at it first
newsdigest send                      # send it now
newsdigest schedule                  # keep running and send it every morning
```

## Choose your own feeds

`newsdigest init` writes a `newsdigest.toml` in the current folder. It has all the settings:

```toml
[digest]
title = "My news"
hours = 24                       # only stories from the last day
per_category = 12                # at most this many per category in the email
exclude = ["sponsored"]          # leave out stories with these words

[email]
time = "08:00"
days = ["sun", "mon", "tue", "wed", "thu"]

[categories.space]
title = "Space"
keywords = ["nasa", "launch"]    # optional: only stories with one of these
feeds = [
    { name = "NASA", url = "https://www.nasa.gov/feed/" },
]
```

## How it works

| File | What it does |
| --- | --- |
| `feeds.py` | Downloads the feeds and turns them into clean stories |
| `digest.py` | Filters them and finds headlines about the same story |
| `web.py` | The page |
| `atom.py` | The feed |
| `mail.py` | The email and when it is due |
| `library.py` | The stories you read and saved, and the topics you follow |

Two headlines are about the same story when they share enough words. Hebrew glues short words like "in" and "the" to the next word, so the first letter is dropped from words where it can be one of those before they are compared. It is a simple rule that prefers to miss a match over joining two different stories.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## License

MIT
