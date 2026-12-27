"""Embed the chunks and store them in a local ChromaDB collection."""
import json

import chromadb

from citely.chunk import chunk_page
from citely.scrape import OUT


def collection():
    client = chromadb.PersistentClient(path="data/chroma")
    return client.get_or_create_collection("fastapi_docs")


def main() -> None:
    store = collection()
    with OUT.open(encoding="utf-8") as pages:
        for line in pages:
            page = json.loads(line)
            chunks = chunk_page(page["html"], page["url"])
            if not chunks:
                continue
            store.upsert(
                ids=[f"{page['url']}::{i}" for i in range(len(chunks))],
                documents=[f"{c['title']}\n{c['text']}" for c in chunks],
                metadatas=[{"url": c["url"], "title": c["title"]} for c in chunks],
            )
    print(f"{store.count()} chunks indexed")


if __name__ == "__main__":
    main()
