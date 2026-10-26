#!/usr/bin/env python3
"""Serwer MCP (stdio) `danaco-agents-mcp`: agenci w tle jako osobne procesy Danaco Code CLI.

Narzędzia: `agent_run`, `agent_result`, `agent_message`, `agent_stop`. Cała logika jest w `background_agents.py`
(ten sam moduł obsługuje proces w tle i polecenia `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` w hooku). Sesję zlecającą
serwer rozpoznaje po `CLAUDE_CODE_SESSION_ID` (ta sama wartość trafia do hooków jako `session_id`); bez niej używa pid procesu
nadrzędnego. Odpowiedź na `tools/list` nie wymaga żadnej zmiennej środowiska. Środowisko procesu pochodzi z listy dozwolonej
(`mcp_environment.py`). Rejestr agentów wszystkich sesji (pułap łączny, dane podglądu dla aplikacji desktop): `agent_registry.py`.
"""

import json
import os
import sys
import threading

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import background_agents as A  # noqa: E402
import mcp_environment  # noqa: E402

VERSION = "2.0"
OUTPUT_LOCK = threading.Lock()
TOOL_THREADS: list[threading.Thread] = []

INSTRUCTIONS = (
    "Narzędzia uruchamiają agentów w tle jako osobne procesy Danaco Code CLI, niezależnie od tej sesji. Agent w tle nie widzi "
    "rozmowy: w zadaniu podaj pełny zakres, zakazy i oczekiwany wynik. Praca idzie w tle; gdy agent zakończy turę, zawiedzie albo "
    "poprosi o decyzję, bezczynna sesja zostanie wybudzona zdarzeniem systemowym „[danaco-agent] #N … — odbierz agent_result N” "
    "(w trakcie tury zdarzenie przyjdzie przy najbliższym narzędziu); nie jest to wiadomość Danaco Official. Wynik odbierzesz "
    "narzędziem agent_result, decyzję prześlesz narzędziem agent_message. Danaco Official widzi agentów poleceniem /zespol-agenci-lista, "
    "ich przebieg poleceniem /zespol-agenci-podglad i może do nich pisać (/zespol-agenci-napisz). Agent w tle nie uruchamia kolejnych agentów. "
    "Na serwerze może pracować najwyżej 1000 agentów w tle łącznie."
)


def session_id() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or f"proces-{os.getppid()}"


def schema(properties: dict, required: list | None = None) -> dict:
    return {"type": "object", "properties": properties, "required": required or [], "additionalProperties": False}


NUMBER = {"type": "integer", "description": "Numer agenta w tej sesji (z odpowiedzi agent_run albo z /zespol-agenci-lista)"}


def tool_run(arg: dict) -> str:
    # Typ pusty: z roli (roles.json), bez roli typ domyślny konta (background_agents.launch).
    dane = A.launch(session_id(), str(arg.get("type") or ""), str(arg.get("task") or ""), str(arg.get("description") or ""),
                     str(arg.get("model") or ""), str(arg.get("directory") or ""), role=str(arg.get("role") or ""),
                     effort=str(arg.get("effort") or ""), max_turns=arg.get("max_turns") or 0, budget_usd=arg.get("budget_usd") or 0,
                     write_scope=arg.get("write_scope"), worktree=arg.get("worktree") if isinstance(arg.get("worktree"), bool) else None)
    if dane["stan"] not in A.WORKING_STATES:
        return A.agent_description(dane, False, z_zadaniem=True)
    return A.agent_description(dane, False, z_zadaniem=True) + "\nPraca idzie w tle; wynik: agent_result, dalsze zlecenie: agent_message."


def tool_result(arg: dict) -> str:
    return A.agent_description(A.result(session_id(), int(arg["number"]), min(float(arg.get("wait_s") or 0), 1800)), True,
                         arg.get("full") is True)


