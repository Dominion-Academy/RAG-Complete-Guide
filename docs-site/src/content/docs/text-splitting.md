---
title: "Text splitting for RAG: chunking strategies"
description: "See how paragraph, overlapping-character and recursive splitters cut text into chunks and how chunk size changes retrieval similarity."
---

Before embedding, a document has to be split into chunks. A chunk that is too large dilutes its meaning: the vector averages several topics. A chunk that is too small loses the context needed to answer. Overlap between neighbouring chunks keeps sentences at the boundary from being cut off.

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

The exact numbers depend on the model version; the pattern is what matters: chunks of different lengths have different similarity to the query.

## Source files

- [split_by_paragraph_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_paragraph_demo.py)
- [split_by_chars_with_overlap_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/split_by_chars_with_overlap_demo.py)
- [recursive_split_demo.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/text_spliiters_demo/recursive_split_demo.py)
- [src/components/text_splitters.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/text_splitters.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Where to go next

Next, see how a question can be rewritten before retrieval in [Query rewriting](../pre-retrieval/).
