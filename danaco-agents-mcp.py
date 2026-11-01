#!/usr/bin/env python3
"""Serwer MCP (stdio) `danaco-agents-mcp`: agenci w tle jako osobne procesy Danaco Code CLI.

Narzędzia (nazwy w TOOL_NAMES): `danaco_agent_start`, `danaco_agent_result`, `danaco_agent_send`, `danaco_agent_stop`,
`danaco_agent_list`. Schematy wejścia są płaskie i nie dopuszczają pól spoza schematu; `danaco_agent_result` zwraca też
`structuredContent` zgodny z RESULT_OUTPUT_SCHEMA. Cała logika jest w `background_agents.py` (ten sam moduł obsługuje proces
w tle i polecenia `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz` w hooku). Sesję zlecającą serwer
rozpoznaje po `CLAUDE_CODE_SESSION_ID` (ta sama wartość trafia do hooków jako `session_id`); bez niej używa pid procesu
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

VERSION = "3.0"
OUTPUT_LOCK = threading.Lock()
TOOL_THREADS: list[threading.Thread] = []
TOOL_NAMES = {"start": "danaco_agent_start", "result": "danaco_agent_result", "send": "danaco_agent_send",
              "stop": "danaco_agent_stop", "list": "danaco_agent_list"}
#: Stany agenta w wyniku strukturalnym (nazwy angielskie, jak w danych podglądu `preview.json`).
STATE_NAMES = {"uruchamianie": "starting", "pracuje": "working", "gotowy": "ready", "zakonczony": "finished",
               "blad": "error", "zatrzymany": "stopped"}
LIST_FILTERS = {"all": None, "working": A.WORKING_STATES, "finished": ("gotowy", "zakonczony"), "failed": ("blad",),
                "stopped": ("zatrzymany",)}


def tool_ref(key: str) -> str:
    """Nazwa narzędzia tego serwera do opisów i komunikatów, z jednej tabeli TOOL_NAMES."""
    return f"`{TOOL_NAMES[key]}`"


INSTRUCTIONS = (
    "Narzędzia uruchamiają agentów w tle jako osobne procesy Danaco Code CLI, niezależnie od tej sesji. Agent w tle nie widzi "
    "rozmowy: zadanie musi podać pełny zakres, zakazy i oczekiwany wynik. Gdy agent zakończy turę, zawiedzie albo poprosi "
    "o decyzję, bezczynna sesja zostanie wybudzona zdarzeniem systemowym „[danaco-agent] #N … — odbierz {result} N” (w trakcie "
    "tury zdarzenie przyjdzie przy najbliższym narzędziu); nie jest to wiadomość Danaco Official. Wynik odbiera {result}, "
    "decyzję przekazuje {send}, wykaz agentów sesji daje {list}. Danaco Official widzi agentów poleceniem /zespol-agenci-lista, "
    "ich przebieg poleceniem /zespol-agenci-podglad i może do nich pisać (/zespol-agenci-napisz). Agent w tle nie uruchamia "
    "kolejnych agentów. Na serwerze może pracować najwyżej 1000 agentów w tle łącznie."
)


class ArgumentError(ValueError):
    """Argument narzędzia jest nieprawidłowy; komunikat jest pełnym zdaniem z poprawną postacią."""


def session_id() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or f"proces-{os.getppid()}"


def schema(properties: dict, required: list | None = None) -> dict:
    """Schemat wejścia narzędzia: jeden płaski obiekt bez pól spoza `properties`."""
    return {"type": "object", "properties": properties, "required": required or [], "additionalProperties": False}


def text_argument(arg: dict, name: str, required: bool = False, low: int = 1, high: int = 100000) -> str:
    value = arg.get(name)
    if value is None or (isinstance(value, str) and not value.strip() and not required):
        if required:
            raise ArgumentError(f"Pole {name} jest wymagane.")
        return ""
    if not isinstance(value, str):
        raise ArgumentError(f"Pole {name} musi być napisem.")
    if not low <= len(value.strip()) <= high:
        raise ArgumentError(f"Pole {name} musi mieć od {low} do {high} znaków; podano {len(value.strip())}.")
    return value.strip()


def number_argument(arg: dict, name: str, default, low, high, integer: bool = True):
    value = arg.get(name, default)
    if isinstance(value, str):
        try:
            value = int(value.strip()) if integer else float(value.strip())
        except ValueError:
            raise ArgumentError(f"Pole {name} musi być liczbą od {low} do {high}.") from None
    if isinstance(value, bool) or not isinstance(value, int if integer else (int, float)):
        raise ArgumentError(f"Pole {name} musi być liczbą{' całkowitą' if integer else ''} od {low} do {high}.")
    if not low <= value <= high:
        raise ArgumentError(f"Pole {name} musi mieścić się w zakresie od {low} do {high}; podano {value}.")
    return value


def boolean_argument(arg: dict, name: str, default):
    value = arg.get(name, default)
    if isinstance(value, str) and value.strip().lower() in ("true", "false"):
        return value.strip().lower() == "true"
    if value is not None and not isinstance(value, bool):
        raise ArgumentError(f"Pole {name} musi mieć wartość true albo false.")
    return value


def choice_argument(arg: dict, name: str, allowed, default: str = "") -> str:
    value = arg.get(name, default)
    if value in (None, ""):
        return default
    if value not in allowed:
        raise ArgumentError(f"Pole {name} przyjmuje wyłącznie wartości: {', '.join(allowed)}; podano {value!r}.")
    return value


def agent_number(arg: dict) -> int:
    return number_argument(arg, "number", None, 1, 100000)


def tool_start(arg: dict) -> str:
    task = text_argument(arg, "task", required=True, low=20)
    scope = arg.get("write_scope")
    if scope is not None and (not isinstance(scope, list) or not all(isinstance(p, str) and p.strip() for p in scope)
                              or len(scope) > A.MAX_SCOPE_DIRS):
        raise ArgumentError(f"Pole write_scope musi być listą najwyżej {A.MAX_SCOPE_DIRS} niepustych ścieżek.")
    # Typ pusty: z roli (roles.json), bez roli typ domyślny konta (background_agents.launch).
    dane = A.launch(session_id(), choice_argument(arg, "type", sorted(A.load_config()["miejsca"])), task,
                    text_argument(arg, "description", high=120), text_argument(arg, "model", high=200),
                    text_argument(arg, "directory", high=4096),
                    role=choice_argument(arg, "role", ("researcher", "executor", "controller", "debugger")),
                    effort=choice_argument(arg, "effort", tuple(A.EFFORTY)),
                    max_turns=number_argument(arg, "max_turns", 0, 0, A.MAX_TURNS),
                    budget_usd=number_argument(arg, "budget_usd", 0, 0, A.MAX_BUDGET_USD, integer=False),
                    write_scope=scope, worktree=boolean_argument(arg, "worktree", None))
    text = A.agent_description(dane, False, z_zadaniem=True)
    if dane["stan"] not in A.WORKING_STATES:
        return text
    return f"{text}\nPraca idzie w tle; wynik: {tool_ref('result')}, dalsze zlecenie: {tool_ref('send')}."


def result_data(dane: dict, text: str) -> dict:
    """Wynik strukturalny `danaco_agent_result`, zgodny z RESULT_OUTPUT_SCHEMA."""
    path = os.path.join(A.agent_dir(dane["sesja"], dane["nr"]), "wynik.txt")
    return {"number": int(dane["nr"]), "state": STATE_NAMES.get(dane.get("stan"), "error"), "type": dane.get("typ") or "",
            "model": dane.get("model") or "", "description": dane.get("opis") or "", "duration": A.duration(dane),
            "costUsd": float(dane.get("koszt_laczny_usd") or 0.0), "resultPath": path if os.path.isfile(path) else None,
            "message": text}


def tool_result(arg: dict) -> tuple[str, dict]:
    number = agent_number(arg)
    wait_s = number_argument(arg, "wait_s", 0, 0, 1800)
    full = boolean_argument(arg, "full", False)
    dane = A.result(session_id(), number, wait_s)
    text = A.agent_description(dane, True, full is True)
    return text, result_data(dane, text)


def tool_send(arg: dict) -> str:
    number = agent_number(arg)
    text = text_argument(arg, "text", required=True, high=50000)
    dane = A.message(session_id(), number, text, "agent główny")
    resumed = dane.pop("_wznowiony", False)
    return (A.agent_description(dane, False, wiadomosc=text) + "\n"
            + ("Wznowiono zakończonego agenta (--resume) z tą wiadomością." if resumed
               else "Wiadomość trafi do działającego agenta przy jego najbliższym kroku."))


def tool_stop(arg: dict) -> str:
    number = agent_number(arg)
    unnecessary = boolean_argument(arg, "zbedny", False) is True
    reason = text_argument(arg, "powod", high=1000)
    if unnecessary and not reason:
        raise ArgumentError("Pole powod jest wymagane przy zbedny=true: należy podać, dlaczego praca agenta jest zbędna.")
    return A.agent_description(A.stop_by_main_agent(session_id(), number, unnecessary, reason), False)


def tool_list(arg: dict) -> str:
    state = choice_argument(arg, "state", tuple(LIST_FILTERS), "all")
    allowed = LIST_FILTERS[state]
    agents = [a for a in A.session_agents(session_id()) if allowed is None or a.get("stan") in allowed]
    if not agents:
        return (f"Agenci tej sesji w stanie {state}: brak." if state != "all"
                else f"Agenci tej sesji: brak. Agenta uruchamia {tool_ref('start')}.")
    lines = [f"Agenci tej sesji ({len(agents)}, filtr {state}); wynik agenta: {tool_ref('result')}."]
    for a in agents:
        path = os.path.join(A.agent_dir(a["sesja"], a["nr"]), "wynik.txt")
        lines.append(f"- #{a['nr']} {STATE_NAMES.get(a.get('stan'), a.get('stan'))}: {A.D.shorten(a.get('opis') or a.get('zadanie'), 120)}"
                     f" | typ {a.get('typ') or '-'} | model {a.get('model') or '-'} | czas {A.duration(a)}"
                     f" | koszt {float(a.get('koszt_laczny_usd') or 0.0):.2f} USD"
                     + (f" | wynik: {path}" if os.path.isfile(path) else ""))
    return "\n".join(lines)


START_TEXT = """Uruchamia agenta w tle jako osobny proces Danaco Code CLI na koncie tej sesji; agent nie widzi rozmowy.

