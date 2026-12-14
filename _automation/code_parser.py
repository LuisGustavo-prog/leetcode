"""Extrai o nome do método e dos parâmetros do código inicial do LeetCode."""

from __future__ import annotations

import re
from dataclasses import dataclass

from errors import AutomationError

CLASS_RE = re.compile(r"^class\s+Solution\b", re.M)
DEF_RE = re.compile(r"^[ \t]+def\s+(\w+)\s*\(", re.M)
NODE_RE = re.compile(r"\b(ListNode|TreeNode|Node)\b")


@dataclass(frozen=True)
class StarterCode:
    method: str | None  # None quando não há classe Solution (problemas de design)
    params: list[str]
    raw: str
    uses_nodes: bool


def parse_starter_code(text: str) -> StarterCode:
    code = "\n".join(text.replace("\xa0", " ").splitlines()).strip()

    if not re.search(r"\b(class|def)\s+\w+", code):
        raise AutomationError(
            "O segundo texto não parece código Python. Copie o conteúdo do "
            "editor do LeetCode (Ctrl+A e Ctrl+C dentro do editor)."
        )

    uses_nodes = bool(NODE_RE.search(code))

    class_match = CLASS_RE.search(code)
    if not class_match:
        return StarterCode(None, [], code, uses_nodes)

    rest = code[class_match.end():]
    for def_match in DEF_RE.finditer(rest):
        if def_match.group(1) == "__init__":
            continue
        inside = _inside_parentheses(rest, def_match.end() - 1)
        if inside is None:
            break
        return StarterCode(def_match.group(1), _param_names(inside), code, uses_nodes)

    return StarterCode(None, [], code, uses_nodes)


def _inside_parentheses(text: str, open_index: int) -> str | None:
    depth = 0
    for index in range(open_index, len(text)):
        if text[index] == "(":
            depth += 1
        elif text[index] == ")":
            depth -= 1
            if depth == 0:
                return text[open_index + 1:index]
    return None


def _param_names(signature: str) -> list[str]:
    names = []
    for part in _split_top_level(signature):
        name = re.split(r"[:=]", part)[0].strip().lstrip("*")
        if name and name != "self":
            names.append(name)
    return names


def _split_top_level(text: str) -> list[str]:
    """Divide por vírgulas fora de colchetes (ex: Dict[str, int])."""
    parts: list[str] = []
    current: list[str] = []
    depth = 0

    for char in text:
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1

        if char == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)

    parts.append("".join(current))
    return parts
