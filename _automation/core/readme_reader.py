"""Lê o README da raiz e descobre pasta e posição de cada exercício.

Este módulo só lê. Quem altera o README é o sync (core/readme_sync.py).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path

from core.errors import AutomationError

SECTION_RE = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
ITEM_RE = re.compile(r"^-\s+\[(?P<mark>[ xX])\]\s+(?P<title>.+?)\s*$")


@dataclass(frozen=True)
class Exercise:
    section_number: int
    section_name: str
    position: int  # posição do exercício dentro da seção, começando em 1
    title: str


@dataclass(frozen=True)
class ReadmeItem:
    """Uma linha de exercício do README, com o estado do checkbox."""

    exercise: Exercise
    checked: bool
    line_index: int  # linha dentro do texto do README, começando em 0
    mark_column: int  # coluna do caractere dentro dos colchetes ([x] ou [ ])


def normalize_title(title: str) -> str:
    """Deixa só letras e números em minúsculas, para comparar títulos."""
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def parse_items(text: str) -> list[ReadmeItem]:
    """Acha todos os itens '- [ ] Título' e a seção de cada um."""
    items: list[ReadmeItem] = []
    section: tuple[int, str] | None = None
    position = 0

    for index, raw_line in enumerate(text.splitlines(keepends=True)):
        line = raw_line.rstrip("\r\n")

        section_match = SECTION_RE.match(line)
        if section_match:
            section = (int(section_match.group(1)), section_match.group(2))
            position = 0
            continue

        item_match = ITEM_RE.match(line)
        if item_match and section:
            position += 1
            exercise = Exercise(section[0], section[1], position, item_match.group("title"))
            items.append(
                ReadmeItem(
                    exercise=exercise,
                    checked=item_match.group("mark") in "xX",
                    line_index=index,
                    mark_column=item_match.start("mark"),
                )
            )

    return items


def read_exercises(readme_path: Path) -> list[Exercise]:
    if not readme_path.exists():
        raise AutomationError(f"Não encontrei o README em {readme_path}.")

    text = readme_path.read_text(encoding="utf-8-sig")
    exercises = [item.exercise for item in parse_items(text)]

    if not exercises:
        raise AutomationError(
            "Não achei nenhum exercício no README (esperado: seções '## 1. Nome' "
            "com itens '- [ ] Título')."
        )

    return exercises


def find_exercise(exercises: list[Exercise], title: str) -> Exercise:
    wanted = normalize_title(title)
    by_normalized = {normalize_title(exercise.title): exercise for exercise in exercises}

    if wanted in by_normalized:
        return by_normalized[wanted]

    message = f'Não encontrei "{title}" no README.'
    close = get_close_matches(wanted, list(by_normalized), n=3, cutoff=0.6)
    if close:
        names = ", ".join(by_normalized[key].title for key in close)
        message += f" Mais parecidos: {names}."
    message += " Confira se o título no README é igual ao do LeetCode."
    raise AutomationError(message)
