"""Lê e grava o histórico da última criação (history.json)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from core.errors import AutomationError
from core.undo_plan import CreationRecord, content_hash, record_from_dict, record_to_dict


def read_history(path: Path) -> CreationRecord | None:
    """Devolve a última criação, ou None se não há histórico."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise AutomationError(
            "Não consegui ler o histórico do desfazer. Apague o arquivo "
            "history.json da pasta _automation (nada será desfeito)."
        ) from None
    return record_from_dict(data)


def write_history(path: Path, record: CreationRecord) -> None:
    """Grava num arquivo temporário e troca, para não deixar o histórico pela metade."""
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(json.dumps(record_to_dict(record), indent=2) + "\n", encoding="utf-8")
        os.replace(temp, path)
    except OSError as error:
        raise AutomationError(
            f"O arquivo foi criado, mas não consegui gravar o histórico do desfazer: {error}"
        ) from None
    finally:
        if temp.exists():
            temp.unlink()


def clear_history(path: Path) -> None:
    path.unlink(missing_ok=True)


def hash_of_file(file: Path) -> str | None:
    """Hash do conteúdo do arquivo, ou None se ele não existe."""
    try:
        return content_hash(file.read_bytes())
    except FileNotFoundError:
        return None
    except OSError as error:
        raise AutomationError(f"Não consegui ler {file.name}: {error}") from None
