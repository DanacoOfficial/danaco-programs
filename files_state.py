"""Rejestr odczytów sesji dla narzędzi plikowych (`danaco-files-mcp`): podstawa kontroli „plik zmieniony od odczytu”.

Interfejs międzypakietowy (plan §2 pkt 11), z którego korzysta P3 (`danaco_edit`, `danaco_write`):
- `record_read(session, path, sha256, mtime)` — zapisuje, że w sesji odczytano plik o danym skrócie i czasie modyfikacji;
- `get_read(session, path)` — zwraca ostatni zapis `{"sha256", "mtime", "size", "partial", "time"}` albo None.

Moduł jest czystą logiką (tylko biblioteka standardowa, bez `mcp_core`), więc jego testy działają bez rdzenia. Stan: pamięć procesu
oraz plik JSON na sesję w `DCC_TOOLS_FILES_STATE_DIR` (domyślnie `$TMPDIR/danaco-tools/files-state`), zapisywany atomowo pod
`flock`, więc kilka procesów MCP tej samej sesji widzi te same odczyty. Dodatkowo migawki treści (`save_snapshot`/`load_snapshot`)
dla odczytu różnicowego `diff_since`.
"""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
import tempfile
import threading
import time

MAX_ENTRIES = 5000
_LOCK = threading.RLock()
_MEMORY: dict[str, dict] = {}


def state_dir() -> str:
    return os.environ.get("DCC_TOOLS_FILES_STATE_DIR", "").strip() or os.path.join(os.environ.get("TMPDIR") or "/tmp", "danaco-tools",
                                                                                   "files-state")


def _safe(session: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", session or "")[:80] or "sesja"


def _session_dir(session: str) -> str:
    return os.path.join(state_dir(), _safe(session))


def _key(path: str) -> str:
    return os.path.normpath(os.path.realpath(path))


def _ensure(directory: str) -> bool:
    try:
        os.makedirs(directory, mode=0o700, exist_ok=True)
        return True
    except OSError:
        return False


def _read_disk(session: str) -> dict:
    try:
        with open(os.path.join(_session_dir(session), "reads.json"), encoding="utf-8") as stream:
            data = json.load(stream)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _atomic_write(path: str, text: str) -> None:
    directory = os.path.dirname(path)
    fd, temporary = tempfile.mkstemp(prefix=".tmp-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(temporary)
        raise


def record_read(session: str, path: str, sha256: str, mtime: float, size: int | None = None, partial: bool = False) -> None:
    """Zapisuje odczyt pliku w sesji. `sha256` dotyczy całego pliku (także przy odczycie częściowym `partial=True`)."""
    entry = {"sha256": sha256, "mtime": mtime, "size": size, "partial": bool(partial), "time": time.time()}
    key = _key(path)
    with _LOCK:
        _MEMORY.setdefault(session, {})[key] = entry
        directory = _session_dir(session)
        if not _ensure(directory):
            return
        try:
            with open(os.path.join(directory, ".lock"), "a+") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                try:
                    merged = _read_disk(session)
                    merged[key] = entry
                    if len(merged) > MAX_ENTRIES:
                        for old in sorted(merged, key=lambda k: merged[k].get("time", 0))[: len(merged) - MAX_ENTRIES]:
                            merged.pop(old, None)
                    _atomic_write(os.path.join(directory, "reads.json"), json.dumps(merged, ensure_ascii=False))
                finally:
                    fcntl.flock(lock, fcntl.LOCK_UN)
        except OSError:
            pass  # rejestr w pamięci procesu zostaje; brak zapisu na dysk nie przerywa odczytu


def get_read(session: str, path: str) -> dict | None:
    """Ostatni odczyt pliku w sesji (pamięć procesu, potem dysk) albo None."""
    key = _key(path)
    with _LOCK:
        entry = _MEMORY.get(session, {}).get(key)
    disk = _read_disk(session).get(key)
    if disk and (entry is None or disk.get("time", 0) > entry.get("time", 0)):
        entry = disk
    return dict(entry) if entry else None


def forget(session: str, path: str | None = None) -> None:
    """Usuwa wpis (albo całą sesję) z pamięci; wpisy na dysku nie są kasowane (wygasają razem z katalogiem stanu)."""
    with _LOCK:
        if path is None:
            _MEMORY.pop(session, None)
        else:
            _MEMORY.get(session, {}).pop(_key(path), None)


def is_stale(session: str, path: str, sha256: str, mtime: float) -> bool | None:
    """True: plik różni się od ostatniego odczytu; False: zgodny; None: brak odczytu w sesji (do użycia przez P3)."""
    entry = get_read(session, path)
    if entry is None:
        return None
    return entry["sha256"] != sha256


# ---------------------------------------------------------------- migawki treści (diff_since) -----------------------------

def _snapshot_path(session: str, path: str) -> str:
    return os.path.join(_session_dir(session), "snapshots", hashlib.sha256(_key(path).encode("utf-8", "replace")).hexdigest()[:24])


def save_snapshot(session: str, path: str, sha256: str, text: str, max_bytes: int) -> bool:
    """Zapisuje treść ostatnio odczytanego pliku (jedna migawka na plik); `max_bytes` <= 0 wyłącza. Zwraca, czy zapisano."""
    if max_bytes <= 0 or len(text.encode("utf-8", "replace")) > max_bytes:
        return False
    target = _snapshot_path(session, path)
    if not _ensure(os.path.dirname(target)):
        return False
    try:
        _atomic_write(target, json.dumps({"sha256": sha256, "text": text}, ensure_ascii=False))
        return True
    except OSError:
        return False


def load_snapshot(session: str, path: str) -> tuple[str, str] | None:
    """(sha256, treść) poprzedniej migawki albo None."""
    try:
        with open(_snapshot_path(session, path), encoding="utf-8") as stream:
            data = json.load(stream)
        return data["sha256"], data["text"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
