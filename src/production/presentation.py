from dataclasses import dataclass, field
from html import escape
import json
import re
from string import Template

from src.components.knowledge_storage import Document
from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string
from src.production.chat import ChatRAGAnswer
from src.production.tracing import NoOpTracer, Tracer


CITED_GENERATION_SYSTEM_PROMPT = (
    "After each fact, put the number of the context item that supports it in square brackets, e.g. [1]. "
    "Use only numbers of the context items provided in the user message. "
    "If the context does not contain the answer, say so without citation markers."
)

RELATED_QUESTIONS_PROMPT = Template(
    "Ты предлагаешь связанные вопросы для следующей реплики в чате технической поддержки AI HelpDesk.\n"
    "Вопрос пользователя: $question\n"
    "Ответ ассистента: $answer\n"
    "Использованные источники: $sources\n\n"
    "Сформулируй до $count коротких вопросов на языке вопроса, которые продолжают тему ответа и опираются на эти источники. "
    "Не повторяй уже заданный вопрос.\n"
    'Верни ТОЛЬКО JSON без пояснений и markdown: {"questions": ["вопрос"]}'
)

CITATION_PATTERN = re.compile(r"\[(\d+)\]")
SNIPPET_CHARS = 180
RELATED_ANSWER_MAX_CHARS = 1500


@dataclass
class SourceCard:
    number: int
    title: str
    source: str
    chunk: int | None
    snippet: str
    used: bool = False


@dataclass
class AnswerView:
    text: str
    query_used: str
    rewritten: bool
    cache_hit: bool
    degraded: bool
    sources: list[SourceCard]
    invalid_citations: list[int]
    notices: list[str] = field(default_factory=list)
    related_questions: list[str] = field(default_factory=list)

    @property
    def used_sources(self) -> list[SourceCard]:
        return [source for source in self.sources if source.used]


def _snippet(text: str, limit: int = SNIPPET_CHARS) -> str:
    normalized = " ".join(text.split())
    normalized = re.sub(r"^#+\s*", "", normalized)
    normalized = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", normalized)
    normalized = normalized.replace("**", "")
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 1].rstrip() + "…"


def _document_title(document: Document, number: int) -> str:
    return str(document.metadata.get("title") or document.metadata.get("source") or f"Документ {number}")


def _document_chunk(document: Document) -> int | None:
    chunk = document.metadata.get("chunk")
    if isinstance(chunk, int):
        return chunk
    return None


def extract_citations(text: str, documents: list[Document]) -> tuple[list[SourceCard], list[int]]:
    cited: set[int] = set()
    invalid: list[int] = []
    for match in CITATION_PATTERN.finditer(text):
        number = int(match.group(1))
        if 1 <= number <= len(documents):
            cited.add(number)
        elif number not in invalid:
            invalid.append(number)

    cards: list[SourceCard] = []
    for number, document in enumerate(documents, start=1):
        cards.append(
            SourceCard(
                number=number,
                title=_document_title(document, number),
                source=str(document.metadata.get("source") or ""),
                chunk=_document_chunk(document),
                snippet=_snippet(document.text),
                used=number in cited,
            )
        )
    return cards, invalid


def _build_notices(answer: ChatRAGAnswer, cards: list[SourceCard], invalid: list[int]) -> list[str]:
    notices: list[str] = []
    if answer.degraded:
        notices.append("Ответ сформирован в режиме деградации: часть данных могла не попасть в контекст.")
    if not answer.documents:
        notices.append("В базе знаний не нашлось фрагментов по этому вопросу.")
    elif not any(card.used for card in cards):
        notices.append("В ответе нет ссылок на источники — проверьте его вручную.")
    if invalid:
        numbers = ", ".join(f"[{number}]" for number in invalid)
        notices.append(f"Модель сослалась на несуществующие источники: {numbers}. Такие маркеры не стали ссылками.")
    return notices


