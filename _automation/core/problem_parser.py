"""Extrai título, enunciado e exemplos do texto copiado da descrição do LeetCode."""

from __future__ import annotations

import re
from dataclasses import dataclass

from core.errors import AutomationError

TITLE_RE = re.compile(r"^(\d+)\.\s+(.+)$")
INPUT_END_RE = re.compile(r"^(Example\s*\d*\s*:|Constraints:)", re.I)
OUTPUT_END_RE = re.compile(
    r"^(Explanation:|Input:|Example\s*\d*\s*:|Constraints:|Follow[- ]?up:)", re.I
)
TAIL_RE = re.compile(
    r"^(Accepted|Submissions|Acceptance Rate|Seen this question|"
    r"Similar Questions|Related Topics)\b",
    re.I,
)

# Textos de botões e etiquetas da página que vêm junto quando se copia.
NOISE_LINES = {
    "solved", "attempted", "easy", "medium", "hard", "topics", "companies",
    "hint", "hints", "original", "python", "python3", "premium",
}


@dataclass(frozen=True)
class Example:
    input_text: str
    output_text: str


@dataclass(frozen=True)
class Problem:
    number: int | None
    title: str | None
    statement_lines: list[str]
    examples: list[Example]


def parse_problem(text: str) -> Problem:
    lines = text.replace("\xa0", " ").replace("\u200b", "").splitlines()

    number = None
    title = None
    body_start = 0
    for index, line in enumerate(lines[:15]):
        match = TITLE_RE.match(line.strip())
        if match:
            number, title = int(match.group(1)), match.group(2).strip()
            body_start = index + 1
            break

    body = [line for line in lines[body_start:] if line.strip().lower() not in NOISE_LINES]

    for index, line in enumerate(body):
        stripped = line.strip()
        if len(stripped) < 60 and TAIL_RE.match(stripped):
            body = body[:index]
            break

    statement = _tidy(body)
    if not statement:
        raise AutomationError("Não achei o enunciado no texto copiado.")

    return Problem(number, title, statement, _parse_examples(statement))


def _tidy(lines: list[str]) -> list[str]:
    """Tira espaços no fim, junta linhas em branco repetidas e limpa as pontas."""
    tidy: list[str] = []
    for line in lines:
        if not line.strip():
            if tidy and tidy[-1]:
                tidy.append("")
            continue
        tidy.append(line.rstrip())

    while tidy and not tidy[-1]:
        tidy.pop()
    return tidy


def _parse_examples(lines: list[str]) -> list[Example]:
    examples: list[Example] = []
    index = 0

    while index < len(lines):
        line = lines[index].strip()
        if not line.startswith("Input:"):
            index += 1
            continue

        input_parts = [line[len("Input:"):].strip()]
        index += 1
        while index < len(lines):
            current = lines[index].strip()
            if current.startswith("Output:") or INPUT_END_RE.match(current):
                break
            input_parts.append(current)
            index += 1

        if index >= len(lines) or not lines[index].strip().startswith("Output:"):
            continue

        output_parts = [lines[index].strip()[len("Output:"):].strip()]
        index += 1
        while index < len(lines):
            current = lines[index].strip()
            if not current or OUTPUT_END_RE.match(current):
                break
            output_parts.append(current)
            index += 1

        examples.append(
            Example(
                " ".join(part for part in input_parts if part),
                " ".join(part for part in output_parts if part),
            )
        )

    return examples
