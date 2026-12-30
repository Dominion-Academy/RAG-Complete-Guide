---
title: "RAG quickstart: set up Python and run your first RAG"
description: "Install uv, sync the Python 3.12 environment, configure .env with your own LLM credentials and run the first RAG example from the repository."
---

This quickstart prepares a local environment for every example in the guide. You need Python 3.12, [uv](https://docs.astral.sh/uv/getting-started/installation/) and, for examples that use databases or search services, Docker. An LLM API key is required for generation; you enter it yourself in `.env`.

## Clone and install

```bash
git clone https://github.com/Dominion-Academy/RAG-Complete-Guide.git
cd RAG-Complete-Guide
uv venv --python 3.12
uv sync
```

`uv venv` creates a virtual environment in `.venv`, and `uv sync` installs the dependencies from `pyproject.toml` and `uv.lock`. You do not need to activate the environment: prefix commands with `uv run`.

## Configure `.env`

Copy the example file and fill in your own values. On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Open `.env` in any editor and set the variables your example needs. For the first example, set the LLM connection from `.env.example`: `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY`. Any OpenAI-compatible endpoint works; the comments in `.env.example` show OpenRouter and Ollama Cloud as options. Keep `.env` local: it is listed in `.gitignore`.

## Run your first RAG

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

The program prints four blocks: the retrieved documents with `doc_id` and score, the system prompt, the user prompt and the answer with input and output token counts. With the default dataset the answer should be close to the one in the module readme: the mine walls were polished with basalt dust, and anyone who approaches risks a secondary reflection, sees "The Void Inside" and falls into catatonia. The exact wording depends on the model.

```text
==== EXTERNAL KNOWLEDGE ====
...
==== SYSTEM PROMPT ====
...
==== USER PROMPT ====
...
==== ANSWER ====
...
Input tokens: ...
Output tokens: ...
```

## Docker services for later examples

`docker-compose.yaml` contains local services for the examples: Qdrant, PostgreSQL with pgvector, Chroma, Milvus, Neo4j, Memgraph, SearXNG, MLflow and Ollama. Start only the service you need, for example:

```bash
docker compose up -d qdrant
```

Stop it with `docker compose stop qdrant`.

## Source files

- [README.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/README.md)
- [.env.example](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/.env.example)
- [docker-compose.yaml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/docker-compose.yaml)
- [src/modules/first_rag/app.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/app.py)

## Where to go next

Read [What is RAG?](../what-is-rag/) for the concepts behind the pipeline, or go straight to [First RAG with n-grams](../first-rag/).
