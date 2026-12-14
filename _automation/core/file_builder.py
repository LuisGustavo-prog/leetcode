"""Monta o texto do arquivo .py no modelo usado nos exercícios."""

from __future__ import annotations

import ast
from dataclasses import dataclass

from core.code_parser import Method, StarterCode
from core.done_reader import DONE_LINE
from core.problem_parser import Problem

QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})


@dataclass(frozen=True)
class BuildResult:
    content: str
    warnings: list[str]


def build_file(problem: Problem, starter: StarterCode) -> BuildResult:
    warnings: list[str] = []

    comments = [f"# {line}" if line else "" for line in problem.statement_lines]
    parts = ["\n".join(comments), ""]

    method = starter.main_method
    if starter.class_name is None or not starter.methods:
        warnings.append(
            "Não achei uma classe com métodos no código inicial. "
            "Copiei o código como veio e não gerei os prints."
        )
        parts.append(starter.raw)
    elif method is None:
        warnings.append(
            "A classe tem mais de um método (ou um __init__), então copiei o "
            "esqueleto completo e não gerei os prints, porque esses problemas "
            "usam outro formato de exemplo."
        )
        parts.append(_class_skeleton(starter))
    else:
        parts.append(_class_skeleton(starter))
        parts.append("")
        parts.append("sol = Solution()")
        parts.extend(_print_lines(problem, method, warnings))

    if starter.uses_nodes:
        warnings.append(
            "Este problema usa ListNode/TreeNode: os prints podem precisar de ajuste."
        )

    body = "\n".join(parts).rstrip()
    return BuildResult(f"{body}\n\n{DONE_LINE}\n", warnings)


def _class_skeleton(starter: StarterCode) -> str:
    blocks = []
    for method in starter.methods:
        signature = ", ".join(["self", *method.params])
        blocks.append(f"    def {method.name}({signature}):\n        pass")
    return f"class {starter.class_name}(object):\n" + "\n\n".join(blocks)


def _print_lines(problem: Problem, method: Method, warnings: list[str]) -> list[str]:
    if not problem.examples:
        warnings.append("Não encontrei nenhum par Input/Output no enunciado.")
        return []

    lines = []
    for number, example in enumerate(problem.examples, start=1):
        call = f"sol.{method.name}({example.input_text.translate(QUOTES)})"
        text = f"print({call}) # Output: {example.output_text}"
        try:
            ast.parse(call, mode="eval")
        except SyntaxError:
            warnings.append(
                f"O Input do exemplo {number} não virou código válido; "
                "deixei o print comentado."
            )
            text = f"# {text}"
        lines.append(text)
    return lines
