# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Lista dozwolona zmiennych środowiska serwerów MCP i ich poleceń oraz położenie repozytorium konfiguracji.

Repozytorium konfiguracji (hooki trybów pracy, guardy, wykaz zmiennych Code CLI) leży poza tym katalogiem:
`server_name()` to nazwa serwera (`socket.gethostname()` bez domeny), `config_root()` to korzeń repozytorium
konfiguracji: zmienna środowiska serwera `DANACO_CONFIG_ROOT`, a bez niej `/<serwer>/danaco-config`.
`DANACO_CONFIG_ROOT` przechodzi przez filtr środowiska (prefiks `DANACO_`); nie jest zmienną `DCC_TOOLS_*`.
"""
from __future__ import annotations

import os
import re
import socket
import sys
import tempfile

MARKER = "DANACO_MCP_ENVIRONMENT_FILTERED"

COMMAND_NAMES = frozenset({
    "PATH", "HOME", "USER", "LOGNAME", "LANG", "LANGUAGE", "LC_ALL", "TERM", "TZ", "TMPDIR", "SHELL",
    "XDG_CACHE_HOME", "XDG_RUNTIME_DIR",
})
SERVER_NAMES = COMMAND_NAMES | frozenset({
    "MAX_MCP_OUTPUT_TOKENS",
    "CLAUDE_CODE_SESSION_ID", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP",
    "PYTHONDONTWRITEBYTECODE", "PYTHONPATH", "PYTHONIOENCODING", "PYTHONUTF8",
})
PASSTHROUGH_NAMES = frozenset({"MAX_MCP_OUTPUT_TOKENS"})  # limit wyniku Code CLI; liczba, nie poświadczenie
SERVER_PREFIXES = ("LC_", "DANACO_", "DCC_")
COMMAND_PREFIXES = ("LC_",)
BLOCKED_FRAGMENTS = ("TOKEN", "SECRET", "PASSWORD", "PASSWD", "CREDENTIAL", "API_KEY", "APIKEY", "PRIVATE_KEY", "AUTH")


FAMILY_PREFIXES = ("DCC_TOOLS_", "DANACO_CODE_CLI_TOOLS_")


def env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


def temp_dir() -> str:
    """Katalog tymczasowy procesu: `TMPDIR`, a bez niej katalog systemowy (`tempfile.gettempdir`)."""
    return os.environ.get("TMPDIR") or tempfile.gettempdir()


def server_name() -> str:
    """Nazwa serwera: nazwa hosta bez domeny (`danaco-nexus`)."""
    return socket.gethostname().split(".")[0]


def config_root() -> str:
    """Korzeń repozytorium konfiguracji: `DANACO_CONFIG_ROOT`, a bez niej `/<serwer>/danaco-config`."""
    return os.environ.get("DANACO_CONFIG_ROOT") or f"/{server_name()}/danaco-config"


def session_id() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or f"proces-{os.getppid()}"


SESSION_ID_VARIABLE = "DANACO_CODE_CLI_SESSION_ID"
SESSION_ID_PATTERN = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def code_cli_session_id() -> str:
    """Identyfikator sesji Code CLI (UUID) dla poleceń: `DANACO_CODE_CLI_SESSION_ID` procesu serwera, a bez niej `CLAUDE_CODE_SESSION_ID`;
    pusty napis, gdy żadna z nich nie jest identyfikatorem. Polecenia powłoki nie dostają `CLAUDE_CODE_SESSION_ID`, więc ta zmienna
    jest ich jedynym źródłem identyfikatora sesji (czytają ją m.in. `danaco-session-title` i `danaco-session-takeover`)."""
    for name in (SESSION_ID_VARIABLE, "CLAUDE_CODE_SESSION_ID"):
        value = os.environ.get(name, "").strip().lower()
        if SESSION_ID_PATTERN.fullmatch(value):
            return value
    return ""


def core_enabled() -> bool:
    return os.environ.get("DANACO_CODE_CLI_TOOLS_CORE_ENABLED", "1").strip() != "0"


def is_credential_name(name: str) -> bool:
    """Czy nazwa zmiennej niesie poświadczenie; w rodzinie FAMILY_PREFIXES liczy się tylko cały człon (BUDGET_TOKENS przechodzi)."""
    if name in PASSTHROUGH_NAMES:
        return False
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
    if is_credential_name(name):
        return False
    return name in names or name.startswith(prefixes)


def server_environment(source: dict[str, str] | None = None) -> dict[str, str]:
    """Środowisko procesu serwera: zmienne z listy dozwolonej, bez nazw niosących poświadczenia."""
    env = os.environ if source is None else source
    return {k: v for k, v in env.items() if k != MARKER and _allowed(k, SERVER_NAMES, SERVER_PREFIXES)}


def command_environment(source: dict[str, str] | None = None, /, **extra: str) -> dict[str, str]:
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
