from collections.abc import Callable
from dataclasses import dataclass
import json
from string import Template

from src.components.llm import InputMessage, SyncOpenAILikeLLM
from src.components.utils import repair_json_string


@dataclass
class AgentTool:
    name: str
    description: str
    run: Callable[[str], str]


@dataclass
class AgentStep:
    action: str
    tool_name: str | None = None
    tool_input: str | None = None
    observation: str | None = None


@dataclass
class AgentAnswer:
    text: str
    steps: list[AgentStep]


def _parse_action(raw: str) -> dict | None:
    text = repair_json_string(raw)
    start = text.find("{")
    if start == -1:
        return None
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


class AgenticRAG:
    AGENT_PROMPT = Template(
        "You solve a user question with tools. At each step respond ONLY with a JSON object.\n"
        "Available tools:\n$tools\n\n"
        'To call a tool return {"action": "tool", "tool": "tool_name", "input": "input string"}.\n'
        'When you know the final answer return {"action": "finish", "answer": "..."}.\n'
        "If arithmetic is needed, call the calculator tool instead of calculating in your head.\n"
        "Answer in the language of the question. Use at most $max_steps steps.\n\n"
        "Question: $query\n\nPrevious actions and observations:\n$history"
    )
    FINAL_PROMPT = Template(
        "Answer the user question using the observations collected by the agent. "
        "If the observations are not enough, say so. Use the language of the question.\n"
        "Question: $query\n\nObservations:\n$history"
    )

    def __init__(self, llm: SyncOpenAILikeLLM, tools: list[AgentTool], max_steps: int = 5) -> None:
        self._llm = llm
        self._tools = {tool.name: tool for tool in tools}
        self._max_steps = max_steps

    def _tools_description(self) -> str:
        if not self._tools:
            return "(нет инструментов)"
        return "\n".join(f"- {tool.name}: {tool.description}" for tool in self._tools.values())

    def _format_history(self, steps: list[AgentStep]) -> str:
        if not steps:
            return "(пока нет действий)"
        lines = []
        for index, step in enumerate(steps, start=1):
            if step.action == "tool":
                lines.append(f"{index}. tool {step.tool_name} input={step.tool_input!r} -> observation: {step.observation}")
            else:
                lines.append(f"{index}. {step.action}: {step.observation}")
        return "\n".join(lines)

    def _final_answer(self, query: str, steps: list[AgentStep]) -> str:
        prompt = self.FINAL_PROMPT.substitute({"query": query, "history": self._format_history(steps)})
        return self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content

    def generate(self, query: str) -> AgentAnswer:
        steps: list[AgentStep] = []
        for _ in range(self._max_steps):
            prompt = self.AGENT_PROMPT.substitute(
                {
                    "tools": self._tools_description(),
                    "max_steps": self._max_steps,
                    "query": query,
                    "history": self._format_history(steps),
                }
            )
            raw = self._llm.generate_answer([InputMessage(role="user", content=prompt)]).content
            data = _parse_action(raw)
            if not isinstance(data, dict) or data.get("action") not in ("tool", "finish"):
                steps.append(AgentStep(action="invalid", observation="Не удалось разобрать действие агента."))
                break
            if data["action"] == "finish":
                answer = data.get("answer")
                if isinstance(answer, str) and answer.strip():
                    steps.append(AgentStep(action="finish"))
                    return AgentAnswer(text=answer.strip(), steps=steps)
                steps.append(AgentStep(action="invalid", observation="Не удалось разобрать действие агента."))
                break

            tool_name = data.get("tool") if isinstance(data.get("tool"), str) else ""
            tool_input = data.get("input") if isinstance(data.get("input"), str) else ""
            tool = self._tools.get(tool_name)
            if tool is None:
                observation = f"Ошибка: неизвестный инструмент {tool_name!r}."
            else:
                try:
                    observation = str(tool.run(tool_input))
                except Exception as error:  # noqa: BLE001
                    observation = f"Ошибка инструмента {tool_name}: {error}"
            steps.append(AgentStep(action="tool", tool_name=tool_name, tool_input=tool_input, observation=observation))

        final_text = self._final_answer(query, steps)
        return AgentAnswer(text=final_text, steps=steps)
