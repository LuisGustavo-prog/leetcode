"""Caminhos usados pelos pontos de entrada (main.py, sync.py e undo.py)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXERCISES_DIR = "exercises"  # pasta (dentro da raiz) onde os exercícios são criados
HISTORY_PATH = Path(__file__).resolve().parent / "history.json"  # última criação, para o desfazer