# Instrukcje
- Zadanie musi być samowystarczalne: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik.
- Należy użyć do niezależnej pracy równoległej albo długiej, której wynik nie jest potrzebny w bieżącym kroku.
- Wynik podaje numer agenta, typ, model, katalog roboczy i zakres zapisu. Po zakończeniu tury przychodzi zdarzenie systemowe „[danaco-agent] #N”; wynik odbiera {result}.
- Typy: ogolny (odczyt, zmiany, powłoka), rozpoznanie (odczyt bez zmian), wykonawca (wydzielona część zadania do końca), planowanie (plan bez zmian), weryfikator (sprawdzenie wyniku bez zmian), orkiestrator (prowadzi we własnej sesji podagentów i przepływy pracy).
- Pole `role` nadaje wartości domyślne z roles.json; `write_scope` to jedyne katalogi zapisu agenta i musi być rozłączny z zakresami pracujących agentów; `worktree` daje osobne drzewo git na osobnej gałęzi.

NIE należy używać tego narzędzia do krótkiego odczytu albo jednego polecenia ani do pracy wymagającej kontekstu rozmowy. Agent w tle nie uruchamia kolejnych agentów; na serwerze pracuje łącznie najwyżej 1000 agentów w tle.

Przykład: task „Sprawdź testy w /ścieżka/projekt; nie zmieniaj plików; wynik zapisz w /ścieżka/raport.md”, type „rozpoznanie”."""

RESULT_TEXT = """Zwraca stan i wynik agenta w tle tej sesji; wynik skrócony do 40 wierszy i 4000 znaków, pełny w pliku.

