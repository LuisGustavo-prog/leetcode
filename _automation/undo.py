"""Ponto de entrada do desfazer: python _automation/undo.py (a partir da raiz do repositório).

Desfaz só a última criação feita pelo main.py: apaga o arquivo do exercício
e a pasta do tópico, se ela foi criada junto e ficou vazia. O README não é
alterado.
"""

import sys

sys.dont_write_bytecode = True

from core.errors import AutomationError
from core.undo_plan import plan_undo
from settings import EXERCISES_DIR, HISTORY_PATH, ROOT
from system.history_file import clear_history, hash_of_file, read_history
from system.keyboard import confirm
from system.writer import remove_exercise


def run_undo(root, exercises_dir, history_path, confirm_undo):
    """Desfaz a última criação e devolve True se apagou o arquivo.

    confirm_undo: devolve True para apagar e False para cancelar.
    """
    record = read_history(history_path)
    if record is None:
        print("Nada para desfazer.")
        return False

    plan = plan_undo(record, root, exercises_dir, hash_of_file(root / record.file))
    relative = plan.file.relative_to(root).as_posix()
    folder_relative = plan.folder.relative_to(root).as_posix()

    if plan.missing:
        print(f"O arquivo {relative} já não existe, só limpei o histórico.")
        if remove_exercise(plan.file, plan.folder, plan.remove_folder):
            print(f"Pasta vazia removida: {folder_relative}")
        clear_history(history_path)
        return False

    print(f"Vai apagar: {relative}")
    if plan.remove_folder:
        print(f"E a pasta {folder_relative}, criada junto, se ficar vazia.")
    if plan.edited:
        print(
            "Aviso: este arquivo foi editado depois de criado. "
            "O que você escreveu nele será perdido."
        )
    if not confirm_undo("Enter para apagar, ou n para cancelar: "):
        print("Cancelado, nada foi apagado.")
        return False

    folder_removed = remove_exercise(plan.file, plan.folder, plan.remove_folder)
    clear_history(history_path)
    print(f"Apagado: {relative}")
    if folder_removed:
        print(f"Pasta removida: {folder_relative}")
    elif plan.remove_folder:
        print(f"A pasta {folder_relative} foi mantida, porque ainda tem arquivos.")
    return True


def main() -> int:
    try:
        run_undo(ROOT, ROOT / EXERCISES_DIR, HISTORY_PATH, confirm)
    except AutomationError as error:
        print(f"\nErro: {error}")
        return 1
    except KeyboardInterrupt:
        print("\nCancelado.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
