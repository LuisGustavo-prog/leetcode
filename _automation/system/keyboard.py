"""Leitura de teclas que ignora texto digitado ou colado no terminal.

No Windows, espera só a tecla Enter (ou S/N na confirmação) e descarta o resto,
inclusive o que sobrar de uma colagem. Fora do Windows, ou sem um terminal
interativo, volta para o input() normal.
"""

from __future__ import annotations

import sys
import time

ENTER_KEYS = {"\r", "\n"}
YES_KEYS = {"s", "y"}
NO_KEYS = {"n"}
CTRL_C = "\x03"
SPECIAL_PREFIXES = {"\x00", "\xe0"}  # teclas especiais mandam dois códigos

FALLBACK_YES = {"", "s", "sim", "y", "yes"}
IDLE_SECONDS = 0.2  # sem teclas novas por esse tempo, o buffer está vazio


def _get_msvcrt():
    """Devolve o módulo msvcrt só no Windows com terminal interativo."""
    if sys.platform != "win32" or not sys.stdin.isatty():
        return None
    try:
        import msvcrt
    except ImportError:
        return None
    return msvcrt


def _read_key(console) -> str:
    key = console.getwch()
    if key == CTRL_C:
        raise KeyboardInterrupt
    if key in SPECIAL_PREFIXES:
        console.getwch()  # descarta o segundo código da tecla especial
        return ""
    return key


def _drain(console) -> None:
    """Descarta o que sobrou no buffer do teclado, como linhas de uma colagem."""
    deadline = time.monotonic() + IDLE_SECONDS
    while time.monotonic() < deadline:
        if console.kbhit():
            console.getwch()
            deadline = time.monotonic() + IDLE_SECONDS
        else:
            time.sleep(0.01)


def wait_for_enter(prompt: str) -> None:
    """Espera só o Enter. Qualquer outra coisa digitada ou colada é ignorada."""
    console = _get_msvcrt()
    if console is None:
        input(prompt)
        return

    print(prompt, end="", flush=True)
    while _read_key(console) not in ENTER_KEYS:
        pass
    print()
    _drain(console)


def confirm(prompt: str) -> bool:
    """Enter ou S confirma, N cancela. Outras teclas são ignoradas."""
    console = _get_msvcrt()
    if console is None:
        return input(prompt).strip().lower() in FALLBACK_YES

    print(prompt, end="", flush=True)
    while True:
        key = _read_key(console).lower()
        if key in ENTER_KEYS or key in YES_KEYS:
            answer = True
            break
        if key in NO_KEYS:
            answer = False
            break
    print()
    _drain(console)
    return answer
