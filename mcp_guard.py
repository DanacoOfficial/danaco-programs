"""Warstwa 2 ochrony własnych narzędzi MCP: ścieżki chronione, maskowanie wyjścia i dziennik decyzji.

Hook (warstwa 1) zostaje, ale nie jest jedyną ochroną: każde narzędzie, które dotyka systemu plików, woła `check_path(op, path)`
przed otwarciem pliku. Moduł jest wspólny dla wszystkich serwerów MCP (`mcp_core.py`), używa wyłącznie biblioteki standardowej.

Lista ścieżek chronionych:
1. `secrets_guard.secret_path` z katalogu guardów — to samo źródło prawdy co hook (`dcc_access_control_agent.py`, import jak
   w `secret_attempts`). Katalogi szukane w kolejności: `DCC_TOOLS_CORE_GUARDS_DIR`, `<repozytorium>/danaco-server-config/guards`,
   `/danaco-nexus/danaco-config/danaco-server-config/guards`; obok katalogu guardów dodawany jest katalog `hooks` (moduł
   `hook_messages`). Ścieżki wyszukiwania są przywracane po imporcie.
2. `DCC_TOOLS_FILES_PATHS_PROTECTED` — dodatkowe ścieżki (lista rozdzielona dwukropkami); zawsze uzupełnia punkt 1.
3. Katalogi `.gnupg` zawsze; gdy `secrets_guard` nie da się zaimportować (fallback), także `.sekrety` i `.ssh` jako człony
   ścieżki. Fallback jest jawny: `status()` zwraca `source: "fallback"` z przyczyną, a pierwszy wpis dziennika to zdarzenie
   `guard_source`.
Ścieżka jest rozwiązywana (`~`, ścieżka względna wobec katalogu roboczego, `..`, `realpath` dla dowiązań symbolicznych) i
sprawdzana w postaci leksykalnej oraz rozwiązanej. Maskowanie wyjścia (`mask`) jest heurystyką i nie zastępuje blokady ścieżek.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import sys
import threading
import time
from collections.abc import Iterable
from types import ModuleType
from typing import Any

import mcp_environment

sys.dont_write_bytecode = True

MASK = "[ZAMASKOWANO]"
FALLBACK_SEGMENTS = (".sekrety", ".ssh", ".gnupg")
ALWAYS_SEGMENTS = (".gnupg",)
_STATE: dict[str, Any] = {"loaded": False, "module": None, "source": "", "reason": ""}
_LOCK = threading.Lock()
_WARNED = {"guard_source": False}


class PolicyDenied(Exception):
    """Dostęp do ścieżki odrzucony przez politykę; komunikat nie ujawnia, czy ścieżka istnieje ani jej treści."""

    code = "protected_path"

    def __init__(self, message: str = "Ścieżka chroniona: dostęp odrzucony przez politykę."):
        super().__init__(message)


def _guard_directories() -> list[str]:
    here = os.path.dirname(os.path.realpath(__file__))
    candidates = [os.environ.get("DCC_TOOLS_CORE_GUARDS_DIR", ""),
                  os.path.join(os.path.dirname(here), "danaco-server-config", "guards"),
                  "/danaco-nexus/danaco-config/danaco-server-config/guards"]
    result = []
    for directory in candidates:
        if directory and os.path.isfile(os.path.join(directory, "secrets_guard.py")) and directory not in result:
            result.append(directory)
    return result


def _load_secrets_guard() -> ModuleType | None:
    """Importuje `secrets_guard` jak hook; zwraca moduł albo None (przyczyna w _STATE["reason"])."""
    with _LOCK:
        module: ModuleType | None = _STATE["module"]
        if _STATE["loaded"]:
            return module
        _STATE["loaded"] = True
        directories = _guard_directories()
        if not directories:
            _STATE["reason"] = "nie znaleziono secrets_guard.py w katalogach guardów"
            return None
        saved = list(sys.path)
        try:
            for directory in reversed(directories):  # wstawiane na początek: pierwszy katalog z listy musi wygrać
                for extra in (os.path.join(os.path.dirname(directory), "hooks"), directory):
                    if os.path.isdir(extra) and extra not in sys.path:
                        sys.path.insert(0, extra)
            imported = importlib.import_module("secrets_guard")
            _STATE["module"], _STATE["source"] = imported, getattr(imported, "__file__", directories[0])
        except Exception as error:  # noqa: BLE001 — import obcego modułu może zgłosić dowolny wyjątek (uprawnienia, błąd w module, brak hook_messages); wtedy działa lista zapasowa
            _STATE["reason"] = f"import secrets_guard nieudany: {error.__class__.__name__}: {error}"
        finally:
            sys.path[:] = saved
        result: ModuleType | None = _STATE["module"]
        return result


def status() -> dict[str, Any]:
    """Źródło listy chronionej: `secrets_guard` albo `fallback` (z przyczyną) — do jawnego raportu."""
    module = _load_secrets_guard()
    return {"source": "secrets_guard" if module else "fallback", "file": _STATE["source"], "reason": _STATE["reason"],
            "protected_env": protected_entries()}


def protected_entries() -> list[str]:
    """Ścieżki z DCC_TOOLS_FILES_PATHS_PROTECTED (dwukropki; puste elementy pomijane)."""
    return [p for p in os.environ.get("DCC_TOOLS_FILES_PATHS_PROTECTED", "").split(":") if p.strip()]


def audit_file() -> str:
    explicit = os.environ.get("DCC_TOOLS_CORE_AUDIT_FILE")
    if explicit:
        return explicit
    return os.path.join(mcp_environment.temp_dir(), "danaco-tools", "audit.jsonl")


def audit(event: dict[str, Any]) -> None:
    """Dopisuje zdarzenie do dziennika bezpieczeństwa (JSONL, O_APPEND, 0600); nigdy nie rzuca; bez treści plików."""
    try:
        record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "session": mcp_environment.session_id(), **event}
        line = (json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        path = audit_file()
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, line)
        finally:
            os.close(fd)
    except (OSError, TypeError, ValueError):
        pass


def _announce_source() -> None:
    if not _WARNED["guard_source"]:
        _WARNED["guard_source"] = True
        info = status()
        audit({"event": "guard_source", "source": info["source"], "file": info["file"], "reason": info["reason"]})


def canonical(path: str, cwd: str | None = None) -> tuple[str, str]:
    """(postać leksykalna, postać rozwiązana): `~`, ścieżka względna wobec `cwd`, `..`, dowiązania symboliczne."""
    if not isinstance(path, str) or not path.strip() or "\x00" in path:
        raise PolicyDenied("Ścieżka jest pusta albo zawiera znak zerowy.")
    expanded = os.path.expanduser(path.strip())
    base = cwd or os.getcwd()
    lexical = os.path.normpath(expanded if os.path.isabs(expanded) else os.path.join(base, expanded))
    return lexical, os.path.realpath(lexical)


def _is_under(path: str, root: str) -> bool:
    root = root.rstrip("/") or "/"
    return path == root or path.startswith(root + "/") or root == "/"


def _protected_roots() -> list[str]:
    roots = []
    for entry in protected_entries():
        expanded = os.path.expanduser(entry.strip())
        absolute = os.path.normpath(expanded if os.path.isabs(expanded) else os.path.join(os.getcwd(), expanded))
        for item in (absolute, os.path.realpath(absolute)):
            if item not in roots:
                roots.append(item)
    return roots


def _segment_hit(path: str, segments: tuple[str, ...]) -> bool:
    return any(part in segments for part in path.split("/"))


def is_protected(path: str, cwd: str | None = None) -> bool:
    """Czy ścieżka (po kanonizacji i rozwiązaniu dowiązań) jest chroniona."""
    try:
        lexical, real = canonical(path, cwd)
    except PolicyDenied:
        return True
    module = _load_secrets_guard()
    candidates = [lexical] if lexical == real else [lexical, real]
    roots = _protected_roots()
    if any(_is_under(item, root) for item in candidates for root in roots):
        return True
    if any(_segment_hit(item, ALWAYS_SEGMENTS if module else FALLBACK_SEGMENTS) for item in candidates):
        return True
    if module is not None:
        with _LOCK:
            module.DIRECTORY["cwd"] = cwd or os.getcwd()
            for item in candidates:
                try:
                    if module.secret_path(item) or module.secret_path(item + "/"):
                        return True
                except Exception:  # noqa: BLE001 — błąd w cudzym guardzie, dowolnego rodzaju, nie może otworzyć dostępu (odmowa)
                    return True
    return False


def check_path(op: str, path: str, cwd: str | None = None, tool: str = "") -> str:
    """Zwraca ścieżkę rozwiązaną albo rzuca PolicyDenied; decyzję zapisuje w dzienniku (skrót ścieżki, bez treści)."""
    _announce_source()
    try:
        _, real = canonical(path, cwd)
    except PolicyDenied:
        audit({"event": "path", "tool": tool, "op": op, "decision": "deny", "reason": "invalid"})
        raise
    denied = is_protected(path, cwd)
    audit({"event": "path", "tool": tool, "op": op, "decision": "deny" if denied else "allow",
           "path_hash": hashlib.sha256(real.encode("utf-8", "replace")).hexdigest()[:12]})
    if denied:
        raise PolicyDenied()
    return real


def filter_paths(paths: Iterable[str], cwd: str | None = None) -> list[str]:
    """Ścieżki niechronione z podanego zbioru (kolejność zachowana)."""
    return partition_paths(paths, cwd)[0]


def partition_paths(paths: Iterable[str], cwd: str | None = None) -> tuple[list[str], int]:
    """(ścieżki niechronione, liczba ukrytych przez politykę) — do licznika `hidden_by_policy`."""
    allowed: list[str] = []
    hidden = 0
    for item in paths:
        if is_protected(item, cwd):
            hidden += 1
        else:
            allowed.append(item)
    return allowed, hidden


def exclusion_globs(root: str) -> list[str]:
    """Wzorce `!…` dla `rg --glob`: chronione wpisy z DCC_TOOLS_FILES_PATHS_PROTECTED leżące w `root` i człony według tej samej reguły co `is_protected`."""
    segments = ALWAYS_SEGMENTS if _load_secrets_guard() else FALLBACK_SEGMENTS
    patterns = [f"!**/{name}/**" for name in segments]
    base = os.path.realpath(root)
    for item in _protected_roots():
        if _is_under(item, base) and item != base:
            patterns.append("!" + os.path.relpath(item, base) + "/**")
    return patterns


_BLOCK = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|\Z)", re.DOTALL)
_AUTH_HEADER = re.compile(r"(?im)^(\s*(?:proxy-)?authorization\s*:\s*)(?:(?:bearer|basic|token|digest)\s+)?\S+.*$")
_BEARER = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._~+/=-]{8,}")
_FRAGMENT = r"[A-Za-z0-9_]*(?:TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|API_?KEY|PRIVATE_KEY|AUTH(?:ORIZATION)?(?![A-Za-z]))[A-Za-z0-9_]*"
_PAIR = re.compile(r"(?P<name>\b" + _FRAGMENT + r")(?P<sep>[\"']?\s*[=:]\s*)(?P<value>\"[^\"\n]*\"|'[^'\n]*'|[^\s\"',;]+)", re.IGNORECASE)
_KNOWN = re.compile(r"\b(?:eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{5,}|gh[pousr]_[A-Za-z0-9]{20,}|"
                    r"github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,})")
_PATH_SUFFIX = re.compile(r"(?:_FILE|_PATH|_PATHS|_DIR|_PLIK|_SCIEZKA|_KATALOG|_TOKENS|_SECRETS)(?:_[A-Z]+)?$", re.IGNORECASE)
_MIN_VALUE = 8


def _mask_pair(match: re.Match[str]) -> str:
    name, value = match.group("name"), match.group("value")
    if _PATH_SUFFIX.search(name) or len(value.strip("\"'")) < _MIN_VALUE:
        return str(match.group(0))  # zmienna ze ścieżką albo krótka wartość (liczba, flaga) nie jest sekretem
    return f"{name}{match.group('sep')}{MASK}"


def mask(text: str) -> str:
    """Zastępuje poświadczenia znacznikiem [ZAMASKOWANO]: bloki kluczy prywatnych, Authorization/Bearer, znane formaty
    (JWT, ghp_, sk-, AKIA, xox), pary nazwa=wartość dla nazw z fragmentami TOKEN/SECRET/PASSWORD/API_KEY/PRIVATE_KEY/AUTH."""
    if not text:
        return text
    text = _BLOCK.sub(MASK, text)
    text = _AUTH_HEADER.sub(lambda m: m.group(1) + MASK, text)
    text = _BEARER.sub(lambda m: f"{m.group(1)} {MASK}", text)
    text = _KNOWN.sub(MASK, text)
    return _PAIR.sub(_mask_pair, text)
