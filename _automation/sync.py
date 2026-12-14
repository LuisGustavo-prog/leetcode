"""Ponto de entrada do sync: python _automation/sync.py (a partir da raiz do repositório).

Lê o DONE de cada exercício e marca ou desmarca o x no README da raiz.
O main.py roda este mesmo sync antes de criar um exercício novo.
"""

import sys

sys.dont_write_bytecode = True

from pathlib import Path

from core.errors import AutomationError
from core.readme_reader import parse_items
from core.readme_sync import plan_changes, set_marks
from settings import EXERCISES_DIR, ROOT
from system.keyboard import confirm
from system.readme_file import read_readme, write_readme
from system.scanner import scan_exercises


def run_sync(root, exercises_dir, confirm_update, announce_idle=False):
    """Atualiza o README conforme o DONE dos exercícios e devolve quantas linhas mudou.

    confirm_update: devolve True para atualizar o README e False para pular.
    announce_idle: se True, avisa quando não há nada para atualizar (sem isso,
    o sync fica em silêncio nesse caso, para não atrapalhar o fluxo do main.py).
    """
    readme_path = Path(root) / "README.md"
    text = read_readme(readme_path)

    scan = scan_exercises(Path(exercises_dir))
    plan = plan_changes(parse_items(text), scan.statuses)

    warnings = scan.warnings + plan.warnings
    for warning in warnings:
        print(f"Aviso: {warning}")

    if not plan.changes:
        if announce_idle:
            print("README já está em dia, nada para atualizar.")
        elif warnings:
            print()
        return 0

    count = len(plan.changes)
    print(f"O README tem {count} {'atualização' if count == 1 else 'atualizações'}:")
    for change in plan.changes:
        action = "marcar [x]" if change.checked else "desmarcar [ ]"
        print(f"  {action}: {change.item.exercise.title}")

    if not confirm_update("Enter para atualizar o README, ou n para pular: "):
        print("Pulado, o README não foi alterado.\n")
        return 0

    write_readme(readme_path, set_marks(text, plan.changes))
    print("README atualizado.\n")
    return count


def main() -> int:
    try:
        run_sync(ROOT, ROOT / EXERCISES_DIR, confirm, announce_idle=True)
    except AutomationError as error:
        print(f"\nErro: {error}")
        return 1
    except KeyboardInterrupt:
        print("\nCancelado.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
