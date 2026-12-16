"""Public discovery feeds. Fetch only configured endpoints, never article links."""

import concurrent.futures
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree as ET

FEEDS = {
    "Techmeme": "https://www.techmeme.com/feed.xml",
    "Hacker News via HNRSS": "https://hnrss.org/frontpage",
    "Google News US Tech": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-US&gl=US&ceid=US:en",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "TechCrunch": "https://techcrunch.com/feed/",
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "Rest of World": "https://restofworld.org/feed/",
    "IEEE Spectrum": "https://spectrum.ieee.org/feeds/feed.rss",
    "Apple": "https://www.apple.com/newsroom/rss-feed.rss",
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google": "https://blog.google/rss/",
    "GitHub Changelog": "https://github.blog/changelog/feed/",
    "NASA": "https://www.nasa.gov/feed/",
    "FTC": "https://www.ftc.gov/feeds/press-release.xml",
}


def parse(data, now, hours):
    if len(data) > 4_000_000 or b"<!DOCTYPE" in data.upper():
        raise ValueError("Oversized feed or forbidden DTD")
    root = ET.fromstring(data)
    for entry in root.findall(".//{*}item") + root.findall(".//{*}entry"):

        def field(key):
            return (entry.findtext("{*}" + key) or "").strip()

        title = field("title")
        url = field("link") or next(
            (
                l.get("href")
                for l in entry.findall("{*}link")
                if l.get("rel", "alternate") == "alternate"
            ),
            None,
        )
        if not title or not url or not url.startswith(("https://", "http://")):
            continue
        stamp = field("published") or field("pubDate") or field("updated")
        try:
            try:
                dt = datetime.fromisoformat(stamp)
            except ValueError:
                dt = parsedate_to_datetime(stamp)
            if dt.tzinfo and 0 <= (now - dt).total_seconds() <= hours * 3600:
                yield {
                    "title": title[:400],
                    "url": url,
                    "feed_time": dt.astimezone(timezone.utc).isoformat(),
                }
        except (ValueError, TypeError, OverflowError):
            continue


def discover(now, hours):
    def fetch(item):
        name, url = item
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "SlopNews/1.0 (+https://github.com/bitkojine/SlopNews)"
                },
            )
            with urllib.request.urlopen(req, timeout=12) as res:
                items = list(parse(res.read(4_000_001), now, hours))
            return name, items, None
        except Exception as exc:
            return name, [], str(exc)

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        return list(pool.map(fetch, FEEDS.items()))
