"""Leitura da área de transferência usando só a biblioteca padrão (tkinter)."""

from core.errors import AutomationError
from system.keyboard import wait_for_enter


def read_clipboard() -> str:
    try:
        import tkinter
    except ImportError as error:
        raise AutomationError(
            "O tkinter não está instalado neste Python, então não consigo "
            "ler a área de transferência."
        ) from error

    root = tkinter.Tk()
    root.withdraw()
    try:
        text = root.clipboard_get()
    except tkinter.TclError as error:
        raise AutomationError(
            "A área de transferência está vazia ou não tem texto."
        ) from error
    finally:
        root.destroy()

    return text


def ask_clipboard(message: str) -> str:
    """Mostra a instrução, espera o Enter e devolve o texto copiado."""
    print(message)
    wait_for_enter("Depois de copiar, aperte Enter aqui: ")

    text = read_clipboard()
    if not text.strip():
        raise AutomationError("O texto copiado está vazio.")

    return text
