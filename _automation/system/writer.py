"""Valida os caminhos, cria pasta e arquivo do exercício e abre no VS Code."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from core.errors import AutomationError
from core.readme_reader import Exercise

LINE_ENDING = "\r\n"  # mesmo padrão dos arquivos que já existem no repositório
INVALID_CHARS = set('<>:"/\\|?*')


def folder_name(exercise: Exercise) -> str:
    return f"{exercise.section_number:02d}. {exercise.section_name}"


def file_name(exercise: Exercise) -> str:
    return f"{exercise.position:02d}. {exercise.title}.py"


def plan_paths(root: Path, exercises_dir: Path, exercise: Exercise) -> tuple[Path, Path]:
    """Devolve (pasta, arquivo) dentro de exercises_dir. root só serve para a mensagem de erro."""
    folder_label = folder_name(exercise)
    file_label = file_name(exercise)
    _check_name(folder_label, "título da seção no README")
    _check_name(file_label, "título do exercício no README")

    folder = exercises_dir / folder_label
    file = folder / file_label
    if file.exists():
        raise AutomationError(f"O arquivo já existe: {file.relative_to(root).as_posix()}")

    return folder, file


def write_exercise(folder: Path, file: Path, content: str) -> bool:
    """Cria a pasta (se faltar) e o arquivo. Devolve True se a pasta foi criada agora."""
    folder_created = not folder.exists()
    folder.mkdir(parents=True, exist_ok=True)
    with open(file, "x", encoding="utf-8", newline=LINE_ENDING) as handle:
        handle.write(content)
    return folder_created


def remove_exercise(file: Path, folder: Path, remove_folder: bool) -> bool:
    """Apaga o arquivo e, se pedido, a pasta, mas só quando ela está vazia.

    Usa rmdir (nunca rmtree), então nada além do arquivo e de uma pasta vazia
    pode sumir. Devolve True se a pasta foi removida.
    """
    file.unlink(missing_ok=True)
    if not remove_folder:
        return False
    try:
        folder.rmdir()
    except OSError:
        return False  # não está vazia (ou já não existe): fica como está
    return True


def open_in_editor(file: Path) -> None:
    code = shutil.which("code")
    if not code:
        print("(Comando 'code' não encontrado, abra o arquivo manualmente.)")
        return

    try:
        subprocess.Popen([code, "-r", str(file)])
    except OSError:
        print("(Não consegui abrir o VS Code, abra o arquivo manualmente.)")


def _check_name(name: str, origin: str) -> None:
    bad = sorted(set(name) & INVALID_CHARS)
    if bad:
        raise AutomationError(
            f'O nome "{name}" ({origin}) tem caracteres que o Windows não '
            f'aceita: {" ".join(bad)}. Ajuste o título no README.'
        )
