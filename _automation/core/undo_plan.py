"""Decide o que o desfazer apaga. Só trabalha com dados, não toca no disco.

O registro guarda a última criação: o caminho do arquivo, se a pasta do
tópico nasceu junto e o hash do conteúdo original. O hash serve para avisar
quando o arquivo foi editado depois de criado.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from core.errors import AutomationError


@dataclass(frozen=True)
class CreationRecord:
    """A última coisa que a ferramenta criou."""

    file: str  # caminho relativo à raiz, com "/" (ex: exercises/02. Two Pointers/01. X.py)
    folder_created: bool  # a pasta do tópico foi criada junto com o arquivo
    sha256: str  # hash do conteúdo logo depois de criado


@dataclass(frozen=True)
class UndoPlan:
    file: Path
    folder: Path  # pasta do tópico, só removida se foi criada junto e ficou vazia
    remove_folder: bool
    missing: bool  # o arquivo já não existe
    edited: bool  # o conteúdo mudou desde a criação


def content_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def record_to_dict(record: CreationRecord) -> dict:
    return {
        "file": record.file,
        "folder_created": record.folder_created,
        "sha256": record.sha256,
    }


def record_from_dict(data: object) -> CreationRecord:
    """Valida o que veio do JSON, para um histórico estragado não apagar nada errado."""
    if not isinstance(data, dict):
        raise AutomationError(_BAD_HISTORY)
    file = data.get("file")
    folder_created = data.get("folder_created")
    sha256 = data.get("sha256")
    if not isinstance(file, str) or not file:
        raise AutomationError(_BAD_HISTORY)
    if not isinstance(folder_created, bool):
        raise AutomationError(_BAD_HISTORY)
    if not isinstance(sha256, str) or not sha256:
        raise AutomationError(_BAD_HISTORY)
    return CreationRecord(file, folder_created, sha256)


_BAD_HISTORY = (
    "O histórico do desfazer está inválido. Apague o arquivo history.json "
    "da pasta _automation (nada será desfeito)."
)


def plan_undo(
    record: CreationRecord,
    root: Path,
    exercises_dir: Path,
    current_hash: str | None,
) -> UndoPlan:
    """Monta o plano de desfazer.

    current_hash: hash do arquivo agora, ou None se ele não existe mais.
    Recusa qualquer caminho que não seja exercises/<pasta>/<arquivo>.py,
    mesmo que o histórico tenha sido alterado à mão.
    """
    base = Path(os.path.normpath(exercises_dir))
    file = Path(os.path.normpath(Path(root) / record.file))

    if file.parent.parent != base or file.suffix != ".py":
        raise AutomationError(
            f'O histórico aponta para "{record.file}", que não é um exercício '
            f"dentro de {base.name}/. Por segurança, nada foi apagado. "
            "Apague o arquivo history.json da pasta _automation."
        )

    missing = current_hash is None
    edited = not missing and current_hash != record.sha256
    return UndoPlan(
        file=file,
        folder=file.parent,
        remove_folder=record.folder_created,
        missing=missing,
        edited=edited,
    )