def _assemble_view(
    answer: ChatRAGAnswer,
    cards: list[SourceCard],
    invalid: list[int],
    related_questions: list[str],
) -> AnswerView:
    return AnswerView(
        text=answer.text,
        query_used=answer.rewritten_query,
        rewritten=answer.rewritten,
        cache_hit=answer.cache_hit,
        degraded=answer.degraded,
        sources=cards,
        invalid_citations=invalid,
        notices=_build_notices(answer, cards, invalid),
        related_questions=list(related_questions),
    )


def build_answer_view(answer: ChatRAGAnswer, related_questions: list[str] | None = None) -> AnswerView:
    cards, invalid = extract_citations(answer.text, answer.documents)
    return _assemble_view(answer, cards, invalid, related_questions or [])


class RelatedQuestionsGenerator:
    def __init__(
        self,
        llm: SyncOpenAILikeLLM,
        max_questions: int = 3,
        tracer: Tracer | None = None,
    ) -> None:
        self._llm = llm
        self._max_questions = max(0, max_questions)
        self._tracer = tracer or NoOpTracer()

    def generate(self, question: str, answer: ChatRAGAnswer, sources: list[SourceCard]) -> list[str]:
        used = [source for source in sources if source.used]
        if self._max_questions == 0 or answer.degraded or not used:
            return []
        sources_text = "; ".join(f"[{source.number}] {source.title}" for source in used)
        prompt = RELATED_QUESTIONS_PROMPT.substitute(
            {
                "question": question,
                "answer": answer.text[:RELATED_ANSWER_MAX_CHARS],
                "sources": sources_text,
                "count": self._max_questions,
            }
        )
        with self._tracer.span(
            "chat.related_questions",
            span_type="CHAIN",
            attributes={"sources_count": len(used)},
        ) as span:
            raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
            questions = self._parse_questions(raw, question, self._max_questions)
            span.set_attribute("questions_count", len(questions))
        return questions

    @staticmethod
    def _parse_questions(raw: str, question: str, max_questions: int) -> list[str]:
        try:
            data = json.loads(repair_json_string(raw))
        except (json.JSONDecodeError, TypeError, ValueError):
            return []
        if not isinstance(data, dict):
            return []
        items = data.get("questions")
        if not isinstance(items, list):
            return []
        normalized_question = " ".join(question.lower().split())
        seen: set[str] = set()
        questions: list[str] = []
        for item in items:
            if not isinstance(item, str):
                continue
            text = " ".join(item.split())
            if not text:
                continue
            key = text.lower()
            if key == normalized_question or key in seen:
                continue
            seen.add(key)
            questions.append(text)
            if len(questions) >= max_questions:
                break
        return questions


class AnswerPresenter:
    def __init__(self, related_generator: RelatedQuestionsGenerator | None = None) -> None:
        self._related_generator = related_generator

    def present(self, question: str, answer: ChatRAGAnswer) -> AnswerView:
        cards, invalid = extract_citations(answer.text, answer.documents)
        related_questions: list[str] = []
        if self._related_generator is not None:
            related_questions = self._related_generator.generate(question, answer, cards)
        return _assemble_view(answer, cards, invalid, related_questions)


def _source_location(source: SourceCard) -> str:
    parts: list[str] = []
    if source.source:
        parts.append(source.source)
    if source.chunk is not None:
        parts.append(f"чанк {source.chunk}")
    return ", ".join(parts)


def render_answer_card(view: AnswerView) -> str:
    lines = [view.text.strip(), ""]
    for notice in view.notices:
        lines.append(f"Внимание: {notice}")
    if view.notices:
        lines.append("")
    lines.append(
        f"Найдено фрагментов: {len(view.sources)}; использовано: {len(view.used_sources)}; "
        f"переформулирован: {'да' if view.rewritten else 'нет'}; из кэша: {'да' if view.cache_hit else 'нет'}"
    )
    lines.append(f"Поисковый запрос: {view.query_used}")
    if view.used_sources:
        lines.append("")
        lines.append("Источники:")
        for source in view.used_sources:
            location = _source_location(source)
            suffix = f" ({location})" if location else ""
            lines.append(f"[{source.number}] {source.title}{suffix} — {source.snippet}")
    if view.related_questions:
        lines.append("")
        lines.append("Связанные вопросы:")
        lines.extend(f"- {question}" for question in view.related_questions)
    return "\n".join(lines)


