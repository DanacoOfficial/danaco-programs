# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Obserwator rejestru agentów w tle i zasoby MCP agentów: powiadomienia o zmianie stanu bez wywołania narzędzia przez model.

Moduł należy do serwera `danaco-agents-mcp`. Obserwator to wątek-demon: startuje przy pierwszym `danaco_agent_start` albo `danaco_agent_send`
w procesie (`ensure_started`), co 2 s czyta wpisy rejestru TEJ sesji (`<konto>.<sesja>.<numer>.json` w `agent_registry.registry_dir()`; bez
zamków zapisu, wpis niepełny jest pomijany do następnego cyklu) i przy zmianie `state` wysyła:
  - `notifications/message` (logger `danaco.agents`) wg pola `notify` wpisu (none | error | finish; brak pola = `DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY`,
    domyślnie finish),
  - `notifications/resources/updated` dla `danaco://agent/<n>/status` (i `…/result` przy finished/error),
  - odświeżenie `session.json` (`session_summary.refresh("agent")`).
Kończy się, gdy przez 60 s żaden agent sesji nie jest w stanie starting/working/ready. Serwer nie czyta widoku sesji bramy API ani pliku
podglądu dla aplikacji desktop: źródłem są wyłącznie wpisy rejestru sesji i katalogi agentów.

Zasoby (`register_resources`): `danaco://agent/{number}/status`, `danaco://agent/{number}/result`, `danaco://agents`; numer spoza sesji daje
`not_found` bez ujawniania, czy istnieje u innej sesji.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import threading
import time
from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

sys.dont_write_bytecode = True

import agent_display as D  # noqa: E402
import agent_registry as RG  # noqa: E402
import background_agents as A  # noqa: E402
import mcp_core  # noqa: E402
import mcp_notify  # noqa: E402
import mcp_resources  # noqa: E402
import session_summary  # noqa: E402

LOGGER = "danaco.agents"
INTERVAL_S = 2.0              # okres odczytu rejestru (jak usługa preview)
IDLE_EXIT_S = 60.0            # koniec obserwatora po tylu sekundach bez agenta starting/working/ready
GOAL_LIMIT = 80
ERROR_LIMIT = 120
ACTIVE_STATES = ("starting", "working", "ready")
RESULT_STATES = ("finished", "error", "stopped")
NOTIFY_VALUES = ("none", "finish", "error")
NOTIFY_DEFAULT = "finish"
NOTIFY_VARIABLE = "DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY"
STATUS_URI = "danaco://agent/{number}/status"
RESULT_URI = "danaco://agent/{number}/result"
AGENTS_URI = "danaco://agents"
#: Nazwa pliku wyniku zapisywanego przez proces agenta w tle (istniejący artefakt `background_agents.result_file`; nie podlega zmianie nazwy).
RESULT_FILE = "wynik.txt"
ENTRY_NAME = re.compile(r"(\d+)\.json\Z")

_LOCK = threading.RLock()
_STATE: dict[str, Any] = {"thread": None, "stop": None, "session": None}
_PREVIOUS: dict[int, str] = {}      # numer -> stan z poprzedniego odczytu
_WORKED: set[int] = set()           # numery, dla których zgłoszono już „pracuje”


def _clock() -> float:
    """Zegar obserwatora (testy podmieniają go, aby sprawdzić koniec po 60 s)."""
    return time.monotonic()


# -- odczyt rejestru tej sesji

def session_entries(session: str) -> tuple[list[dict[str, Any]], bool]:
    """Wpisy rejestru sesji `session` konta procesu, wg numeru; drugi element: czy któryś plik był niepełny (pominięty w tym cyklu)."""
    prefix = f"{A.system_account()}.{A.safe_session(session)}."
    directory = RG.registry_dir()
    rows: list[dict[str, Any]] = []
    partial = False
    try:
        names = sorted(os.listdir(directory))
    except OSError:
        return [], False
    for name in names:
        if not name.startswith(prefix) or not ENTRY_NAME.fullmatch(name[len(prefix):]):
            continue
        try:
            with open(os.path.join(directory, name), encoding="utf-8") as stream:
                data = json.load(stream)
        except ValueError:
            partial = True
            continue
        except OSError:
            continue
        if isinstance(data, dict) and isinstance(data.get("number"), int) and data.get("session") == session:
            rows.append(data)
    return sorted(rows, key=lambda row: row["number"]), partial


def entry_for(session: str, number: int) -> dict[str, Any] | None:
    return next((row for row in session_entries(session)[0] if row["number"] == number), None)


def default_notify() -> str:
    value = str(os.environ.get(NOTIFY_VARIABLE, "") or "").strip().lower()
    return value if value in NOTIFY_VALUES else NOTIFY_DEFAULT


def notify_mode(entry: dict[str, Any]) -> str:
    value = str(entry.get("notify") or "").strip().lower()
    return value if value in NOTIFY_VALUES else default_notify()


