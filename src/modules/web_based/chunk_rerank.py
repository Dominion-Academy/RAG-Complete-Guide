import re

from rank_bm25 import BM25Okapi

from src.components.content_extractors import TrafilaturaContentExtractor
from src.components.page_fetchers import HttpxPageFetcher
from src.components.text_splitters import split_by_chars_with_overlap
from src.components.url_guard import UrlGuard


URL = "https://docs.python.org/3/whatsnew/3.13.html"
QUERY = "mobile platforms support"
MAX_CHARS = 8000
CHUNK_CHARS = 1500
CHUNK_OVERLAP = 150
TOKEN_RE = re.compile(r"\w+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def select_relevant_chunks(
    query: str,
    text: str,
    max_chars: int = MAX_CHARS,
    chunk_chars: int = CHUNK_CHARS,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    chunks = split_by_chars_with_overlap(text, chunk_chars, overlap)
    if not chunks:
        return []
    bm25 = BM25Okapi([tokenize(chunk) for chunk in chunks])
    scores = bm25.get_scores(tokenize(query))
    ranked_indices = sorted(range(len(chunks)), key=lambda index: scores[index], reverse=True)
    selected: dict[int, str] = {}
    total = 0
    for index in ranked_indices:
        chunk = chunks[index]
        if total + len(chunk) > max_chars:
            continue
        selected[index] = chunk
        total += len(chunk)
        if total >= max_chars:
            break
    return [selected[index] for index in sorted(selected)]


def main() -> None:
    fetcher = HttpxPageFetcher(url_guard=UrlGuard())
    extractor = TrafilaturaContentExtractor()
    pages = fetcher.fetch_many([URL])
    document = extractor.extract(pages[0]) if pages else None
    if document is None:
        print("Не удалось загрузить или разобрать страницу")
        return

    baseline = document.text[:MAX_CHARS]
    selected_chunks = select_relevant_chunks(QUERY, document.text)
    selected = "\n\n".join(selected_chunks)
    terms = ["mobile platforms", "Android", "iOS"]

    print(f"Текст страницы: {len(document.text)} символов")
    print(f"Чанков всего: {len(split_by_chars_with_overlap(document.text, CHUNK_CHARS, CHUNK_OVERLAP))}")
    print(f"Первые {MAX_CHARS} символов: {len(baseline)} символов")
    print("  термины запроса:", {term: term.lower() in baseline.lower() for term in terms})
    print(f"Выбранные чанки: {len(selected_chunks)} шт., {len(selected)} символов")
    print("  термины запроса:", {term: term.lower() in selected.lower() for term in terms})


if __name__ == "__main__":
    main()