# Instrukcje
- Należy użyć po zdarzeniu „[danaco-agent] #N” albo przed decyzją zależną od wyniku agenta.
- Pole `wait_s` czeka do końca bieżącej tury agenta, najwyżej podaną liczbę sekund.
- Pole `full` równe true zwraca wynik do granicy odpowiedzi narzędzia; całość zawsze leży w pliku z pola `resultPath`.
- Wynik strukturalny podaje `state`: starting, working, ready, finished, error albo stopped.

NIE należy odpytywać tego narzędzia cyklicznie; zdarzenie o końcu tury przychodzi samo. Wykaz wszystkich agentów sesji daje {list}.

Przykłady: number 3; number 3, wait_s 600."""

SEND_TEXT = """Przesyła wiadomość agentowi w tle tej sesji: działający dostaje ją przy najbliższym kroku, zakończony zostaje wznowiony.

# Instrukcje
- Należy użyć do decyzji, o którą agent prosi, korekty zadania albo kolejnego etapu tej samej pracy.
- Wznowienie zakończonego agenta działa w tej samej sesji Code CLI (`--resume`) i zachowuje jego kontekst.
- Wynik podaje stan agenta i informację, czy wiadomość czeka na krok, czy wznowiła agenta.

NIE należy używać tego narzędzia do nowej, niezależnej pracy; służy do tego {start}.

