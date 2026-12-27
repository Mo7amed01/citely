"""Answer a question from the indexed docs, with numbered sources."""
import os
import sys

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from citely.index import collection

PROMPT = """Answer using only the sources below and cite them like [1].
If they do not contain the answer, say you do not know.

{sources}

Question: {question}"""


def build_prompt(question: str, documents: list[str]) -> str:
    sources = "\n\n".join(f"[{i}] {d}" for i, d in enumerate(documents, 1))
    return PROMPT.format(sources=sources, question=question)


def main() -> None:
    load_dotenv()
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        sys.exit('Usage: python -m citely.ask "your question"')
    model = os.getenv("GROQ_MODEL")
    if not model or not os.getenv("GROQ_API_KEY"):
        sys.exit("Set GROQ_API_KEY and GROQ_MODEL in .env")
    store = collection()
    if store.count() == 0:
        sys.exit("The index is empty. Run scrape and index first.")
    hits = store.query(query_texts=[question], n_results=4)
    llm = ChatGroq(model=model, temperature=0, max_retries=3, timeout=60)
    print(llm.invoke(build_prompt(question, hits["documents"][0])).content)
    print("\nSources:")
    for i, meta in enumerate(hits["metadatas"][0], 1):
        print(f"[{i}] {meta['url']}")


if __name__ == "__main__":
    main()
