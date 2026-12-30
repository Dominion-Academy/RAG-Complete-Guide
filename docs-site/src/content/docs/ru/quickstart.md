---
title: "RAG с нуля: настройка окружения и запуск первого примера"
description: "Установите uv, подготовьте окружение Python 3.12, заполните .env своими ключами LLM и запустите первый пример RAG из репозитория."
---

Этот быстрый старт готовит локальное окружение для всех примеров курса. Понадобятся Python 3.12, [uv](https://docs.astral.sh/uv/getting-started/installation/) и Docker для примеров с базами данных и поисковыми сервисами. Для генерации ответов нужен ключ LLM API; вы вписываете его сами в `.env`.

## Клонирование и установка

```bash
git clone https://github.com/Dominion-Academy/RAG-Complete-Guide.git
cd RAG-Complete-Guide
uv venv --python 3.12
uv sync
```

`uv venv` создаёт виртуальное окружение в `.venv`, а `uv sync` ставит зависимости из `pyproject.toml` и `uv.lock`. Активировать окружение не обязательно: команды запускаются через `uv run`.

## Настройка `.env`

Скопируйте пример и заполните своими значениями. В Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

В Linux или macOS:

```bash
cp .env.example .env
```

Откройте `.env` в редакторе и задайте переменные для нужного примера. Для первого примера укажите подключение к LLM из `.env.example`: `LLM_BASE_URL`, `LLM_MODEL` и `LLM_API_KEY`. Подойдёт любой OpenAI-совместимый endpoint; в комментариях `.env.example` приведены OpenRouter и Ollama Cloud. Файл `.env` храните только у себя: он указан в `.gitignore`.

## Первый запуск

```bash
uv run python -m src.modules.first_rag.app -n 3 -k 2 --query "Почему спасатели не могут приблизиться к семи молодым Ки-Лир, впавшим в кататонию в заброшенной шахте?"
```

Программа печатает четыре блока: найденные документы с `doc_id` и числом совпадений, системный промпт, пользовательский промпт и ответ с количеством входных и выходных токенов. На датасете по умолчанию ответ должен быть близок к примеру из README модуля: стены шахты натёрли базальтовой пылью до зеркального блеска, и приближаться опасно из-за вторичного отражения и «Пустоты внутри». Формулировка зависит от модели.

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

## Docker-сервисы для следующих примеров

В `docker-compose.yaml` собраны локальные сервисы для примеров: Qdrant, PostgreSQL с pgvector, Chroma, Milvus, Neo4j, Memgraph, SearXNG, MLflow и Ollama. Запускайте только тот сервис, который нужен примеру, например:

```bash
docker compose up -d qdrant
```

Остановить сервис: `docker compose stop qdrant`.

## Исходники

- [README.md](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/README.md)
- [.env.example](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/.env.example)
- [docker-compose.yaml](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/docker-compose.yaml)
- [src/modules/first_rag/app.py](https://github.com/Dominion-Academy/RAG-Complete-Guide/blob/master/src/modules/first_rag/app.py)

## Куда идти дальше

Прочитайте [Что такое RAG](../what-is-rag/), чтобы понять устройство пайплайна, или сразу переходите к [первому RAG на n-граммах](../first-rag/).