Przykład: number 3, text „Zastosuj wariant B i zakończ raportem.”"""

STOP_TEXT = """Zatrzymuje agenta w tle tej sesji: kończy jego proces i zachowuje sesję do wznowienia.

# Instrukcje
- Należy użyć, gdy praca agenta jest zbędna, wykracza poza zadanie albo przekracza budżet.
- Warunek: zatrzymanie jest odrzucane, gdy agent pracuje krócej niż 600 s (próg konta, zmienna DCC_BACKGROUND_AGENT_STOP_MIN_SECONDS) i nie dostał od agenta głównego żadnej wiadomości poza zadaniem startowym. Zmianę zakresu przekazuje wtedy {send}.
- Gdy praca agenta jest zbędna, zatrzymanie przechodzi bez względu na czas pracy po podaniu pola `zbedny` równego true i pola `powod` (wymagane przy `zbedny` równym true; zapisywane w stanie agenta i w dzienniku). Samo pole `powod` bez `zbedny` nie omija warunku.
- Zatrzymanie przez Danaco Official i przez aplikację nie podlega temu warunkowi.
- Zatrzymanego agenta wznawia {send}; ponowne zatrzymanie zwraca ten sam stan.

NIE należy zatrzymywać agenta, aby zmienić jego zakres ani w celu odczytu wyniku; zakres koryguje {send}, a wynik daje {result}.

Przykłady: number 3; number 3, zbedny true, powod „zadanie wykonano w innej sesji”."""

LIST_TEXT = """Zwraca wykaz agentów w tle uruchomionych przez tę sesję: numer, stan, cel, typ, model, czas, koszt i plik wyniku.

# Instrukcje
- Należy użyć po wznowieniu sesji, przed uruchomieniem kolejnego agenta (zakresy zapisu) albo gdy numer agenta jest nieznany.
- Pole `state` filtruje wykaz: all, working, finished (gotowy albo zakończony), failed albo stopped.

NIE należy używać tego narzędzia do wyniku jednego agenta; służy do tego {result}.

