"""Lê e grava o histórico da última criação (data/history.json).

O arquivo nunca é apagado pela ferramenta: depois de um desfazer ele é
sobrescrito com {} (sem nada para desfazer), e a próxima criação grava por cima.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from core.errors import AutomationError
from core.undo_plan import CreationRecord, content_hash, record_from_dict, record_to_dict


def read_history(path: Path) -> CreationRecord | None:
    """Devolve a última criação, ou None se não há nada para desfazer.

    Arquivo ausente, vazio ou com {} significam "nada para desfazer".
    """
    if not path.exists():
        return None
    try:
        text = path.read_text(encoding="utf-8")
        data = json.loads(text) if text.strip() else {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise AutomationError(
            "Não consegui ler o histórico do desfazer. Apague o arquivo "
            "_automation/data/history.json (nada será desfeito)."
        ) from None
    if data == {}:
        return None
    return record_from_dict(data)


def _write(path: Path, data: dict, failure: str) -> None:
    """Grava num arquivo temporário e troca, para não deixar o histórico pela metade.

    Cria a pasta do arquivo (data/) se ela não existir.
    """
    temp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.replace(temp, path)
    except OSError as error:
        raise AutomationError(f"{failure}: {error}") from None
    finally:
        if temp.exists():
            temp.unlink()


def write_history(path: Path, record: CreationRecord) -> None:
    """Sobrescreve o histórico com a última criação."""
    _write(
        path,
        record_to_dict(record),
        "O arquivo foi criado, mas não consegui gravar o histórico do desfazer",
    )


def clear_history(path: Path) -> None:
    """Sobrescreve o histórico com {}, sem apagar o arquivo."""
    _write(path, {}, "Não consegui limpar o histórico do desfazer")


def hash_of_file(file: Path) -> str | None:
    """Hash do conteúdo do arquivo, ou None se ele não existe."""
    try:
        return content_hash(file.read_bytes())
    except FileNotFoundError:
        return None
    except OSError as error:
        raise AutomationError(f"Não consegui ler {file.name}: {error}") from None
