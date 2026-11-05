# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Rejestr agentów w tle: wszystkie sesje i konta serwera, pułap łączny oraz dane podglądu dla aplikacji desktop.

Rejestr leży w `/<serwer>/danaco-cache/system/background-agents/` (katalog 1777: każde konto zapisuje wyłącznie własne wpisy;
zakłada go systemd-tmpfiles z `/etc/tmpfiles.d/danaco-config.conf`, a brakujący — pierwszy zapis z prawami 1777):
  <konto>.<sesja>.<numer>.json   wpis agenta (stan, cel, zużycie); dane publiczne, bez tokenów i bez treści zadania
  preview.json                   drzewo sesji dla aplikacji desktop (0640); zapisuje je wyłącznie proces publikujący
                                 (`agent_registry.py publish`, usługa `danaco-agents-preview`), nie serwer MCP sesji
  .lock                          blokada rezerwacji pozycji w pułapie łącznym
Zużycie i konto z puli bramy dla sesji dopisuje widok sesji bramy API (`/run/danaco-api-gateway/sessions.json`, 0640, grupa
`danaco-agents-users-access`). Czyta go tylko proces publikujący, którego konto należy do tej grupy; serwery MCP działają pod
kontem sesji (tożsamość modelu) i grupy nie mają, więc nie widzą danych bramy.
Pułap łączny TOTAL_LIMIT dotyczy agentów pracujących (stan `starting` albo `working` i żywy proces) we wszystkich sesjach.
Stany w rejestrze i w podglądzie są angielskie; stan wewnętrzny `agent.json` tłumaczy STATE_NAMES.
"""
from __future__ import annotations

import fcntl
import grp
import json
import os
import socket
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone

SCHEMA_VERSION = 1
TOTAL_LIMIT = 1000
RUNNING_STATES = ("starting", "working")
STATE_NAMES = {"uruchamianie": "starting", "pracuje": "working", "gotowy": "ready", "zakonczony": "finished",
               "blad": "error", "zatrzymany": "stopped"}
NOTIFY_VALUES = ("none", "finish", "error")
FINAL_KEEP_S = 86400
SUBAGENT_PROJECT_DIR = "subagent"
ORCHESTRATOR_PROJECT_DIR = "orchestrator"
PUBLISH_INTERVAL_S = 2.0
PREVIEW_GROUP = "danaco-official"
PREVIEW_FILE = "preview.json"
GATEWAY_SESSIONS = "/run/danaco-api-gateway/sessions.json"
LOCK_FILE = ".lock"


class TotalLimitReached(Exception):
    """Liczba pracujących agentów w tle osiągnęła pułap łączny."""

    def __init__(self, running: int, limit: int) -> None:
        super().__init__(f"{running} agentów w tle pracuje, pułap łączny {limit}")
        self.running, self.limit = running, limit


def registry_dir() -> str:
    return os.path.join("/" + socket.gethostname().split(".")[0], "danaco-cache", "system", "background-agents")


def ensure_dir() -> str:
    directory = registry_dir()
    if not os.path.isdir(directory):
        os.makedirs(directory, mode=0o1777, exist_ok=True)
        try:
            os.chmod(directory, 0o1777)
        except OSError:
            pass
    return directory


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def process_alive(pid) -> bool:
    try:
        with open(f"/proc/{int(pid)}/stat", encoding="utf-8") as stream:
            return stream.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, TypeError, ValueError, IndexError):
        return False


def is_running(entry: dict) -> bool:
    return entry.get("state") in RUNNING_STATES and process_alive(entry.get("pid"))


@contextmanager
def global_lock():
    path = os.path.join(ensure_dir(), LOCK_FILE)
    try:
        descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o666)
        os.chmod(path, 0o666)
    except FileExistsError:
        descriptor = os.open(path, os.O_RDWR)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def read_entries() -> list[dict]:
    entries = []
    try:
        names = [n for n in os.listdir(registry_dir()) if n.endswith(".json") and n != PREVIEW_FILE]
    except OSError:
        return []
    for name in names:
        try:
            with open(os.path.join(registry_dir(), name), encoding="utf-8") as stream:
                data = json.load(stream)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("key"):
            entries.append(data)
    return entries


def read_state(session: str) -> list[dict]:
    """Agenci w tle jednej sesji z wpisów rejestru (tylko odczyt, bez treści zadania): lista {number, state, type, model,
    started_at, cost_usd, turns, last_step}, posortowana wg numeru; `last_step` ma najwyżej 120 znaków. Brak rejestru daje pustą listę.
    Funkcja nie importuje rdzenia; czyta ją pulpit sesji (`session_summary.py`)."""
    rows = []
    for entry in read_entries():
        if entry.get("session") != session:
            continue
        usage = entry.get("usage") if isinstance(entry.get("usage"), dict) else {}
        rows.append({"number": entry.get("number"), "state": entry.get("state"), "type": entry.get("type"), "model": entry.get("model"),
                     "started_at": entry.get("started_at"), "cost_usd": usage.get("cost_usd", 0), "turns": usage.get("turns", 0),
                     "last_step": str(entry.get("last_step") or "")[:120]})
    return sorted(rows, key=lambda row: (not isinstance(row["number"], int), row["number"] if isinstance(row["number"], int) else 0))


#: Nazwa funkcji odczytu sekcji `agents` pulpitu sesji wg specyfikacji; kod ma ją od początku jako `read_state` (alias, bez zmiany zachowania).
read_session_agents = read_state


def running_count() -> int:
    return sum(1 for entry in read_entries() if is_running(entry))


def write_json_atomic(path: str, data: dict, mode: int = 0o644) -> None:
    temporary = f"{path}.{os.getpid()}.tmp"
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=1)
    os.chmod(temporary, mode)
    os.replace(temporary, path)


def usage_of(agent: dict) -> dict:
    raw = agent.get("uzycie") if isinstance(agent.get("uzycie"), dict) else {}
    try:
        cost = float(agent.get("koszt_laczny_usd") or agent.get("koszt_usd") or 0)
    except (TypeError, ValueError):
        cost = 0.0
    return {"cost_usd": round(cost, 6), "turns": int(agent.get("tur") or 0),
            "input_tokens": int(raw.get("input_tokens") or 0), "output_tokens": int(raw.get("output_tokens") or 0),
            "cache_read_tokens": int(raw.get("cache_read_input_tokens") or 0),
            "cache_write_tokens": int(raw.get("cache_creation_input_tokens") or 0)}


def entry_from_agent(key: str, agent: dict) -> dict:
    """Wpis rejestru z `agent.json`: cel, stan, zużycie i atrybucja (sesja nadrzędna, rola `background`)."""
    goal = " ".join(str(agent.get("opis") or agent.get("zadanie") or "").split())
    return {"schema_version": SCHEMA_VERSION, "key": key, "account": agent.get("konto_systemowe"),
            "session": agent.get("sesja"), "parent_session": agent.get("sesja"), "role": "background",
            "number": agent.get("nr"), "agent_id": agent.get("id"), "cli_session": agent.get("sesja_cli") or agent.get("id"),
            "type": agent.get("typ"), "project_dir": ORCHESTRATOR_PROJECT_DIR if agent.get("typ") == "orkiestrator" else SUBAGENT_PROJECT_DIR,
            "team_role": agent.get("rola_nazwa") or agent.get("rola") or "",
            "model": agent.get("model"), "goal": goal[:120], "state": STATE_NAMES.get(agent.get("stan"), "error"),
            "pid": agent.get("pid_runnera"), "started_at": agent.get("start"), "ended_at": agent.get("koniec"),
            "last_step": str(agent.get("ostatni_krok") or "")[:160], "model_account": agent.get("konto_modelu"),
            "usage": usage_of(agent), "updated_at": now_iso(),
            # komunikat błędu (≤160 znaków) tylko dla agenta w błędzie; czyta go obserwator rejestru (powiadomienie o błędzie)
            **({"error": " ".join(str(agent.get("blad")).split())[:160]} if agent.get("blad") and STATE_NAMES.get(agent.get("stan"), "error") == "error" else {}),
            # tryb powiadomień o zmianie stanu (none | finish | error) z `danaco_agent_start`; wpis bez pola czyta się jak wartość domyślna obserwatora
            **({"notify": agent["notify"]} if agent.get("notify") in NOTIFY_VALUES else {})}


def entry_path(key: str) -> str:
    return os.path.join(registry_dir(), f"{key}.json")


def reserve(key: str, agent: dict, limit: int | None = None) -> int:
    """Rezerwuje pozycję w pułapie łącznym i zapisuje wpis; `TotalLimitReached`, gdy pracuje już `limit` agentów."""
    limit = TOTAL_LIMIT if limit is None else limit
    entry = entry_from_agent(key, agent)
    if entry["pid"] is None:
        entry["pid"] = os.getpid()
    with global_lock():
        running = sum(1 for other in read_entries() if other.get("key") != key and is_running(other))
        if running >= limit:
            raise TotalLimitReached(running, limit)
        write_json_atomic(entry_path(key), entry)
    prune()
    return running + 1


def sync(key: str, agent: dict) -> None:
    """Odświeża wpis agenta po zmianie jego `agent.json` (bez rezerwacji; błąd rejestru nie przerywa pracy agenta)."""
    try:
        ensure_dir()
        write_json_atomic(entry_path(key), entry_from_agent(key, agent))
    except OSError:
        pass


def release(key: str) -> None:
    try:
        os.remove(entry_path(key))
    except OSError:
        pass


def prune() -> None:
    """Usuwa własne wpisy agentów zakończonych dawniej niż FINAL_KEEP_S."""
    limit = time.time() - FINAL_KEEP_S
    for entry in read_entries():
        if entry.get("state") not in RUNNING_STATES:
            try:
                if os.stat(entry_path(entry["key"])).st_mtime < limit:
                    os.remove(entry_path(entry["key"]))
            except OSError:
                pass


def is_agent_session(cli_session: str) -> bool:
    """Czy identyfikator sesji Danaco Code CLI należy do agenta w tle (guard głębokości: agent nie uruchamia agentów)."""
    return bool(cli_session) and any(cli_session in (e.get("cli_session"), e.get("agent_id")) for e in read_entries())


def gateway_sessions() -> dict[str, dict]:
    """Widok sesji bramy API: identyfikator sesji -> wpis (konto z puli, liczniki żądań i tokenów); pusty, gdy brak odczytu."""
    try:
        with open(GATEWAY_SESSIONS, encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, ValueError):
        return {}
    sessions = data.get("sessions") if isinstance(data, dict) else None
    return sessions if isinstance(sessions, dict) else {}


def gateway_usage(entry: dict | None) -> dict | None:
    if not isinstance(entry, dict):
        return None
    return {"pool_account": entry.get("account"), "model": entry.get("model"), "requests": int(entry.get("requests") or 0),
            "errors": int(entry.get("errors") or 0), "input_tokens": int(entry.get("input_tokens") or 0),
            "output_tokens": int(entry.get("output_tokens") or 0),
            "cache_read_tokens": int(entry.get("cache_read_input_tokens") or 0),
            "cache_write_tokens": int(entry.get("cache_creation_input_tokens") or 0),
            "first_seen": entry.get("first_seen"), "last_seen": entry.get("last_seen"), "last_status": entry.get("last_status")}


def build_preview() -> dict:
    """Drzewo sesji dla aplikacji desktop: sesja nadrzędna -> agenci w tle (cel, stan, zużycie)."""
    gateway = gateway_sessions()
    sessions: dict[tuple, dict] = {}
    totals = {"running": 0, "agents": 0, "cost_usd": 0.0}
    for entry in sorted(read_entries(), key=lambda e: (str(e.get("started_at")), str(e.get("key")))):
        state = entry.get("state")
        if state in RUNNING_STATES and not process_alive(entry.get("pid")):
            state = "error"
        node = sessions.setdefault((entry.get("account"), entry.get("parent_session")), {
            "session": entry.get("parent_session"), "account": entry.get("account"), "role": "main", "agents": [],
            "gateway": gateway_usage(gateway.get(str(entry.get("parent_session")))),
            "profile": (gateway.get(str(entry.get("parent_session"))) or {}).get("profile")})
        node["agents"].append({"number": entry.get("number"), "agent_id": entry.get("agent_id"), "type": entry.get("type"),
                               "project_dir": entry.get("project_dir"),
                               "team_role": entry.get("team_role"), "model": entry.get("model"), "goal": entry.get("goal"),
                               "state": state, "started_at": entry.get("started_at"), "ended_at": entry.get("ended_at"),
                               "last_step": entry.get("last_step"), "model_account": entry.get("model_account"),
                               "usage": entry.get("usage") or {},
                               "gateway": gateway_usage(gateway.get(str(entry.get("cli_session"))) or gateway.get(str(entry.get("agent_id"))))})
        totals["agents"] += 1
        totals["running"] += state in RUNNING_STATES
        totals["cost_usd"] = round(totals["cost_usd"] + float((entry.get("usage") or {}).get("cost_usd") or 0), 6)
    return {"schema_version": SCHEMA_VERSION, "generated_at": now_iso(), "total_limit": TOTAL_LIMIT, "totals": totals,
            "sessions": list(sessions.values())}


#: Opis błędu ostatniego nieudanego zapisu `preview.json` (pusty po udanym zapisie); czyta go `publish`.
last_preview_error = ""


def write_preview() -> bool:
    """Zapisuje `preview.json` (0640, grupa PREVIEW_GROUP, gdy konto procesu może ją ustawić); tylko proces publikujący.
    Brakujący katalog rejestru zakłada z prawami 1777; przyczynę nieudanego zapisu zostawia w `last_preview_error`."""
    global last_preview_error
    path = os.path.join(registry_dir(), PREVIEW_FILE)
    try:
        ensure_dir()
        write_json_atomic(path, build_preview(), mode=0o640)
        try:
            os.chown(path, -1, grp.getgrnam(PREVIEW_GROUP).gr_gid)
        except (KeyError, OSError):
            pass
    except OSError as error:
        last_preview_error = f"{path}: {error}"
        return False
    last_preview_error = ""
    return True


def publish(interval_s: float = PUBLISH_INTERVAL_S, once: bool = False) -> bool:
    """Pętla usługi `danaco-agents-preview`: odświeża `preview.json` co `interval_s` sekund (`once`: jeden zapis).
    Nieudany zapis i jego ustąpienie trafiają na stderr (dziennik usługi) raz na zmianę stanu; wynik: czy ostatni zapis się powiódł."""
    reported = ""
    while True:
        error = "" if write_preview() else last_preview_error
        if error and error != reported:
            print(f"agent_registry: nie zapisano danych podglądu ({error}); katalog rejestru {registry_dir()} zakłada "
                  "systemd-tmpfiles z /etc/tmpfiles.d/danaco-config.conf (1777 root root).", file=sys.stderr, flush=True)
        elif not error and reported:
            print("agent_registry: zapis danych podglądu przywrócony.", file=sys.stderr, flush=True)
        reported = error
        if once:
            return not error
        time.sleep(interval_s)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "preview":
        print(json.dumps(build_preview(), ensure_ascii=False, indent=1))
    elif len(sys.argv) >= 2 and sys.argv[1] == "publish":
        if not publish(float(next((a for a in sys.argv[2:] if not a.startswith("--")), PUBLISH_INTERVAL_S)), once="--once" in sys.argv):
            sys.exit(1)
    else:
        print("Użycie: agent_registry.py preview | publish [sekundy] [--once]", file=sys.stderr)
        sys.exit(2)