Przykłady: bez argumentów; state „working”."""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
NUMBER = {"type": "integer", "minimum": 1, "description": "Numer agenta w tej sesji z wyniku uruchomienia albo wykazu agentów.",
          "examples": [3]}
RESULT_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "number": {"type": "integer"},
        "state": {"type": "string", "enum": sorted(set(STATE_NAMES.values()))},
        "type": {"type": "string"},
        "model": {"type": "string"},
        "description": {"type": "string"},
        "duration": {"type": "string"},
        "costUsd": {"type": "number"},
        "resultPath": {"type": ["string", "null"]},
        "message": {"type": "string"},
    },
    "required": ["number", "state", "message"],
}


def tool_definitions() -> dict:
    """Narzędzia serwera: nazwa -> (obsługa, tytuł, opis, schemat wejścia, adnotacje, schemat wyniku albo None)."""
    refs = {key: tool_ref(key) for key in TOOL_NAMES}
    config = A.load_config()
    models = [A.short_model(m) for m in config.get("modele") or []]
    return {
        TOOL_NAMES["start"]: (tool_start, "Uruchomienie agenta w tle", START_TEXT.format(**refs), schema({
            "task": {"type": "string", "minLength": 20, "maxLength": 100000,
                     "description": "Pełne zadanie: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik."},
            "description": {"type": "string", "maxLength": 120,
                            "description": "Krótki opis celu do wykazu agentów. Domyślnie początek zadania."},
            "type": {"type": "string", "enum": sorted(config["miejsca"]),
                     "description": "Typ agenta i jego uprawnienia. Domyślnie typ z roli, bez roli typ domyślny konta."},
            "role": {"type": "string", "enum": ["researcher", "executor", "controller", "debugger"],
                     "description": "Rola w zespole z wartościami domyślnymi z roles.json. Domyślnie brak roli."},
            "model": {"type": "string", "maxLength": 200,
                      "description": "Model agenta: nazwa krótka albo pełny identyfikator z listy dozwolonej "
                                     f"({', '.join(models) or 'lista konta'}). Domyślnie model domyślny konta albo typu.",
                      **({"examples": models[:1]} if models else {})},
            "effort": {"type": "string", "enum": list(A.EFFORTY),
                       "description": "Wysiłek modelu. Domyślnie wartość z roli albo profilu."},
            "directory": {"type": "string", "maxLength": 4096,
                          "description": "Katalog roboczy agenta jako ścieżka bezwzględna. Domyślnie katalog tej sesji."},
            "max_turns": {"type": "integer", "minimum": 0, "maximum": A.MAX_TURNS, "default": 0,
                          "description": "Limit tur jednego uruchomienia. Domyślnie 0, czyli wartość z roli albo brak limitu."},
            "budget_usd": {"type": "number", "minimum": 0, "maximum": A.MAX_BUDGET_USD, "default": 0,
                           "description": "Budżet w USD łącznie ze wznowieniami; po przekroczeniu agent zostaje zatrzymany. "
                                          "Domyślnie 0, czyli wartość z roli."},
            "write_scope": {"type": "array", "maxItems": A.MAX_SCOPE_DIRS, "items": {"type": "string", "minLength": 1},
                            "description": "Jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów. "
                                           "Domyślnie zakres z roli albo konta."},
            "worktree": {"type": "boolean",
                         "description": "Czy agent dostaje własny git worktree na osobnej gałęzi. Domyślnie wartość z roli "
                                        "(executor: true)."}}, ["task"]),
            {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": True}, None),
        TOOL_NAMES["result"]: (tool_result, "Wynik agenta w tle", RESULT_TEXT.format(**refs), schema({
            "number": NUMBER,
            "wait_s": {"type": "integer", "minimum": 0, "maximum": 1800, "default": 0,
                       "description": "Najdłuższy czas oczekiwania na koniec bieżącej tury agenta w sekundach. Domyślnie 0."},
            "full": {"type": "boolean", "default": False,
                     "description": "Czy zwrócić wynik do granicy odpowiedzi narzędzia. Domyślnie false, czyli wynik skrócony."}},
            ["number"]), READ_ONLY, RESULT_OUTPUT_SCHEMA),
        TOOL_NAMES["send"]: (tool_send, "Wiadomość do agenta w tle", SEND_TEXT.format(**refs), schema({
            "number": NUMBER,
            "text": {"type": "string", "minLength": 1, "maxLength": 50000, "description": "Treść wiadomości dla agenta."}},
            ["number", "text"]), {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False,
                                  "openWorldHint": False}, None),
        TOOL_NAMES["stop"]: (tool_stop, "Zatrzymanie agenta w tle", STOP_TEXT.format(**refs), schema({
            "number": NUMBER,
            "zbedny": {"type": "boolean", "default": False,
                       "description": "Czy praca agenta jest zbędna; true omija warunek czasu pracy i wymaga pola powod. Domyślnie false."},
            "powod": {"type": "string", "maxLength": 1000,
                      "description": "Powód zatrzymania, wymagany przy zbedny równym true; zapisywany w stanie agenta i w dzienniku."}},
            ["number"]),
                             {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True, "openWorldHint": False},
                             None),
        TOOL_NAMES["list"]: (tool_list, "Wykaz agentów w tle", LIST_TEXT.format(**refs), schema({
            "state": {"type": "string", "enum": list(LIST_FILTERS), "default": "all",
                      "description": "Filtr stanu agentów. Domyślnie all."}}), READ_ONLY, None),
    }


def tools_list() -> list[dict]:
    """Odpowiedź `tools/list`: narzędzia z tytułem, opisem, schematami i adnotacjami."""
    result = []
    for name, (_, title, description, input_schema, annotations, output_schema) in tool_definitions().items():
        tool = {"name": name, "title": title, "description": description, "inputSchema": input_schema,
                "annotations": {"title": title, **annotations}}
        if output_schema:
            tool["outputSchema"] = output_schema
        result.append(tool)
    return result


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
                          f"(DCC_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED: {', '.join(allowed)}). Nie należy szukać obejścia.")
        return
    try:
        if not isinstance(arg, dict):
            raise ArgumentError("Argumenty narzędzia muszą być obiektem JSON.")
        handler, _, _, input_schema, _, _ = tool_definitions()[name]
        unknown = sorted(set(arg) - set(input_schema["properties"]))
        if unknown:
            raise ArgumentError(f"Pola {', '.join(unknown)} nie należą do narzędzia. Dozwolone pola: "
                                f"{', '.join(input_schema['properties']) or 'brak'}.")
        result = handler(arg)
        if isinstance(result, tuple):
            respond(id_, {"content": [{"type": "text", "text": result[0]}], "structuredContent": result[1], "isError": False})
        else:
            respond(id_, {"content": [{"type": "text", "text": result}], "isError": False})
    except ArgumentError as error:
        error_result(id_, f"Błąd argumentów: {error}")
    except A.AgentError as error:
        error_result(id_, f"Błąd: {error}")
    except Exception as error:  # błąd narzędzia wraca do modelu, serwer działa dalej
        error_result(id_, f"Błąd: {error.__class__.__name__}: {error}")


def handle(message: dict):
    method, id_ = message.get("method"), message.get("id")
    if id_ is None:
        return
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion") or "2025-06-18"
        respond(id_, {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "danaco-agents-mcp", "version": VERSION},
                      "instructions": INSTRUCTIONS.format(**{key: tool_ref(key) for key in TOOL_NAMES})})
    elif method == "ping":
        respond(id_, {})
    elif method == "tools/list":
        respond(id_, {"tools": tools_list()})
    elif method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        if name not in TOOL_NAMES.values():
            respond(id_, error={"code": -32602, "message": f"Nieznane narzędzie: {name}. Narzędzia serwera: "
                                                          f"{', '.join(TOOL_NAMES.values())}."})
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
