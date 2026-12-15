"""Caminhos usados pelos pontos de entrada (main.py, sync.py e undo.py)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXERCISES_DIR = "exercises"  # pasta (dentro da raiz) onde os exercícios são criados
DATA_DIR = Path(__file__).resolve().parent / "data"  # arquivos de estado da ferramenta (fora do git)
HISTORY_PATH = DATA_DIR / "history.json"  # última criação, para o desfazer