def tool_message(arg: dict) -> str:
    text = str(arg.get("text") or "")
    dane = A.message(session_id(), int(arg["number"]), text, "agent główny")
    resumed = dane.pop("_wznowiony", False)
    return (A.agent_description(dane, False, wiadomosc=text) + "\n"
            + ("Wznowiono zakończonego agenta (--resume) z tą wiadomością." if resumed
               else "Wiadomość trafi do działającego agenta przy jego najbliższym kroku."))


def tool_stop(arg: dict) -> str:
    return A.agent_description(A.zatrzymaj(session_id(), int(arg["number"])), False)


RUN_TEXT = (
    "Uruchamia agenta w tle jako osobny proces Danaco Code CLI (konto systemowe tej sesji). Typy: ogolny (odczyt, zmiany, powłoka), "
    "rozpoznanie (czytanie kodu i serwera bez zmian), wykonawca (wykonanie wydzielonej części zadania do końca), planowanie "
    "(plan bez zmian), weryfikator (sprawdzenie wyniku prawdziwą drogą, bez zmian), orkiestrator (agent pośredniczący, który we "
    "własnej sesji prowadzi całą orkiestrację: podagenci narzędziem Agent i przepływy pracy Workflow; używaj go, gdy Danaco "
    "Official zleca orkiestrację albo workflow). Agent nie widzi rozmowy — zadanie ma być samowystarczalne. Zwraca numer; wynik "
    "odbierasz narzędziem agent_result, a po zakończeniu dostajesz powiadomienie. Zespół (/zespol): role researcher, executor, "
    "controller, debugger z roles.json (typ, model, effort, limit tur, budżet); write_scope to jedyne katalogi zapisu agenta "
    "(nakładanie na zakres pracującego agenta = odmowa), worktree daje własne drzewo git na osobnej gałęzi. Agent w tle nie "
    "uruchamia kolejnych agentów; łącznie na serwerze pracuje najwyżej 1000 agentów w tle."
)
RESULT_TEXT = (
    "Stan i wynik agenta, skrócony do 40 wierszy / 4000 znaków, ze ścieżką pliku z pełnym wynikiem (full=true zwraca wynik do "
    "granicy odpowiedzi narzędzia; całość zawsze w pliku). Z wait_s czeka do tylu sekund (maks. 1800) na koniec bieżącej tury; "
    "bez niej odpowiada od razu."
)
MESSAGE_TEXT = "Wiadomość do agenta: do działającego trafia przy jego najbliższym kroku, zakończonego wznawia (--resume tej samej sesji)."
STOP_TEXT = "Zatrzymuje agenta (kończy jego proces; sesję można wznowić narzędziem agent_message)."


def run_schema() -> dict:
    return schema({"type": {"type": "string", "enum": sorted(A.load_config()["miejsca"]),
                            "description": "Typ agenta (domyślnie z roli, bez roli typ domyślny konta)"},
                   "task": {"type": "string", "description": "Pełne zadanie: zakres, zakazy, oczekiwany wynik, ścieżki"},
                   "description": {"type": "string", "description": "Krótki opis celu do listy (domyślnie początek zadania)"},
                   "model": {"type": "string", "description": "sonnet-5-5 (domyślny), opus-5-5 albo opus-4-8 (także pełny identyfikator)"},
                   "directory": {"type": "string", "description": "Katalog roboczy agenta (domyślnie katalog tej sesji)"},
                   "role": {"type": "string", "enum": ["researcher", "executor", "controller", "debugger"],
                            "description": "Rola w zespole: wartości domyślne typu, modelu, effortu, tur, budżetu i zakresu z roles.json"},
                   "effort": {"type": "string", "enum": list(A.EFFORTY), "description": "Wysiłek modelu (domyślnie z roli albo profilu)"},
                   "max_turns": {"type": "integer", "minimum": 0, "maximum": A.MAX_TURNS,
                                 "description": "Limit tur jednego uruchomienia (0 = z roli albo bez limitu)"},
                   "budget_usd": {"type": "number", "minimum": 0, "maximum": A.MAX_BUDGET_USD,
                                  "description": "Budżet USD łącznie ze wznowieniami; po przekroczeniu agent zatrzymany (0 = z roli)"},
                   "write_scope": {"type": "array", "items": {"type": "string"}, "maxItems": A.MAX_SCOPE_DIRS,
                                   "description": "Katalogi, w których agent może zapisywać (poza nimi hook odmawia); rozłączne z innymi agentami"},
                   "worktree": {"type": "boolean",
                                "description": "Własny git worktree w $TMPDIR na osobnej gałęzi (executor domyślnie tak); scala koordynator"}},
                  ["task"])


