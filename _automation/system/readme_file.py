"""Lê e grava o README sem mexer em quebras de linha nem na codificação."""

from __future__ import annotations

import os
from pathlib import Path

from core.errors import AutomationError


def read_readme(path: Path) -> str:
    """Lê o texto exatamente como está no disco (CRLF e BOM ficam preservados)."""
    if not path.exists():
        raise AutomationError(f"Não encontrei o README em {path}.")
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def write_readme(path: Path, text: str) -> None:
    """Grava num arquivo temporário e troca, para não deixar o README pela metade."""
    temp = path.with_name(path.name + ".tmp")
    try:
        with open(temp, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()
