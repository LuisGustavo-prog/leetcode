"""Lê a classe do código inicial do LeetCode: nome da classe e todos os métodos."""

from __future__ import annotations

import re
from dataclasses import dataclass

from core.errors import AutomationError

CLASS_RE = re.compile(r"^class\s+(\w+)", re.M)
DEF_RE = re.compile(r"^[ \t]+def\s+(\w+)\s*\(", re.M)
CODE_AT_COLUMN_ZERO_RE = re.compile(r"^[^\s#]", re.M)
NODE_RE = re.compile(r"\b(ListNode|TreeNode|Node)\b")


@dataclass(frozen=True)
class Method:
    name: str
    params: list[str]


@dataclass(frozen=True)
class StarterCode:
    class_name: str | None  # None quando o código não tem nenhuma classe
    methods: list[Method]  # todos os métodos da classe, na ordem (inclui __init__)
    raw: str
    uses_nodes: bool

    @property
    def main_method(self) -> Method | None:
        """O método único de um problema comum (class Solution, sem __init__).

        Só nesse caso dá para gerar os prints dos exemplos.
        """
        if (
            self.class_name == "Solution"
            and len(self.methods) == 1
            and self.methods[0].name != "__init__"
        ):
            return self.methods[0]
        return None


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

    return StarterCode(
        class_match.group(1), _read_methods(_class_body(code, class_match)), code, uses_nodes
    )


def _class_body(code: str, class_match: re.Match) -> str:
    """Texto da classe: vai até a primeira linha de código fora da indentação."""
    rest = code[class_match.end():]
    first_line_end = rest.find("\n")
    if first_line_end == -1:
        return rest

    end = CODE_AT_COLUMN_ZERO_RE.search(rest, first_line_end)
    return rest[: end.start()] if end else rest


def _read_methods(body: str) -> list[Method]:
    methods = []
    for def_match in DEF_RE.finditer(body):
        inside = _inside_parentheses(body, def_match.end() - 1)
        if inside is not None:
            methods.append(Method(def_match.group(1), _param_names(inside)))
    return methods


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
