---
title: "Text splitting for RAG: chunking strategies and overlap"
description: "See how paragraph, overlapping-character and recursive splitters cut text into chunks and why chunk size and overlap change retrieval."
---

Before embedding, a document has to be split into chunks (pieces small enough to fit into a prompt). The choice of chunk size is a trade-off:

- A chunk that is too large dilutes its meaning: the vector averages several topics, and irrelevant details lower similarity to a focused question.
- A chunk that is too small loses context: pronouns, references and the second half of an answer may end up in another chunk, so neither chunk matches well.
- Overlap between neighbouring chunks keeps sentences at the boundary from being cut off. For example, a 256-token chunk with 64-token overlap on both sides shares context with its neighbours.

## How splitting works

The splitters in `src/components/text_splitters.py` use different rules:

- **Character windows.** `split_by_chars_with_overlap(text, max_chars, overlap)` cuts fixed-size windows and moves `start` by `max_chars - overlap`. For `"векторизация"` with `max_chars=5` and `overlap=2` the chunks are `"векто"`, `"ториз"`, `"изаци"`, `"ция"`.
- **Separators.** `split_by_paragraph(text, sep="\n")` splits on a chosen separator and keeps whole paragraphs; a paragraph is usually a complete thought.
- **Recursive splitting.** `recursive_split(text, max_chars=512, overlap=64)` tries large separators first (`"\n\n"`, then `"\n"`, then `". "`) and falls back to smaller separators for parts that are still too long; when no separator remains, it calls the character splitter. In this repository's implementation, `overlap` is passed only to that fallback, and parts are joined without restoring the separator, so overlap does not affect chunks created by separators.
- **Content-aware splitting.** For Markdown, headings `#`, `##`, `###` mark natural boundaries; code fences should stay intact; tables are better kept whole, or split by rows while repeating the header. Legal documents often use regexes for article and section headings.

Embedding models and LLMs count tokens, not characters. A rough working rule is 2–4 tokens per Russian word and about one token per English word; `tiktoken` gives exact counts for OpenAI models but adds runtime cost. Whether to keep a separator in a chunk is mostly a matter of style: punctuation has little effect on embeddings, but code fences should be removed. More costly options include asking an LLM to choose topic boundaries or splitting by sentences and cutting where similarity between neighbouring sentences drops.

## Three splitters in the repository

Each demo embeds chunks with FastEmbed and prints the chunk index, its length and its cosine similarity to the query "What is the Berry Export Summary 2028 and what is its purpose?".

- `split_by_paragraph_demo.py` splits the text by newlines with `split_by_paragraph(text, sep="\n")`. Each paragraph becomes one chunk.
- `split_by_chars_with_overlap_demo.py` runs `split_by_chars_with_overlap` over every combination of `max_chars` in 128, 256, 512, 1024 and `overlap` in 0, 64. The output shows how chunk size and overlap change similarity.
- `recursive_split_demo.py` calls `recursive_split(text, max_chars=512, overlap=64)`: the splitter tries large separators first and falls back to smaller ones, keeping chunks under the size limit.

Run them from the repository root:

```bash
uv run python -m src.modules.vector_search.text_spliiters_demo.split_by_paragraph_demo
uv run python -m src.modules.vector_search.text_spliiters_demo.split_by_chars_with_overlap_demo
uv run python -m src.modules.vector_search.text_spliiters_demo.recursive_split_demo
```

No API key is needed: the demos use the local FastEmbed model, which is downloaded on first run. The recursive demo prints lines in the form `chunk_index chunk_length similarity`, for example:

```text
0 380 0.52
1 506 0.7
2 246 0.52
```

The exact numbers depend on the model version; the pattern is what matters: chunks of different lengths have different similarity to the query. Chunking often matters more for retrieval quality than swapping one embedding model for another.

## Source files

- [split_by_paragraph_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py)
- [split_by_chars_with_overlap_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py)
- [recursive_split_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Where to go next

Next, see how a question can be rewritten before retrieval in [Query rewriting](../pre-retrieval/).
