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
#: Limity liczbowe z fragmentem z BLOCKED_FRAGMENTS w nazwie, przepuszczane do procesu serwera (nie są poświadczeniami).
SERVER_LIMIT_NAMES = frozenset({"MAX_MCP_OUTPUT_TOKENS"})


def _allowed(name: str, names: frozenset[str], prefixes: tuple[str, ...]) -> bool:
    if any(fragment in name.upper() for fragment in BLOCKED_FRAGMENTS):
        return False
    return name in names or name.startswith(prefixes)


def server_environment(source: dict[str, str] | None = None) -> dict[str, str]:
    """Środowisko procesu serwera: zmienne z listy dozwolonej, bez nazw niosących poświadczenia."""
    env = os.environ if source is None else source
    return {k: v for k, v in env.items() if k != MARKER and (k in SERVER_LIMIT_NAMES or _allowed(k, SERVER_NAMES, SERVER_PREFIXES))}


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
