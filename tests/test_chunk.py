from citely.chunk import chunk_page
from citely.scrape import english_urls

HTML = """<article><h1 id="a">Title¶</h1><p>Intro.</p>
<h2 id="b">Code</h2><pre>x = 1
y = 2</pre><ul><li><p>item</p></li></ul></article>"""


def test_one_chunk_per_heading_with_anchor():
    chunks = chunk_page(HTML, "https://example.com/p/")
    assert [c["title"] for c in chunks] == ["Title", "Code"]
    assert chunks[1]["url"].endswith("#b")


def test_code_lines_kept_and_no_duplicates():
    text = chunk_page(HTML, "u")[1]["text"]
    assert "x = 1\ny = 2" in text
    assert text.count("item") == 1


def test_translations_are_skipped():
    xml = (b"<urlset><url><loc>https://x.com/tutorial/</loc></url>"
           b"<url><loc>https://x.com/de/tutorial/</loc></url></urlset>")
    assert english_urls(xml) == ["https://x.com/tutorial/"]
