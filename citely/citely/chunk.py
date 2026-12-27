"""Split a documentation page into one chunk per heading section."""
from bs4 import BeautifulSoup

HEADINGS = {"h1", "h2", "h3"}
BLOCKS = ["h1", "h2", "h3", "h4", "p", "pre", "li", "table"]
MAX_CHARS = 1500


def chunk_page(html: str, url: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    article = soup.find("article") or soup
    chunks, lines, title, anchor = [], [], "", ""

    def flush() -> None:
        if lines:
            link = f"{url}#{anchor}" if anchor else url
            chunks.append({"title": title, "url": link, "text": "\n".join(lines)})
            lines.clear()

    for tag in article.find_all(BLOCKS):
        if tag.find_parent(["pre", "li", "table"]):
            continue  # already included through its parent
        if tag.name == "pre":
            text = tag.get_text().strip()
        else:
            text = " ".join(tag.get_text().replace("¶", "").split())
        if tag.name in HEADINGS:
            flush()
            title, anchor = text, tag.get("id", "")
        elif text:
            if sum(map(len, lines)) + len(text) > MAX_CHARS:
                flush()
            lines.append(text)
    flush()
    return chunks
