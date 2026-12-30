---
title: "Dialog RAG: history, query rewriting and answer cards"
description: "Build RAG for multi-turn conversations: store session history, rewrite follow-up questions into standalone queries and design answer cards."
---

A single question is self-contained; a follow-up like "а сколько из них было женщин?" depends on previous turns. Chat RAG stores recent messages per session and rewrites the current question into a standalone search query so retrieval still finds the right documents.

## History and query rewriting

1. Load the last messages of the session.
2. Rewrite the question with the history: replace pronouns and incomplete references with entities, keep the question language, return only the question text. The first message of a session is already standalone and skips the LLM call.
3. Retrieve and generate an answer using the rewritten query.
4. Save the original question and the assistant answer only after a successful, non-degraded response.

For example, after "Кто такой Дебаг?" the question "А когда он появился в компании?" becomes "Когда Дебаг появился в компании AI HelpDesk?". Without rewriting, retrieval searches for "он" and misses the mascot. If the user changes topic, the new question is already standalone and passes through unchanged.

History has limits: keep recent messages (`max_messages` or `max_history_messages`), isolate sessions, and store messages only after an answer so a failed request does not leave a question without a response. The history can live in memory for a demo or in RedisVL `MessageHistory` for multiple instances. Cache the standalone query rather than the raw follow-up: otherwise the same phrase from two dialogs collides in the semantic cache.

## Answer card and feedback

A useful RAG interface shows more than a text block:

- **Citations and sources**: numbered `[1]`, `[2]` in the answer and a panel with the cited fragments and links; clicking a citation opens the source.
- **Related questions**: follow-up suggestions generated separately and sent as the next turn; they need checking because they can suggest topics absent from the knowledge base.
- **Status and warnings**: how many fragments were found and used, whether the query was rewritten, whether the answer came from cache and whether it was degraded.
- **Honest refusal**: if sources lack the answer, say so directly.
- **Search progress or streaming**: show stages such as "searching", "reading sources", "writing an answer" rather than hidden chain-of-thought; the answer text can stream over SSE or WebSocket.
- **Feedback**: useful / not useful buttons tied to the message id and, in production, to trace id, prompt and model version and the set of sources used.

## Where to go next

Read about [Security](../security/) for prompt injection and access control, [Technology choices](../technology-choices/) for history storage, or return to the [Production RAG overview](../).
