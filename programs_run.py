# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Elementy narzędzia `run` wspólne dla serwerów katalogu programów: ucięcie i zapis wyjścia oraz konto na nexusie."""
from __future__ import annotations

import os
import pwd
import subprocess
import sys

sys.dont_write_bytecode = True

MAX_OUTPUT = 4000
_ACCOUNT: dict[str, str] = {}


def truncate(text: str, full_path: str = "") -> str:
    """Wyjście polecenia w odpowiedzi `run`: do MAX_OUTPUT znaków (początek i koniec), z ścieżką pliku z pełnym wyjściem."""
    if len(text) <= MAX_OUTPUT:
        return text
    head = MAX_OUTPUT * 3 // 8
    tail = MAX_OUTPUT - head
    where = f"; pełne wyjście: {full_path}" if full_path else ""
    return f"{text[:head]}\n[… ucięto {len(text) - MAX_OUTPUT} znaków{where}]\n{text[-tail:]}"


def save_output(results_dir: str, name: str, text: str) -> str:
    """Zapisuje pełne wyjście w katalogu wyników, gdy przekracza limit odpowiedzi; zwraca ścieżkę albo pusty napis."""
    if len(text) <= MAX_OUTPUT:
        return ""
    path = os.path.join(results_dir, name)
    try:
        with open(path, "w", encoding="utf-8", errors="replace") as file:
            file.write(text)
    except OSError:
        return ""
    return path


def nexus_account(local: bool, ssh_command: list[str], nexus: str, environment: dict[str, str] | None = None) -> str | None:
    """Konto, jako które serwer pracuje na nexusie (zapamiętane w procesie); lokalnie bieżące konto."""
    if _ACCOUNT.get("name"):
        return _ACCOUNT["name"]
    if local:
        _ACCOUNT["name"] = pwd.getpwuid(os.getuid()).pw_name
        return _ACCOUNT["name"]
    try:
        result = subprocess.run([*ssh_command, nexus, "id -un"], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                timeout=30, env=environment, check=False)
        if result.returncode == 0 and result.stdout.strip():
            _ACCOUNT["name"] = result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return _ACCOUNT.get("name")
