"""Lê a constante DONE de um exercício, sem executar o arquivo.

Todo exercício criado pela ferramenta termina com uma linha `DONE = False`.
Quando o exercício fica pronto, a linha vira `DONE = True` e o sync marca o x no README.
"""

from __future__ import annotations

import ast
import re

from core.errors import AutomationError

DONE_NAME = "DONE"
DONE_LINE = f"{DONE_NAME} = False"  # linha que o file_builder coloca no fim do arquivo

NUMBER_PREFIX_RE = re.compile(r"^\d+\.\s+")


def read_done(source: str) -> bool | None:
    """Devolve True ou False conforme o DONE do arquivo, ou None se não existir.

    O código é só analisado (ast), nunca executado. Se o DONE aparecer mais de
    uma vez, vale o último, como no Python.
    """
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as error:
        line = getattr(error, "lineno", None)
        where = f" (linha {line})" if line else ""
        raise AutomationError(f"erro de sintaxe{where}, não consegui ler o {DONE_NAME}.")

    found: bool | None = None
    for node in tree.body:
        value = _done_value(node)
        if value is None:
            continue
        if not (isinstance(value, ast.Constant) and isinstance(value.value, bool)):
            raise AutomationError(f"o {DONE_NAME} precisa ser True ou False.")
        found = value.value
    return found


def title_from_filename(name: str) -> str:
    """'04. Permutation in String.py' vira 'Permutation in String'."""
    stem = name[:-3] if name.endswith(".py") else name
    return NUMBER_PREFIX_RE.sub("", stem, count=1)


def _done_value(node: ast.stmt) -> ast.expr | None:
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign) and node.value is not None:
        targets = [node.target]
    else:
        return None

    if any(isinstance(target, ast.Name) and target.id == DONE_NAME for target in targets):
        return node.value
    return None