def _citation_anchor_id(card_id: str, number: int) -> str:
    return f"{card_id}-source-{number}"


def _format_inline_html(text: str) -> str:
    formatted = escape(text)
    formatted = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", formatted)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", formatted)


def _render_paragraph_html(paragraph: str, card_id: str, sources_count: int) -> str:
    parts: list[str] = []
    last = 0
    for match in CITATION_PATTERN.finditer(paragraph):
        parts.append(_format_inline_html(paragraph[last : match.start()]))
        number = int(match.group(1))
        if 1 <= number <= sources_count:
            anchor = _citation_anchor_id(card_id, number)
            parts.append(f'<a class="citation" href="#{escape(anchor, quote=True)}" title="К источнику {number}">[{number}]</a>')
        else:
            parts.append(f'<span class="citation-invalid" title="Источник не найден">[{number}]</span>')
        last = match.end()
    parts.append(_format_inline_html(paragraph[last:]))
    return "".join(parts).replace("\n", "<br>")


def _render_answer_html(text: str, card_id: str, sources_count: int) -> str:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text.strip()) if part.strip()]
    if not paragraphs:
        return '<p class="answer-empty">Пустой ответ</p>'
    rendered = [f"<p>{_render_paragraph_html(paragraph, card_id, sources_count)}</p>" for paragraph in paragraphs]
    return "\n".join(rendered)


def render_answer_card_html(question: str, view: AnswerView, card_id: str = "answer-card") -> str:
    used = view.used_sources
    parts: list[str] = []
    parts.append(f'<article class="answer-card" id="{escape(card_id, quote=True)}">')

    # Заголовок с вопросом
    parts.append('  <header class="card-header">')
    parts.append('    <div class="eyebrow">Вопрос пользователя</div>')
    parts.append(f'    <h2>{escape(question)}</h2>')
    parts.append("  </header>")

    # Источники — компактная сетка над ответом (стиль Perplexity)
    if used:
        parts.append('  <section class="sources">')
        parts.append("    <h3>Источники ответа</h3>")
        parts.append('    <div class="sources-grid">')
        for source in used:
            anchor = _citation_anchor_id(card_id, source.number)
            location = _source_location(source)
            parts.append(f'      <div class="source-card" id="{escape(anchor, quote=True)}">')
            parts.append(
                f'        <div class="source-head"><span class="source-number">[{source.number}]</span>'
                f'<strong>{escape(source.title)}</strong></div>'
            )
            parts.append(f'        <blockquote>{escape(source.snippet)}</blockquote>')
            if location:
                parts.append(f'        <div class="source-location">{escape(location)}</div>')
            parts.append("      </div>")
        parts.append("    </div>")
        parts.append("  </section>")

    # Текст ответа
    parts.append('  <section class="answer-text">')
    parts.append(_render_answer_html(view.text, card_id, len(view.sources)))
    parts.append("  </section>")

    # Предупреждения
    if view.notices:
        parts.append('  <div class="notices" role="status">')
        for notice in view.notices:
            parts.append(f'    <div class="notice">{escape(notice)}</div>')
        parts.append("  </div>")

    # Метаданные
    badges = [
        f"Фрагментов: {len(view.sources)}",
        f"Источников: {len(used)}",
    ]
    if view.rewritten:
        badges.append("Запрос переформулирован")
    if view.cache_hit:
        badges.append("Из кэша")
    if view.degraded:
        badges.append("Деградация")
    parts.append('  <div class="meta-row">')
    parts.append("    " + "".join(f'<span class="badge">{escape(badge)}</span>' for badge in badges))
    parts.append('    <details class="query-used"><summary>Как я понял вопрос</summary>')
    parts.append(f"      <p>{escape(view.query_used)}</p>")
    parts.append("    </details>")
    parts.append("  </div>")

    # Все найденные фрагменты
    if view.sources:
        parts.append('  <details class="found-fragments">')
        parts.append(f"    <summary>Найденные фрагменты ({len(view.sources)})</summary>")
        parts.append('    <ul class="fragment-list">')
        for source in view.sources:
            status = "использован" if source.used else "не процитирован"
            css = "fragment used" if source.used else "fragment"
            parts.append(
                f'      <li class="{css}"><span class="fragment-status">{status}</span> '
                f"[{source.number}] {escape(source.title)} — {escape(source.snippet)}</li>"
            )
        parts.append("    </ul>")
        parts.append("  </details>")

    # Связанные вопросы — вертикальные строки
    if view.related_questions:
        parts.append('  <section class="related">')
        parts.append("    <h3>Связанные вопросы</h3>")
        parts.append('    <ul class="related-list">')
        for question_text in view.related_questions:
            parts.append(f'      <li><span class="related-question">{escape(question_text)}</span></li>')
        parts.append("    </ul>")
        parts.append("  </section>")

    # Фидбэк
    message_id = escape(card_id, quote=True)
    parts.append('  <footer class="feedback">')
    parts.append("    <span>Ответ полезен?</span>")
    parts.append(
        f'    <button type="button" class="feedback-button" data-feedback="up" data-message="{message_id}">Полезно</button>'
    )
    parts.append(
        f'    <button type="button" class="feedback-button" data-feedback="down" data-message="{message_id}">Не полезно</button>'
    )
    parts.append("  </footer>")

    parts.append("</article>")
    return "\n".join(parts)