# -- teksty powiadomień

def _parse_time(value: Any) -> float | None:
    try:
        return datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None


def elapsed(entry: dict[str, Any]) -> str:
    """Czas pracy agenta w formacie `M:SS` albo `H:MM:SS` (jak `background_agents.duration`); `-` bez czasu początku."""
    start = _parse_time(entry.get("started_at"))
    if start is None:
        return "-"
    end = _parse_time(entry.get("ended_at")) if entry.get("state") in RESULT_STATES else None
    seconds = int(max((end if end is not None else time.time()) - start, 0))
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}" if seconds >= 3600 else f"{seconds // 60}:{seconds % 60:02d}"


def usage_of(entry: dict[str, Any]) -> dict[str, Any]:
    return entry["usage"] if isinstance(entry.get("usage"), dict) else {}


def message_for(entry: dict[str, Any], state: str, first_work: bool) -> tuple[str, str] | None:
    """(poziom, tekst) powiadomienia dziennika dla przejścia do `state` (tabela przejść obserwatora) albo None, gdy przejście nie jest zgłaszane."""
    number, kind = entry["number"], entry.get("type") or "-"
    usage = usage_of(entry)
    if state == "working" and first_work:
        return "info", f"agent {number} ({kind}, {A.short_model(entry.get('model')) or '-'}) pracuje: {D.shorten(entry.get('goal'), GOAL_LIMIT)}"
    if state == "ready":
        return "info", f"agent {number} gotowy (czeka na wiadomość)"
    if state == "finished":
        cost = float(usage.get("cost_usd") or 0)
        return "info", f"agent {number} ({kind}) zakończył: {cost:.2f} USD, {int(usage.get('turns') or 0)} tur, {elapsed(entry)}"
    if state == "error":
        reason = entry.get("error") or entry.get("last_step") or "brak komunikatu w rejestrze"
        return "error", f"agent {number} ({kind}) błąd: {D.shorten(reason, ERROR_LIMIT)}"
    if state == "stopped":
        return "info", f"agent {number} zatrzymany"
    return None


def allowed(mode: str, state: str) -> bool:
    """Filtr pola `notify`: none — nic; error — tylko error; finish — finished, error, stopped (nie working/ready)."""
    if mode == "none":
        return False
    if mode == "error":
        return state == "error"
    return state in ("finished", "error", "stopped")


# -- jeden cykl obserwatora

def poll_once(session: str) -> bool:
    """Jeden odczyt rejestru: powiadomienia o zmianach stanu; zwraca, czy jakiś agent sesji jest w stanie starting/working/ready."""
    entries, _partial = session_entries(session)
    changed = False
    for entry in entries:
        number, state = entry["number"], str(entry.get("state") or "")
        with _LOCK:
            before = _PREVIOUS.get(number)
            if before == state:
                continue
            _PREVIOUS[number] = state
            first_work = state == "working" and number not in _WORKED
            if state == "working":
                _WORKED.add(number)
        changed = True
        built = message_for(entry, state, first_work)
        if built and allowed(notify_mode(entry), state):
            mcp_notify.log(built[0], LOGGER, built[1])
        mcp_resources.notify_updated(f"danaco://agent/{number}/status")
        if state in ("finished", "error"):
            mcp_resources.notify_updated(f"danaco://agent/{number}/result")
    if changed:
        session_summary.refresh("agent", session)
    return any(entry.get("state") in ACTIVE_STATES for entry in entries)


def _run(stop: threading.Event, session: str) -> None:
    idle_since: float | None = None
    while not stop.wait(INTERVAL_S):
        try:
            active = poll_once(session)
        except Exception:  # noqa: BLE001 — obserwator jest dodatkiem: błąd jednego cyklu nie kończy wątku
            continue
        now = _clock()
        if active:
            idle_since = None
            continue
        idle_since = now if idle_since is None else idle_since
        if now - idle_since >= IDLE_EXIT_S:
            break
    with _LOCK:
        if _STATE["stop"] is stop:
            _STATE.update(thread=None, stop=None)


def ensure_started(session: str, number: int | None = None) -> None:
    """Uruchamia obserwatora, jeśli nie działa (pierwszy `danaco_agent_start` albo `danaco_agent_send` w procesie, także po jego końcu).

    Stany istniejących agentów stają się punktem odniesienia bez powiadomień; agent `number` (właśnie uruchomiony albo wznowiony) zaczyna od
    `starting`, więc jego kolejne przejścia są zgłaszane."""
    entries, _partial = session_entries(session)
    with _LOCK:
        for entry in entries:
            _PREVIOUS.setdefault(entry["number"], str(entry.get("state") or ""))
        if number is not None:
            _PREVIOUS[number] = "starting"
        thread = _STATE["thread"]
        if thread is not None and thread.is_alive() and _STATE["session"] == session:
            return
        stop = threading.Event()
        thread = threading.Thread(target=_run, args=(stop, session), name="agents-registry-watch", daemon=True)
        _STATE.update(thread=thread, stop=stop, session=session)
        thread.start()


def running() -> bool:
    with _LOCK:
        thread = _STATE["thread"]
        return bool(thread is not None and thread.is_alive())


def stop() -> None:
    """Zatrzymuje obserwatora (zamknięcie serwera, testy)."""
    with _LOCK:
        thread, event = _STATE["thread"], _STATE["stop"]
        _STATE.update(thread=None, stop=None)
    if event is not None:
        event.set()
    if thread is not None and thread is not threading.current_thread():
        thread.join(1.0)


def reset() -> None:
    """Zatrzymuje obserwatora i czyści pamięć stanów (testy)."""
    stop()
    with _LOCK:
        _PREVIOUS.clear()
        _WORKED.clear()
        _STATE["session"] = None


# -- zasoby MCP

def _number(params: dict[str, str]) -> int:
    value = params.get("number", "")
    if not value.isascii() or not value.isdigit():
        raise ValueError("numer agenta musi składać się z cyfr.")
    return int(value)


def _own_entry(params: dict[str, str]) -> dict[str, Any]:
    entry = entry_for(mcp_core.session_id(), _number(params))
    if entry is None:
        raise FileNotFoundError("agent")
    return entry


def result_path(session: str, number: int) -> str:
    return os.path.join(A.agent_dir(session, number), RESULT_FILE)


def status_text(entry: dict[str, Any]) -> str:
    """Markdown stanu agenta z wpisu rejestru (bez treści zadania): układ pozycji `etykieta: treść` jak w wykazie agentów."""
    usage = usage_of(entry)
    rows = [("numer", entry["number"]), ("stan", entry.get("state") or "-"), ("typ", entry.get("type") or "-"),
            ("rola", entry.get("team_role") or "-"), ("model", entry.get("model") or "-"),
            ("cel", D.shorten(entry.get("goal"), 120) or "-"), ("start", entry.get("started_at") or "-"),
            ("koniec", entry.get("ended_at") or "-"), ("czas", elapsed(entry)),
            ("koszt", f"{float(usage.get('cost_usd') or 0):.2f} USD"), ("tury", int(usage.get("turns") or 0)),
            ("tokeny", f"wejście {int(usage.get('input_tokens') or 0)}, wyjście {int(usage.get('output_tokens') or 0)}"
                       f", cache odczyt {int(usage.get('cache_read_tokens') or 0)}, zapis {int(usage.get('cache_write_tokens') or 0)}"),
            ("ostatni krok", D.shorten(entry.get("last_step"), 160) or "-")]
    return f"# Agent #{entry['number']}\n\n" + "\n".join(f"- {label}: {value}" for label, value in rows) + "\n"


def _list_status() -> list[dict[str, Any]]:
    return [{"uri": f"danaco://agent/{row['number']}/status", "name": f"agent {row['number']} — stan",
             "description": f"Stan agenta w tle #{row['number']} ({row.get('state') or '-'})."}
            for row in session_entries(mcp_core.session_id())[0]]


def _read_status(uri: str, params: dict[str, str]) -> Any:
    return status_text(_own_entry(params)), "text/markdown"


def _list_result() -> list[dict[str, Any]]:
    session = mcp_core.session_id()
    return [{"uri": f"danaco://agent/{row['number']}/result", "name": f"agent {row['number']} — wynik",
             "description": f"Wynik agenta w tle #{row['number']} ({row.get('state')})."}
            for row in session_entries(session)[0]
            if row.get("state") in RESULT_STATES and os.path.isfile(result_path(session, row["number"]))]


def _read_result(uri: str, params: dict[str, str]) -> Any:
    entry = _own_entry(params)
    path = result_path(mcp_core.session_id(), entry["number"])
    if not os.path.isfile(path):
        raise FileNotFoundError(RESULT_FILE)
    return pathlib.Path(path), "text/plain"


def register_resources(list_text: Callable[[], str]) -> None:
    """Rejestruje zasoby agentów; `list_text` zwraca wykaz jak `danaco_agent_list {}` (render istniejący). Idempotentnie."""
    mcp_resources.register(mcp_resources.Provider(
        STATUS_URI, "agent-status", "Stan agenta w tle tej sesji (markdown, bez treści zadania).", "text/markdown",
        _list_status, _read_status, True))
    mcp_resources.register(mcp_resources.Provider(
        RESULT_URI, "agent-result", "Plik wyniku zakończonego, zatrzymanego albo błędnego agenta w tle tej sesji.", "text/plain",
        _list_result, _read_result, True))
    mcp_resources.register(mcp_resources.Provider(
        AGENTS_URI, "agents", "Wykaz agentów w tle tej sesji jak `danaco_agent_list`.", "text/markdown",
        lambda: [{"uri": AGENTS_URI, "name": "agents"}], lambda uri, params: (list_text(), "text/markdown"), False))
