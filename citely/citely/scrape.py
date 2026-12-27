"""Download the English FastAPI docs listed in the sitemap."""
import json
import re
import time
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

import requests

SITEMAP = "https://fastapi.tiangolo.com/sitemap.xml"
OUT = Path("data/pages.jsonl")
TRANSLATION = re.compile(r"^/[a-z]{2}(-[a-z]+)?/")


def english_urls(sitemap_xml: bytes) -> list[str]:
    root = ElementTree.fromstring(sitemap_xml)
    urls = [e.text.strip() for e in root.iter() if e.tag.endswith("loc")]
    return [u for u in urls if not TRANSLATION.match(urlparse(u).path)]


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    with requests.Session() as session, OUT.open("w", encoding="utf-8") as out:
        sitemap = session.get(SITEMAP, timeout=30)
        sitemap.raise_for_status()
        for url in english_urls(sitemap.content):
            try:
                page = session.get(url, timeout=30)
                page.raise_for_status()
            except requests.RequestException as error:
                print(f"skipped {url}: {error}")
                continue
            page.encoding = "utf-8"
            out.write(json.dumps({"url": url, "html": page.text}) + "\n")
            time.sleep(0.5)  # be polite to the server


if __name__ == "__main__":
    main()
