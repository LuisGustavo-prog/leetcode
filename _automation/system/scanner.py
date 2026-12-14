"""Percorre a pasta de exercícios e lê o DONE de cada arquivo."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core.done_reader import DONE_NAME, read_done, title_from_filename
from core.errors import AutomationError
from core.readme_sync import FileStatus, status_key


@dataclass(frozen=True)
class ScanResult:
    statuses: dict[str, FileStatus]  # chave: título normalizado
    warnings: list[str]


def scan_exercises(exercises_dir: Path) -> ScanResult:
    """Lê o DONE de todo .py dentro de exercises_dir (sem executar nada).

    Arquivos sem a constante (os exercícios antigos) são ignorados.
    """
    statuses: dict[str, FileStatus] = {}
    warnings: list[str] = []

    if not exercises_dir.is_dir():
        return ScanResult(statuses, warnings)

    for file in sorted(exercises_dir.rglob("*.py")):
        label = file.relative_to(exercises_dir.parent).as_posix()

        try:
            source = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            warnings.append(f"Não consegui ler {label}.")
            continue

        if DONE_NAME not in source:
            continue  # exercício antigo, sem a constante

        try:
            done = read_done(source)
        except AutomationError as error:
            warnings.append(f"{label}: {error}")
            continue
        if done is None:
            continue

        title = title_from_filename(file.name)
        key = status_key(title)
        if key in statuses:
            warnings.append(
                f'Dois arquivos com o título "{title}" ({statuses[key].label} e {label}); '
                "ignorei o segundo."
            )
            continue
        statuses[key] = FileStatus(title, done, label)

    return ScanResult(statuses, warnings)