_PAGE_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Карточка ответа RAG — AI HelpDesk</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f8fa;
      --card: #ffffff;
      --text: #1f2937;
      --muted: #8a94a6;
      --border: #e6e8ee;
      --accent: #2563eb;
      --accent-soft: #eff4ff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }
    .page { max-width: 760px; margin: 0 auto; padding: 24px 16px 48px; }
    .page-header { margin-bottom: 16px; }
    .page-header h1 { margin: 2px 0 0; font-size: 22px; line-height: 1.25; font-weight: 650; }
    .eyebrow { color: var(--muted); font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; }
    .answer-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px 20px;
      margin-bottom: 18px;
    }
    .card-header h2 { margin: 2px 0 14px; font-size: 17px; font-weight: 650; line-height: 1.35; color: #111827; }

    /* --- Источники: компактная сетка --- */
    .sources { margin-bottom: 16px; }
    .sources h3, .related h3 {
      margin: 0 0 8px;
      color: var(--muted);
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }
    .sources-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 8px; }
    .source-card {
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      background: #fbfcfe;
      scroll-margin-top: 16px;
      min-width: 0;
      transition: border-color 0.15s, box-shadow 0.15s;
    }
    .source-card:target { border-color: #93c5fd; box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.12); }
    .source-head { display: flex; align-items: center; gap: 6px; font-size: 12.5px; }
    .source-number {
      flex: none;
      padding: 1px 5px;
      border-radius: 5px;
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 11px;
      font-weight: 700;
      line-height: 1.4;
    }
    .source-head strong {
      flex: 1;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-weight: 600;
      color: #111827;
    }
    .source-card blockquote {
      margin: 6px 0 0;
      font-size: 12px;
      line-height: 1.5;
      color: #64748b;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .source-location { margin-top: 6px; color: #9aa4b2; font-size: 10.5px; }

    /* --- Текст ответа и цитаты --- */
    .answer-text p { margin: 0 0 10px; font-size: 14.5px; line-height: 1.7; color: #1f2937; }
    .answer-text p:last-child { margin-bottom: 0; }
    .answer-text code { padding: 1px 4px; border-radius: 4px; background: #eef2f7; font-size: 0.9em; }
    .citation {
      display: inline-block;
      margin: 0 1px;
      padding: 0 4px;
      border-radius: 5px;
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 0.72em;
      font-weight: 600;
      line-height: 1.5;
      text-decoration: none;
      vertical-align: super;
      transition: background 0.15s;
    }
    .citation:hover { background: #dbe7ff; }
    .citation-invalid {
      display: inline-block;
      padding: 0 4px;
      border-radius: 5px;
      background: #fee2e2;
      color: #b91c1c;
      font-size: 0.72em;
      font-weight: 600;
      vertical-align: super;
    }
    .answer-empty { color: #94a3b8; }

    /* --- Предупреждения --- */
    .notices { margin-top: 14px; display: grid; gap: 6px; }
    .notice {
      background: #fff7e6;
      border-left: 3px solid #f59e0b;
      border-radius: 6px;
      padding: 8px 10px;
      font-size: 12.5px;
      color: #7c5a12;
    }

    /* --- Метаданные --- */
    .meta-row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 16px; }
    .badge {
      display: inline-block;
      padding: 2px 7px;
      border-radius: 999px;
      background: #f1f3f7;
      color: #6b7280;
      font-size: 11px;
      line-height: 1.6;
    }
    .query-used { margin-left: auto; font-size: 12px; color: var(--muted); }
    .query-used summary { cursor: pointer; }
    .query-used p { margin: 6px 0 0; color: var(--text); }

    /* --- Все фрагменты --- */
    .found-fragments { margin-top: 14px; border-top: 1px solid #eef0f4; padding-top: 10px; font-size: 12px; }
    .found-fragments summary { cursor: pointer; color: var(--muted); }
    .fragment-list { margin: 8px 0 0; padding-left: 18px; color: #6b7280; }
    .fragment { margin-bottom: 6px; line-height: 1.5; }
    .fragment-status {
      display: inline-block;
      margin-right: 4px;
      padding: 1px 6px;
      border-radius: 999px;
      background: #eef2f7;
      color: #6b7280;
      font-size: 10.5px;
    }
    .fragment.used .fragment-status { background: #dcfce7; color: #166534; }

    /* --- Связанные вопросы (вертикальные строки) --- */
    .related { margin-top: 18px; }
    .related-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; }
    .related-list li { margin: 0; }
    .related-question {
      display: flex;
      align-items: center;
      gap: 8px;
      width: 100%;
      padding: 8px 10px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: #fbfcfe;
      color: #1f2937;
      font-size: 13px;
      line-height: 1.4;
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s;
    }
    .related-question:hover { background: #f4f7fc; border-color: #cfd6e2; }
    .related-question::after {
      content: "›";
      margin-left: auto;
      color: #9aa4b2;
      font-size: 16px;
      line-height: 1;
    }

    /* --- Фидбэк --- */
    .feedback {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 16px;
      padding-top: 12px;
      border-top: 1px solid #eef0f4;
      color: var(--muted);
      font-size: 12px;
    }
    .feedback-button {
      border: 1px solid #e2e5ec;
      border-radius: 7px;
      background: #ffffff;
      padding: 4px 9px;
      color: #374151;
      font: inherit;
      font-size: 12px;
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s;
    }
    .feedback-button:hover { background: #f6f8fb; border-color: #cfd6e2; }

    @media (max-width: 640px) {
      .answer-card { padding: 16px; }
      .query-used { margin-left: 0; width: 100%; }
      .sources-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <main class="page">
    <header class="page-header">
      <div class="eyebrow">Демо карточки ответа</div>
      <h1>Как приложение показывает ответ RAG</h1>
    </header>
    <!--CARDS-->
  </main>
</body>
</html>
"""


def render_answer_page(cards: list[tuple[str, AnswerView]]) -> str:
    articles = "\n".join(
        render_answer_card_html(question, view, card_id=f"answer-{index}")
        for index, (question, view) in enumerate(cards, start=1)
    )
    return _PAGE_TEMPLATE.replace("<!--CARDS-->", articles)