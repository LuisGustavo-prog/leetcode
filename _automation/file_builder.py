"""Monta o texto do arquivo .py no modelo usado nos exercícios."""

from __future__ import annotations

import ast
from dataclasses import dataclass

from code_parser import StarterCode
from problem_parser import Problem

QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})


@dataclass(frozen=True)
class BuildResult:
    content: str
    warnings: list[str]


def build_file(problem: Problem, starter: StarterCode) -> BuildResult:
    warnings: list[str] = []

    comments = [f"# {line}" if line else "" for line in problem.statement_lines]
    parts = ["\n".join(comments), ""]

    if starter.method is None:
        warnings.append(
            "Não achei 'class Solution' com um método (problema de design?). "
            "Copiei o código inicial como veio e não gerei os prints."
        )
        parts.append(starter.raw)
    else:
        signature = ", ".join(["self", *starter.params])
        parts.append(
            "class Solution(object):\n"
            f"    def {starter.method}({signature}):\n"
            "        pass"
        )
        parts.append("")
        parts.append("sol = Solution()")
        parts.extend(_print_lines(problem, starter, warnings))

    if starter.uses_nodes:
        warnings.append(
            "Este problema usa ListNode/TreeNode: os prints podem precisar de ajuste."
        )

    return BuildResult("\n".join(parts) + "\n", warnings)


def _print_lines(problem: Problem, starter: StarterCode, warnings: list[str]) -> list[str]:
    if not problem.examples:
        warnings.append("Não encontrei nenhum par Input/Output no enunciado.")
        return []

    lines = []
    for number, example in enumerate(problem.examples, start=1):
        call = f"sol.{starter.method}({example.input_text.translate(QUOTES)})"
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