def tools() -> dict:
    return {
        "agent_run": (tool_run, RUN_TEXT, run_schema()),
        "agent_result": (tool_result, RESULT_TEXT,
                         schema({"number": NUMBER, "wait_s": {"type": "integer", "description": "Ile sekund czekać na wynik (domyślnie 0)"},
                                 "full": {"type": "boolean", "description": "Zwróć wynik do granicy odpowiedzi (domyślnie skrócony, całość w pliku)"}},
                                ["number"])),
        "agent_message": (tool_message, MESSAGE_TEXT,
                          schema({"number": NUMBER, "text": {"type": "string", "description": "Treść wiadomości"}}, ["number", "text"])),
        "agent_stop": (tool_stop, STOP_TEXT, schema({"number": NUMBER}, ["number"])),
    }


TOOLS = tools()


def respond(id_, result=None, error=None):
    message = {"jsonrpc": "2.0", "id": id_}
    if error:
        message["error"] = error
    else:
        message["result"] = result
    with OUTPUT_LOCK:
        sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def error_result(id_, text: str):
    respond(id_, {"content": [{"type": "text", "text": text}], "isError": True})


def call_tool(id_, name: str, arg: dict):
    # Plik konta sesji (DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_FILTER_ENABLED): narzędzia dozwolone agentowi głównemu.
    # Lista `tools/list` zostaje pełna; odmowa zapada przy wywołaniu.
    allowed = A.main_agent_tools()
    if allowed is not None and name not in allowed:
        error_result(id_, f"Błąd: narzędzie {name} jest wyłączone dla agenta głównego w pliku konta Danaco Official "
                          f"(DCC_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED: {', '.join(allowed)}). Nie szukaj obejścia.")
        return
    try:
        respond(id_, {"content": [{"type": "text", "text": TOOLS[name][0](arg)}], "isError": False})
    except A.AgentError as error:
        error_result(id_, f"Błąd: {error}")
    except (KeyError, ValueError, TypeError) as error:
        error_result(id_, f"Błąd argumentów: {error.__class__.__name__}: {error}")
    except Exception as error:  # błąd narzędzia wraca do modelu, serwer działa dalej
        error_result(id_, f"Błąd: {error.__class__.__name__}: {error}")


def handle(message: dict):
    method, id_ = message.get("method"), message.get("id")
    if id_ is None:
        return
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion") or "2025-06-18"
        respond(id_, {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "danaco-agents-mcp", "version": VERSION}, "instructions": INSTRUCTIONS})
    elif method == "ping":
        respond(id_, {})
    elif method == "tools/list":
        respond(id_, {"tools": [{"name": n, "description": d, "inputSchema": s} for n, (_, d, s) in TOOLS.items()]})
    elif method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        if name not in TOOLS:
            respond(id_, error={"code": -32602, "message": f"Nieznane narzędzie: {name}"})
            return
        thread = threading.Thread(target=call_tool, args=(id_, name, params.get("arguments") or {}), daemon=True)
        TOOL_THREADS[:] = [t for t in TOOL_THREADS if t.is_alive()]
        TOOL_THREADS.append(thread)
        thread.start()
    else:
        respond(id_, error={"code": -32601, "message": f"Nieobsługiwana metoda: {method}"})


def main():
    mcp_environment.restart_with_allowed_environment()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            respond(None, error={"code": -32700, "message": "Niepoprawny JSON"})
            continue
        for item in (message if isinstance(message, list) else [message]):
            handle(item)
    for thread in list(TOOL_THREADS):
        thread.join()


if __name__ == "__main__":
    main()
