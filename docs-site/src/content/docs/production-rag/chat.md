---
title: "Dialog RAG: history, query rewriting and answer cards"
description: "Build RAG for multi-turn conversations: store session history, rewrite follow-up questions into standalone queries and design answer cards."
---

A single question is self-contained; a follow-up like "а сколько из них было женщин?" depends on previous turns. Chat RAG stores recent messages per session and rewrites the current question into a standalone search query so retrieval still finds the right documents.

## History and query rewriting

1. Load the last messages of the session. `ChatRAG` asks the history for `max_history_messages` messages, 10 by default.
2. Rewrite the question with the history. `FollowUpRewriter` sends the history and the question to the LLM with a prompt that asks to replace pronouns and incomplete references with entities from the history, keep the question language and return only the question text. When the history is empty the rewriter returns the question without an LLM call. If the model returns an empty string, the original question is used.
3. Retrieve and generate an answer by the rewritten query. The inner pipeline sees the standalone query, not the raw follow-up.
4. Save the original question and the assistant answer only when the response is not degraded. `ChatRAGAnswer` carries the answer plus `rewritten_query` and `rewritten`.

For example, after "Кто такой Дебаг?" the question "А когда он появился в компании?" becomes "Когда Дебаг появился в компании AI HelpDesk?". Without rewriting, retrieval searches for "он" and misses the mascot. If the user changes topic, the new question is already standalone and passes through unchanged. The rewriter works through the span `chat.rewrite_query`: it records the history length and the standalone query with the token counts.

`InMemoryChatHistory` is the base implementation of `BaseChatHistory` with three operations: `get_last_messages(session_id, top_k)`, `save_interaction(session_id, question, answer)` and `clear(session_id)`. It keeps messages per session in process memory, stores a user and an assistant message as a pair, trims old pairs when the history exceeds `max_messages` (20 by default, rounded down to an even number and at least 2) and returns copies of the last messages. Sessions are isolated from each other.

History has limits: keep recent messages, isolate sessions and store messages only after an answer so a failed request does not leave a question without a response. The in-memory store lives in one process; several service instances need a shared store, for example Redis. For long dialogs, relevant older fragments can be retrieved in addition to recent messages. Cache the standalone query rather than the raw follow-up: otherwise the same short phrase from two dialogs collides in the semantic cache.

## Answer card

A text block hides where the facts came from. An answer card adds citations, sources, related questions, warnings and feedback. The course implementation builds an `AnswerView` with the answer text, the query used, flags `rewritten`, `cache_hit` and `degraded`, `SourceCard` items, invalid citations, notices and related questions.

- **Citations.** The generation prompt asks the model to put the context item number in square brackets after each fact, for example `[1]`. `extract_citations` parses these markers and checks that the number points to one of the found documents. A marker to a missing source is kept in `invalid_citations`, shown as a notice and is not turned into a link.
- **Sources.** Each `SourceCard` has a number, title, source file, chunk number, a short snippet and a `used` flag. The text view lists used sources under the answer; the HTML card shows used sources as a grid above the answer. Clicking a citation scrolls to its source card.
- **Warnings and status.** Notices appear when the answer is degraded, when retrieval returned no documents, when no source is cited or when the model cited a missing source. Badges show the number of fragments and sources, whether the query was rewritten, whether the answer came from cache and whether it is degraded. The query used is available in a collapsible block.
- **Related questions.** `RelatedQuestionsGenerator` asks the LLM for up to three short follow-up questions in JSON, based on the question, the answer and the used sources. Generation is skipped when the answer is degraded, no source was used or the limit is zero. The parser repairs common JSON issues, skips the current question and duplicates, and returns an empty list on broken JSON. The generator writes the span `chat.related_questions`.
- **All fragments and feedback.** The HTML card can expand every found fragment with a used or not-cited status, and shows useful and not-useful buttons tied to the message id. In production, feedback is also tied to the trace id, prompt and model version and the sources used.
- **Honest refusal and progress.** If sources lack the answer, say so directly. Long searches can show stages such as "searching", "reading sources", "writing an answer" instead of hidden chain-of-thought; the answer text can stream over SSE or WebSocket.

The plain-text renderer `render_answer_card` prints the same data for the console: the answer, warnings, counts, query, used sources and related questions. `render_answer_card_html` and `render_answer_page` turn several answers into a static HTML page with source cards, citation anchors, badges, fragments, related questions and feedback buttons.

## Where to go next

Read about [Security](../security/) for prompt injection and access control, [Technology choices](../technology-choices/) for history storage, or return to the [Production RAG overview](../).
