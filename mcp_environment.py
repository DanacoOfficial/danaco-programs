"""Środowisko serwerów MCP i poleceń narzędzia `run`: lista dozwolona zmiennych (zmienna spoza listy nie jest dziedziczona)."""
from __future__ import annotations

import os
import sys

MARKER = "DANACO_MCP_ENVIRONMENT_FILTERED"

COMMAND_NAMES = frozenset({
    "PATH", "HOME", "USER", "LOGNAME", "LANG", "LANGUAGE", "LC_ALL", "TERM", "TZ", "TMPDIR", "SHELL",
    "XDG_CACHE_HOME", "XDG_RUNTIME_DIR", "SSH_AUTH_SOCK",
})
SERVER_NAMES = COMMAND_NAMES | frozenset({
    "CLAUDE_CODE_SESSION_ID", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP",
    "PYTHONDONTWRITEBYTECODE", "PYTHONPATH", "PYTHONIOENCODING", "PYTHONUTF8",
})
SERVER_PREFIXES = ("LC_", "DANACO_", "DCC_")
COMMAND_PREFIXES = ("LC_",)
BLOCKED_FRAGMENTS = ("TOKEN", "SECRET", "PASSWORD", "PASSWD", "CREDENTIAL", "API_KEY", "APIKEY", "PRIVATE_KEY", "AUTH")


#: Rodzina zmiennych sterujących własnych narzędzi (decyzja właściciela D-1): ich nazwy są naturalne i mogą zawierać człon
#: z BLOCKED_FRAGMENTS (np. DCC_TOOLS_CORE_BUDGET_TOKENS, DCC_TOOLS_FILES_SECRETS_PATHS). Dla tych nazw fragment blokuje
#: zmienną tylko jako CAŁY człon rozdzielony `_` (TOKEN, API_KEY, PASSWORD…); liczba mnoga (TOKENS, SECRETS) i człony
#: będące częścią dłuższego słowa nie blokują. Realne poświadczenia w tej rodzinie (…_API_KEY, …_TOKEN, …_PASSWORD) nadal
#: odpadają, a nazwy spoza rodziny (np. DANACO_PASSWORD, GITHUB_TOKEN) podlegają dotychczasowemu dopasowaniu podciągu.
FAMILY_PREFIXES = ("DCC_TOOLS_", "DANACO_CODE_CLI_TOOLS_")


def _blocked(name: str) -> bool:
    """Czy nazwa niesie poświadczenie: podciąg z BLOCKED_FRAGMENTS, a w rodzinie FAMILY_PREFIXES tylko cały człon nazwy."""
    upper = name.upper()
    if not name.startswith(FAMILY_PREFIXES):
        return any(fragment in upper for fragment in BLOCKED_FRAGMENTS)
    segments = upper.split("_")
    for fragment in BLOCKED_FRAGMENTS:
        parts = fragment.split("_")
        width = len(parts)
        if any(segments[i:i + width] == parts for i in range(len(segments) - width + 1)):
            return True
    return False


def _allowed(name: str, names: frozenset[str], prefixes: tuple[str, ...]) -> bool:
    if _blocked(name):
        return False
    return name in names or name.startswith(prefixes)


def server_environment(source: dict[str, str] | None = None) -> dict[str, str]:
    """Środowisko procesu serwera: zmienne z listy dozwolonej, bez nazw niosących poświadczenia."""
    env = os.environ if source is None else source
    return {k: v for k, v in env.items() if k != MARKER and _allowed(k, SERVER_NAMES, SERVER_PREFIXES)}


def command_environment(source: dict[str, str] | None = None, **extra: str) -> dict[str, str]:
    """Środowisko polecenia `run` albo procesu pomocniczego: zestaw systemowy i zmienne `extra`."""
    env = os.environ if source is None else source
    result = {k: v for k, v in env.items() if _allowed(k, COMMAND_NAMES, COMMAND_PREFIXES)}
    result.update(extra)
    return result


def restart_with_allowed_environment(argv: list[str] | None = None) -> None:
    """Uruchamia program ponownie z samymi zmiennymi dozwolonymi, jeśli środowisko zawiera inne (raz, znacznik MARKER)."""
    if os.environ.get(MARKER) == "1":
        return
    clean = server_environment()
    if set(clean) == set(os.environ):
        return
    clean[MARKER] = "1"
    arguments = argv if argv is not None else [sys.executable, *sys.argv]
    os.execve(arguments[0], arguments, clean)
