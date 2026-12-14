"""Decide o que muda no README (marcar ou desmarcar) e aplica a mudança no texto.

Só trabalha com texto, não toca no disco. A edição mexe apenas no caractere
dentro dos colchetes, então quebras de linha (CRLF) e o resto do README ficam iguais.
"""

from __future__ import annotations

from dataclasses import dataclass

from core.readme_reader import ReadmeItem, normalize_title


@dataclass(frozen=True)
class FileStatus:
    """O que um arquivo de exercício diz no DONE."""

    title: str  # título tirado do nome do arquivo
    done: bool
    label: str  # caminho para mostrar nas mensagens


@dataclass(frozen=True)
class Change:
    item: ReadmeItem
    checked: bool  # novo estado do checkbox


@dataclass(frozen=True)
class SyncPlan:
    changes: list[Change]
    warnings: list[str]


def status_key(title: str) -> str:
    return normalize_title(title)


def plan_changes(items: list[ReadmeItem], statuses: dict[str, FileStatus]) -> SyncPlan:
    """Compara o checkbox do README com o DONE de cada arquivo.

    Exercício do README sem arquivo (ou arquivo sem DONE) não entra em statuses
    e, por isso, nunca é alterado.
    """
    changes: list[Change] = []
    matched: set[str] = set()

    for item in items:
        key = status_key(item.exercise.title)
        status = statuses.get(key)
        if status is None:
            continue
        matched.add(key)
        if status.done != item.checked:
            changes.append(Change(item, status.done))

    warnings = [
        f'{status.label} tem DONE, mas "{status.title}" não está no README.'
        for key, status in statuses.items()
        if key not in matched
    ]
    return SyncPlan(changes, warnings)


def set_marks(text: str, changes: list[Change]) -> str:
    """Troca só o [ ] ou [x] das linhas indicadas, mantendo o resto do texto igual."""
    lines = text.splitlines(keepends=True)
    for change in changes:
        item = change.item
        line = lines[item.line_index]
        column = item.mark_column
        lines[item.line_index] = line[:column] + ("x" if change.checked else " ") + line[column + 1 :]
    return "".join(lines)
