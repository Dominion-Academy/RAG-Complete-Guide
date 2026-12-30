---
title: "Meta-architectures for RAG: when basic RAG is not enough"
description: "Compare adaptive, corrective, iterative, agentic and self-checking RAG, see when putting all data in context is enough, and what multimodal RAG adds."
---

Basic RAG retrieves chunks once and generates one answer. That fails when retrieval is unnecessary, when the retrieved documents are irrelevant, when the context is incomplete, or when a question needs several steps and tools. Meta-architectures add a loop or a decision around retrieval.

All examples in this section use the same helpdesk documents from `src/datasets/ai_helpdesk/data/`. Most of them call `create_helpdesk_retriever()` from `src/modules/meta_architectures/common.py`: it rebuilds the Qdrant collection `meta_architectures_helpdesk` with the multilingual embedding model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` and splits documents into chunks of up to 1200 characters. For these examples start Qdrant (`docker compose up -d qdrant`) and set `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in `.env`.

## Comparison

| Approach | What it adds | When to use it |
|---|---|---|
| All Data in Context | No retrieval: the whole corpus goes into the prompt | Documents fit into the context window and change rarely |
| Adaptive RAG | A router decides between direct answer and vector search | Many simple questions do not need retrieval |
| Corrective RAG | Grades retrieved documents and rewrites the query when retrieval is wrong | Retrieval quality varies and bad queries are common |
| Iterative RAG | Checks whether context is sufficient and retrieves more when needed | Multi-step questions need facts from several documents |
| Agentic RAG | Lets the model call tools and observe results | Tasks need search plus calculations or other actions |
| Self-RAG | The model critiques its own answer and regenerates it when checks fail | Answers must be grounded in the retrieved documents |
| Multimodal RAG | Indexes images together with text or page images | Documents contain diagrams, tables, scans or UI screenshots |

## All Data in Context

`all_data_in_context.py` reads the helpdesk files and prints their count and total size. `AllDataInContextRAG` puts every document into the prompt and prints the answer with its input token count. In a course run the six helpdesk documents had 39,054 characters and took about 13,000 input tokens for one question.

Next `CompressedContextRAG` uses `FastEmbedReranker` to rank documents against the question and keeps only what fits into `max_chars=8000`, truncating the last document if needed. It prints the selected documents and their sizes, then the answer and its input tokens: in the same run two documents and 8,000 characters took about 2,700 tokens. The token numbers depend on the tokenizer and model, but the order of magnitude shows the price of sending everything.

All Data in Context needs no Qdrant, only an LLM key and the embedding model for the reranker. It fits a small corpus that changes rarely and questions that benefit from seeing the whole text. It loses to normal RAG when the corpus grows or changes often: every question sends all documents again, and models use information from the middle of a long prompt less reliably (the "lost in the middle" effect). Before relying on compression, check on your own questions that the selected documents still contain the facts the answer needs.

## Multimodal RAG

This topic is conceptual in the course: there is no runnable multimodal example in this repository. Text extraction loses diagrams, charts, table layout and UI screenshots; scanned pages may have no text layer without OCR. Multimodal RAG indexes images together with text or uses page images directly:

- **OCR and layout parsing** turn scans into text, then reuse the text RAG pipeline. Layout-aware parsers keep headings, tables and reading order, but visual links and poor scans can still lose information.
- **VLM descriptions** use a vision-language model to write a description of each image or page during indexing, then search the text descriptions and pass the original image to the VLM for the answer. The description can miss or invent details.
- **Joint embeddings** place text and images in one vector space. CLIP trains an image encoder and a text encoder on image-caption pairs; a text question is compared with image vectors without an intermediate description. This finds visual content that is hard to describe, but needs special models and more storage.

CLIP and similar models handle dense small text, exact object counts, spatial relations ("red square to the left of the blue circle") and low-resolution details poorly; results also depend on the domain and language. Late-interaction approaches such as ColPali encode page images as patch vectors and improve search over visually rich PDFs, at the cost of a heavier index. For generation, a VLM receives the question, text fragments and numbered images with file and page metadata.

Practical checklist: first check how well text extraction works on ten typical documents; store metadata for every image and page (file, page, section, version, source URL); choose between descriptions and joint embeddings for retrieval; combine text and image results and cite both; limit the number and resolution of images per answer; test retrieval, VLM reading and citation accuracy on questions about text, tables, charts and screenshots; apply access control and treat document images as untrusted input because an image can contain prompt-injection text.

## Run every example

```bash
uv run python -m src.modules.meta_architectures.all_data_in_context
uv run python -m src.modules.meta_architectures.adaptive_rag
uv run python -m src.modules.meta_architectures.corrective_rag
uv run python -m src.modules.meta_architectures.iterative_rag
uv run python -m src.modules.meta_architectures.agentic_rag
uv run python -m src.modules.meta_architectures.self_rag
```

The first run downloads the embedding and reranker models. Each script prints the fields described on its page and the final answer. Every script except `all_data_in_context` needs Qdrant; all of them call the LLM and need credentials in `.env`.

## Source files

- [common.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/common.py)
- [all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/all_data_in_context.py)
- [adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/adaptive_rag.py)
- [corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/corrective_rag.py)
- [iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/iterative_rag.py)
- [agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/agentic_rag.py)
- [self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/meta_architectures/self_rag.py)
- [src/meta_architectures/all_data_in_context.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/all_data_in_context.py)
- [src/meta_architectures/adaptive_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/adaptive_rag.py)
- [src/meta_architectures/corrective_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/corrective_rag.py)
- [src/meta_architectures/iterative_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/iterative_rag.py)
- [src/meta_architectures/agentic_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/agentic_rag.py)
- [src/meta_architectures/self_rag.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/meta_architectures/self_rag.py)

## Next pages

- [Adaptive RAG](../meta-architectures/adaptive-rag/)
- [Corrective RAG](../meta-architectures/corrective-rag/)
- [Iterative RAG](../meta-architectures/iterative-rag/)
- [Agentic RAG](../meta-architectures/agentic-rag/)
- [Self-RAG](../meta-architectures/self-rag/)
