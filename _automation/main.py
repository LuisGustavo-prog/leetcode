"""Ponto de entrada: python _automation/main.py (a partir da raiz do repositório)."""

import sys

sys.dont_write_bytecode = True

from settings import EXERCISES_DIR, HISTORY_PATH, ROOT
from sync import run_sync
from system.clipboard import ask_clipboard
from system.keyboard import confirm
from core.code_parser import parse_starter_code
from core.errors import AutomationError
from core.file_builder import build_file
from core.problem_parser import parse_problem
from core.readme_reader import find_exercise, read_exercises
from core.undo_plan import CreationRecord, content_hash
from system.history_file import write_history
from system.writer import open_in_editor, plan_paths, write_exercise

STEP_1 = (
    "Passo 1/2: copie a DESCRIÇÃO do problema no LeetCode, começando pelo "
    "título (ex: 567. Permutation in String)."
)
STEP_2 = (
    "Passo 2/2: copie o CÓDIGO INICIAL (clique no editor do LeetCode, "
    "Ctrl+A e Ctrl+C)."
)


def run(root, get_text, ask, confirm_creation, open_file, history_path=None):
    """Fluxo completo. Recebe funções de entrada para poder ser testado.

    ask: pergunta que exige texto digitado (só o título, quando não for achado).
    confirm_creation: devolve True para criar o arquivo e False para cancelar.
    history_path: onde gravar a última criação para o desfazer (undo.py). Sem
    ele, nada é gravado.
    """
    exercises = read_exercises(root / "README.md")

    problem = parse_problem(get_text(STEP_1))
    title = problem.title
    if title is None:
        title = ask(
            "Não achei o título no texto. Digite o nome do exercício "
            "como está no README: "
        ).strip()

    exercise = find_exercise(exercises, title)
    folder, file = plan_paths(root, root / EXERCISES_DIR, exercise)

    starter = parse_starter_code(get_text(STEP_2))
    result = build_file(problem, starter)

    print()
    label = f" (LeetCode {problem.number})" if problem.number else ""
    print(f"Problema: {exercise.title}{label}")
    if starter.main_method:
        method = starter.main_method
        print(f"Método: {method.name}({', '.join(method.params)})")
    elif starter.methods:
        names = ", ".join(method.name for method in starter.methods)
        print(f"Classe {starter.class_name}, métodos: {names}")
    print(f"Exemplos encontrados: {len(problem.examples)}")
    for warning in result.warnings:
        print(f"Aviso: {warning}")

    relative = file.relative_to(root).as_posix()
    print(f"Vai criar: {relative}")
    if not confirm_creation("Enter para confirmar, ou n para cancelar: "):
        print("Cancelado, nada foi criado.")
        return None

    folder_created = write_exercise(folder, file, result.content)
    print(f"Criado: {relative}")
    if history_path is not None:
        record = CreationRecord(relative, folder_created, content_hash(file.read_bytes()))
        write_history(history_path, record)
    open_file(file)
    return file


def main() -> int:
    try:
        run_sync(ROOT, ROOT / EXERCISES_DIR, confirm)
        run(ROOT, ask_clipboard, input, confirm, open_in_editor, HISTORY_PATH)
    except AutomationError as error:
        print(f"\nErro: {error}")
        return 1
    except KeyboardInterrupt:
        print("\nCancelado.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
