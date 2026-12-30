---
title: "Embeddings for RAG: vectors, similarity and model choice"
description: "Learn how embeddings turn text into vectors, how cosine similarity measures meaning, and compare Transformers, Sentence Transformers, FastEmbed and Ollama."
---

Embeddings let a search system compare texts by meaning instead of matching words. An embedding model maps a text to a fixed-length vector of numbers. Texts with similar meaning get vectors that point in a similar direction, even when they share no words.

## Why lexical search is not enough

Character n-grams and word matching work while the query uses the same terms as the documents. They fail in four common cases:

- **Synonyms**: "doctor" and "physician", "developer" and "programmer" are different strings.
- **Polysemy**: "bank" can mean a river bank or a financial institution; a lexical index mixes both.
- **Abbreviations and jargon**: "DB" or "JS" may never appear next to "database" or "JavaScript".
- **Loanwords and translations**: a user writes "endpoint" while the document says "API endpoint" in another language.

Semantic search looks at the meaning behind the words. Two texts about the same thing get close vectors even without shared terms, so a query about "where to get production database credentials" can match a document about secrets stored in Vault.

## How similarity works

Each text is tokenized, passed through a neural encoder and reduced to one vector. The example scripts measure closeness with **cosine similarity**: the cosine of the angle between two vectors.

```text
cos(A, B) = (A · B) / (|A| · |B|)
```

It is close to 1 for vectors pointing in the same direction and close to 0 for unrelated texts. FastEmbed returns L2-normalized vectors, so their dot product equals cosine similarity; this is why the Qdrant examples can use `Distance.DOT` with the same vectors.

The benchmark in the repository uses three sentences:

- query: "What is the capital of France?"
- positive: "Paris is the capital of France."
- negative: "London is the capital of England."

A useful embedding model gives a higher similarity to the positive sentence than to the negative one.

## From BERT to embedding models

BERT is an encoder trained on masked language modeling and next-sentence prediction. Averaging its token vectors or taking the `[CLS]` token does not make similar sentences close: BERT was not trained for sentence similarity. Sentence-BERT fixes this with contrastive training on anchor, positive and negative triples, so each text gets one reusable vector.

Instruction-tuned models such as E5, BGE and GTE accept a task prefix or instruction before the query. FastEmbed adds the required `query:` and `passage:` prefixes automatically, while a manual script has to pass them itself. ColBERT keeps one vector per token and compares tokens with late interaction; it preserves rare terms better but stores many more vectors. Model choice depends on language, domain, vector size, context length and hardware, so compare candidates on your own queries; the MTEB benchmark publishes public comparisons.

## Four ways to get embeddings

- **Transformers** (`transformers_usage.py`) loads `AutoModel` and `AutoTokenizer`, averages token vectors with mean pooling and compares four models: `bert-base-uncased`, `roberta-base`, `distilbert-base-uncased` and `Nischal2015/sbert_eng_ques`. Install the optional libraries first: `uv pip install torch transformers`.
- **Sentence Transformers** (`sentence_transformers_usage.py`) uses the `SentenceTransformer` class and models such as `all-mpnet-base-v2`, `multi-qa-mpnet-base-dot-v1`, `all-MiniLM-L6-v2` and `intfloat/multilingual-e5-small` with `query:`/`passage:` prefixes. Install it with `uv pip install sentence-transformers`.
- **FastEmbed** (`fastembed_usage.py`) is already in the project dependencies. It downloads compact ONNX models such as `BAAI/bge-small-en` and adds the required query or passage prefixes automatically. The other examples in this guide use `FastEmbedEmbeddingsModel` from `src/components/embeddings.py`; its default model is `sentence-transformers/all-MiniLM-L6-v2`.

```python
from fastembed import TextEmbedding

model = TextEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
query_vec = next(model.query_embed(["What is the capital of France?"]))
doc_vec = next(model.passage_embed(["Paris is the capital of France."]))
```

- **Ollama** (`ollama_usage.py`) calls a local Ollama server with `ollama.embed` and models such as `nomic-embed-text`, `jina/jina-embeddings-v2-base-en` and `all-minilm:v2`. Start the server with `docker compose up -d ollama` and pull the models you need, for example `docker compose exec ollama ollama pull nomic-embed-text`. Ollama does not add query or passage prefixes for you.

## Run the examples

```bash
uv run python -m src.modules.vector_search.bert_embeddings.fastembed_usage
uv run python -m src.modules.vector_search.bert_embeddings.transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.sentence_transformers_usage
uv run python -m src.modules.vector_search.bert_embeddings.ollama_usage
```

The first run downloads model files from the internet. Each script prints the query, positive and negative sentences, per-model similarities and a summary table with the model name, `Sim+`, `Sim-` and encoding time. For the positive sentence `Sim+` should be noticeably higher than `Sim-`. The Transformers and Sentence Transformers examples need the optional packages listed above; the Ollama example needs a running Ollama service.

## Source files

- [transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/transformers_usage.py)
- [sentence_transformers_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/sentence_transformers_usage.py)
- [fastembed_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/fastembed_usage.py)
- [ollama_usage.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/vector_search/bert_embeddings/ollama_usage.py)
- [src/components/embeddings.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/embeddings.py)
- [src/components/similarity.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/components/similarity.py)

## Where to go next

Embeddings answer "what is close in meaning?". The next topic explains where to store thousands of vectors and how to search them quickly: [Vector databases](../vector-databases/).
