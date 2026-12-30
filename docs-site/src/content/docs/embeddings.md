---
title: "Embeddings for RAG: vectors and similarity"
description: "Learn how embeddings turn text into vectors, how cosine similarity measures meaning, and compare Transformers, Sentence Transformers, FastEmbed and Ollama."
---

Embeddings let a search system compare texts by meaning instead of matching words. An embedding model maps a text to a fixed-length vector of numbers. Texts with similar meaning get vectors that point in a similar direction, even when they share no words.

## How similarity works

Each text is tokenized, passed through a neural encoder and reduced to one vector. The example scripts measure closeness with **cosine similarity**: the cosine of the angle between two vectors. It is close to 1 for vectors pointing in the same direction and close to 0 for unrelated texts.

The benchmark in the repository uses three sentences:

- query: "What is the capital of France?"
- positive: "Paris is the capital of France."
- negative: "London is the capital of England."

A useful embedding model gives a higher similarity to the positive sentence than to the negative one.

## Four ways to get embeddings

- **Transformers** (`transformers_usage.py`) loads `AutoModel` and `AutoTokenizer`, averages token vectors with mean pooling and compares four models including `bert-base-uncased` and `roberta-base`. Install the optional libraries first: `uv pip install torch transformers`.
- **Sentence Transformers** (`sentence_transformers_usage.py`) uses the `SentenceTransformer` class and models such as `all-MiniLM-L6-v2`, `multi-qa-mpnet-base-dot-v1` and `intfloat/multilingual-e5-small`. Install it with `uv pip install sentence-transformers`.
- **FastEmbed** (`fastembed_usage.py`) is already in the project dependencies. It downloads compact ONNX models such as `BAAI/bge-small-en` and adds the required query or passage prefixes automatically. The other examples in this guide use `FastEmbedEmbeddingsModel` from `src/components/embeddings.py` for the same reason.
- **Ollama** (`ollama_usage.py`) calls a local Ollama server with `ollama.embed` and models such as `nomic-embed-text`. Start the server with `docker compose up -d ollama` and pull the models you need, for example `docker compose exec ollama ollama pull nomic-embed-text`.

## Run the examples

```bash
uv run python -m src.modules.vector_search.bert_embeddings.fastembed_usage
uv run python -m src.modules.vector_search.bert_embeddings.transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.sentence_transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.ollama_usage
```

The first run downloads model files from the internet. Each script prints a summary table with the model name, `Sim+`, `Sim-` and encoding time. For the positive sentence `Sim+` should be noticeably higher than `Sim-`. The Transformers and Sentence Transformers examples need the optional packages listed above; the Ollama example needs a running Ollama service.

## Source files

- [transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/transformers_usage.py)
- [sentence_transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py)
- [fastembed_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/fastembed_usage.py)
- [ollama_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/ollama_usage.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Where to go next

Embeddings answer "what is close in meaning?". The next topic explains where to store thousands of vectors and how to search them quickly: [Vector databases](../vector-databases/).
