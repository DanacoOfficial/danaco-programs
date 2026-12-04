#!/usr/bin/env python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP (stdio) `danaco-agents-mcp`: agenci w tle jako osobne procesy Danaco Code CLI.

Narzędzia (nazwy w TOOL_NAMES): `danaco_agent_start`, `danaco_agent_result`, `danaco_agent_send`, `danaco_agent_stop`,
`danaco_agent_list`. Schematy wejścia są płaskie i nie dopuszczają pól spoza schematu; `danaco_agent_result` zwraca też
`structuredContent` zgodny z RESULT_OUTPUT_SCHEMA. Cała logika jest w `background_agents.py` (ten sam moduł obsługuje proces
w tle i polecenia `/team-agents-list`, `/team-agents-preview`, `/team-agents-write` w hooku). Sesję zlecającą serwer
rozpoznaje po `CLAUDE_CODE_SESSION_ID` (ta sama wartość trafia do hooków jako `session_id`); bez niej używa pid procesu
nadrzędnego. Protokół, walidację argumentów i filtr narzędzi konta daje wspólny rdzeń `mcp_core.py`. Odpowiedź na `tools/list` nie wymaga żadnej zmiennej środowiska. Środowisko procesu pochodzi z listy dozwolonej
(`mcp_environment.py`). Rejestr agentów wszystkich sesji (pułap łączny, dane podglądu dla aplikacji desktop): `agent_registry.py`.
"""

import os
import pathlib
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import agent_watch as W
import background_agents as A
import mcp_core as core
import mcp_notify

VERSION = "3.0"
TOOL_NAMES = {"start": "danaco_agent_start", "result": "danaco_agent_result", "send": "danaco_agent_send",
              "stop": "danaco_agent_stop", "list": "danaco_agent_list"}
#: Stany agenta w wyniku strukturalnym (nazwy angielskie, jak w danych podglądu `preview.json`).
STATE_NAMES = {"uruchamianie": "starting", "pracuje": "working", "gotowy": "ready", "zakonczony": "finished",
               "blad": "error", "zatrzymany": "stopped"}
LIST_FILTERS = {"all": None, "working": A.WORKING_STATES, "finished": ("gotowy", "zakonczony"), "failed": ("blad",),
                "stopped": ("zatrzymany",), "error": ("blad",), "starting": ("uruchamianie",), "ready": ("gotowy",)}


def tool_ref(key: str) -> str:
    """Nazwa narzędzia tego serwera do opisów i komunikatów, z jednej tabeli TOOL_NAMES."""
    return f"`{TOOL_NAMES[key]}`"


INSTRUCTIONS = (
    "Narzędzia uruchamiają agentów w tle jako osobne procesy Danaco Code CLI, niezależnie od tej sesji. Agent w tle nie widzi "
    "rozmowy: zadanie musi podać pełny zakres, zakazy i oczekiwany wynik. Gdy agent zakończy turę, zawiedzie albo poprosi "
    "o decyzję, bezczynna sesja zostanie wybudzona zdarzeniem systemowym „[danaco-agent] #N … — odbierz {result} N” (w trakcie "
    "tury zdarzenie przyjdzie przy najbliższym narzędziu); nie jest to wiadomość Danaco Official. Wynik odbiera {result}, "
    "decyzję przekazuje {send}, wykaz agentów sesji daje {list}. Danaco Official widzi agentów poleceniem /team-agents-list, "
    "ich przebieg poleceniem /team-agents-preview i może do nich pisać (/team-agents-write). Agent w tle nie uruchamia "
    "kolejnych agentów. Na serwerze może pracować najwyżej 1000 agentów w tle łącznie."
)


ArgumentError = core.ArgumentError
session_id = core.session_id
text_argument = core.text_argument
number_argument = core.number_argument
choice_argument = core.choice_argument


def schema(properties: dict, required: list | None = None) -> dict:
    """Schemat wejścia narzędzia: jeden płaski obiekt bez pól spoza `properties`."""
    return core.schema(properties, required, always_required=True)


def boolean_argument(arg: dict, name: str, default):
    """Wartość logiczna; brak pola (None) jest dozwolony."""
    return core.boolean_argument(arg, name, default, allow_none=True)


def agent_number(arg: dict) -> int:
    return number_argument(arg, "number", None, 1, 100000)


def start_notify_default() -> str:
    """Domyślny tryb powiadomień: zmienna konta `DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY`, potem `default_notification` z `agents.json`, potem `finish`."""
    value = str(os.environ.get(W.NOTIFY_VARIABLE, "") or "").strip().lower()
    if value in W.NOTIFY_VALUES:
        return value
    configured = str(A.load_config().get("default_notification") or "").strip().lower()
    return configured if configured in W.NOTIFY_VALUES else W.NOTIFY_DEFAULT


def start_add_links(number: int) -> None:
    """Odnośniki wyniku uruchomienia: stan agenta (zasób) i katalog agenta z plikiem `wynik.txt` po zakończeniu."""
    core.add_call_link(f"danaco://agent/{number}/status", "stan agenta", "text/markdown", f"agent #{number}")
    core.add_call_link(A.agent_dir(session_id(), number), "katalog agenta: wynik.txt po zakończeniu", "inode/directory", f"katalog agenta #{number}")


def tool_start(arg: dict) -> str:
    task = text_argument(arg, "task", required=True, low=20)
    notify = choice_argument(arg, "notify", W.NOTIFY_VALUES, start_notify_default())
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
                    write_scope=scope, worktree=boolean_argument(arg, "worktree", None), notify=notify)
    W.ensure_started(session_id(), dane.get("nr"))  # obserwator rejestru: powiadomienia o zmianie stanu agenta
    start_add_links(int(dane["nr"]))
    text = A.agent_description(dane, False, z_zadaniem=True)
    if dane["stan"] not in A.WORKING_STATES:
        return text
    return f"{text}\nPraca idzie w tle; wynik: {tool_ref('result')}, dalsze zlecenie: {tool_ref('send')}."


def result_data(dane: dict, text: str) -> dict:
    """Wynik strukturalny `danaco_agent_result`, zgodny z RESULT_OUTPUT_SCHEMA."""
    path = os.path.join(A.agent_dir(dane["sesja"], dane["nr"]), "wynik.txt")
    return {"number": int(dane["nr"]), "state": STATE_NAMES.get(str(dane.get("stan")), "error"), "type": dane.get("typ") or "",
            "model": A.model_label(), "description": dane.get("opis") or "", "duration": A.duration(dane),
            "costUsd": float(dane.get("koszt_laczny_usd") or 0.0), "resultPath": path if os.path.isfile(path) else None,
            "message": text}


RESULT_STEP_MAX = 60       # najwyżej tyle znaków ostatniego kroku w powiadomieniu postępu
RESULT_REFRESH_S = 2.0     # najrzadszy odstęp odczytu wpisu rejestru przez opis postępu
WAIT_MAX_S = 3             # reguła 3 s: AgentResult i AgentList nie trzymają wywołania dłużej


def result_clock(text: str) -> str:
    """Czas pracy agenta jako `hh:mm:ss` (z `M:SS` albo `H:MM:SS` obserwatora); `-` bez czasu początku."""
    parts = text.split(":")
    if len(parts) not in (2, 3) or not all(p.isdigit() for p in parts):
        return "-"
    hours, minutes, seconds = ([0] if len(parts) == 2 else []) + [int(p) for p in parts]
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def result_progress_message(session: str, number: int):
    """Funkcja opisu postępu oczekiwania `wait_s`: `agent <n> (<typ>) · <stan> · <hh:mm:ss> · ostatni krok: <…>`.

    Wpis rejestru sesji jest czytany nie częściej niż co RESULT_REFRESH_S; bez wpisu opis pochodzi z `agent.json` agenta."""
    cache: dict = {"at": None, "row": None}

    def row() -> dict:
        now = time.monotonic()
        if cache["at"] is None or now - cache["at"] >= RESULT_REFRESH_S:
            entry = W.entry_for(session, number)
            if entry is None:
                try:
                    dane = A.load(session, number)
                    entry = {"number": number, "state": STATE_NAMES.get(str(dane.get("stan")), "error"), "type": dane.get("typ"),
                             "last_step": dane.get("ostatni_krok"), "clock": A.duration(dane)}
                except A.AgentError:
                    entry = {"number": number}
            cache["at"], cache["row"] = now, entry
        return cache["row"]

    def message() -> str:
        entry = row()
        clock = result_clock(str(entry["clock"]) if "clock" in entry else W.elapsed(entry))
        step = A.truncate(entry.get("last_step"), RESULT_STEP_MAX) or "-"
        return f"agent {number} ({entry.get('type') or '-'}) · {entry.get('state') or '-'} · {clock} · ostatni krok: {step}"

    return message


def result_add_links(dane: dict) -> None:
    """Odnośniki `resource_link` wyniku: pełny `wynik.txt` (gdy plik istnieje), status agenta, a przy błędzie katalog agenta."""
    number = int(dane["nr"])
    directory = A.agent_dir(dane["sesja"], number)
    if os.path.isfile(os.path.join(directory, W.RESULT_FILE)):
        core.add_call_link(W.RESULT_URI.format(number=number), "pełny wynik.txt", "text/plain", f"agent-{number}-result")
    core.add_call_link(W.STATUS_URI.format(number=number), f"stan agenta {number}", "text/markdown", f"agent-{number}-status")
    if STATE_NAMES.get(str(dane.get("stan"))) == "error":
        core.add_call_link(pathlib.Path(directory).as_uri(), "katalog agenta: dzienniki", "inode/directory", f"agent-{number}-dir")


def tool_result(arg: dict) -> tuple[str, dict]:
    number = agent_number(arg)
    wait_s = min(number_argument(arg, "wait_s", 0, 0, 1800), WAIT_MAX_S)
    full = boolean_argument(arg, "full", False)
    if wait_s > 0:
        A.load(session_id(), number)  # nieznany agent: błąd przed startem tickera, więc bez powiadomień postępu
        with mcp_notify.ticker(result_progress_message(session_id(), number), total=wait_s):
            dane = A.result(session_id(), number, wait_s)
    else:
        dane = A.result(session_id(), number, wait_s)
    text = A.agent_description(dane, True, full is True)
    result_add_links(dane)
    return text, result_data(dane, text)


def send_add_links(number: int, resumed: bool) -> None:
    """Odnośniki wyniku `danaco_agent_send`: stan agenta, a przy wznowieniu także poprzedni wynik (gdy plik istnieje)."""
    core.add_call_link(W.STATUS_URI.format(number=number), "stan agenta", "text/markdown", f"agent {number} — stan")
    if resumed and os.path.isfile(W.result_path(session_id(), number)):
        core.add_call_link(W.RESULT_URI.format(number=number), "poprzedni wynik agenta", "text/plain", f"agent {number} — wynik")


def tool_send(arg: dict) -> str:
    number = agent_number(arg)
    text = text_argument(arg, "text", required=True, high=50000)
    dane = A.message(session_id(), number, text, "agent główny")
    resumed = dane.pop("_wznowiony", False)
    W.ensure_started(session_id(), number)  # obserwator działa także po wznowieniu agenta
    send_add_links(number, bool(resumed))
    return (A.agent_description(dane, False, wiadomosc=text) + "\n"
            + ("Wznowiono zakończonego agenta (--resume) z tą wiadomością." if resumed
               else "Wiadomość trafi do działającego agenta przy jego najbliższym kroku."))


def stop_links(session: str, number: int) -> None:
    """Odnośniki wyniku `danaco_agent_stop`: stan agenta oraz wynik częściowy, gdy plik `wynik.txt` istnieje."""
    core.add_call_link(W.STATUS_URI.format(number=number), f"Stan agenta #{number}", "text/markdown", f"agent-{number}-status")
    if os.path.isfile(W.result_path(session, number)):
        core.add_call_link(W.RESULT_URI.format(number=number), f"Wynik częściowy agenta #{number}", "text/plain", f"agent-{number}-result")


def tool_stop(arg: dict) -> str:
    session, number = session_id(), agent_number(arg)
    text = A.agent_description(A.zatrzymaj(session, number), False)
    stop_links(session, number)
    return text


def list_wait_message(session: str, begin: float) -> str:
    """Opis postępu czekania `danaco_agent_list`: liczba pracujących agentów i czas od początku czekania (`G:MM:SS`)."""
    working = sum(1 for a in A.session_agents(session) if a.get("stan") in A.WORKING_STATES)
    seconds = int(max(time.monotonic() - begin, 0))
    return f"czekam na zmianę stanu · {working} pracuje · {seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def list_wait(session: str, wait_s: int) -> None:
    """Czeka do `wait_s` s na zmianę stanu dowolnego agenta sesji (postęp: `mcp_notify.ticker`); bez agentów wraca od razu."""
    if wait_s <= 0 or not A.session_agents(session):
        return
    begin = time.monotonic()
    with mcp_notify.ticker(lambda: list_wait_message(session, begin), total=wait_s):
        A.list_wait_for_change(session, wait_s)


def list_links(agents: list[dict]) -> None:
    """Odnośniki wyniku: wykaz agentów (`danaco://agents`) i stan każdego agenta z wykazu (`danaco://agent/<n>/status`)."""
    core.add_call_link(W.AGENTS_URI, "wykaz agentów", "text/markdown", "wykaz agentów")
    for a in agents:
        core.add_call_link(W.STATUS_URI.format(number=a["nr"]), f"stan agenta #{a['nr']}", "text/markdown", f"agent {a['nr']} — stan")


def list_selected(state: str) -> list[dict]:
    """Agenci sesji w stanie wg filtru `state`."""
    allowed = LIST_FILTERS[state]
    return [a for a in A.session_agents(session_id()) if allowed is None or a.get("stan") in allowed]


def tool_list(arg: dict) -> str:
    state = choice_argument(arg, "state", tuple(LIST_FILTERS), "all")
    wait_s = min(number_argument(arg, "wait_s", 0, 0, 600), WAIT_MAX_S)
    list_wait(session_id(), wait_s)
    agents = list_selected(state)
    list_links(agents)
    return list_render(state, agents)


def list_render(state: str, agents: list[dict]) -> str:
    """Wykaz `agents` (już przefiltrowanych wg `state`) w układzie wyniku `danaco_agent_list`; bez czekania i bez odnośników."""
    if not agents:
        return (f"Agenci tej sesji w stanie {state}: brak." if state != "all"
                else f"Agenci tej sesji: brak. Agenta uruchamia {tool_ref('start')}.")
    lines = [f"Agenci tej sesji ({len(agents)}, filtr {state}); wynik agenta: {tool_ref('result')}."]
    for a in agents:
        path = os.path.join(A.agent_dir(a["sesja"], a["nr"]), "wynik.txt")
        lines.append(f"- #{a['nr']} {STATE_NAMES.get(str(a.get('stan')), a.get('stan'))}: {A.D.shorten(a.get('opis') or a.get('zadanie'), 120)}"
                     f" | typ {a.get('typ') or '-'} | model {A.model_label()} | czas {A.duration(a)}"
                     f" | koszt {float(a.get('koszt_laczny_usd') or 0.0):.2f} USD"
                     + (f" | wynik: {path}" if os.path.isfile(path) else ""))
    return "\n".join(lines)


START_TEXT = """Uruchamia agenta w tle jako osobny proces Danaco Code CLI na koncie tej sesji; agent nie widzi rozmowy; zwraca numer agenta.

# Instrukcje
- task musi być samowystarczalne: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik.
- Narzędzie obsługuje pracę niezależną, równoległą albo długą, której wynik nie jest potrzebny w bieżącym kroku.
- Wynik zawiera numer agenta, typ, model, katalog roboczy i zakres zapisu. Po zakończeniu tury przychodzi zdarzenie systemowe „[danaco-agent] #N”; wynik zwraca {result}.
- Typy: ogolny (odczyt, zmiany, powłoka), rozpoznanie (odczyt bez zmian), wykonawca (wydzielona część zadania do końca), weryfikator (sprawdzenie wyniku bez zmian), orkiestrator (prowadzi we własnej sesji podagentów i przepływy pracy); pozostała wartość enum tworzy plan bez zmian plików.
- `role` ustawia wartości domyślne roli; `write_scope` to jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów; `worktree` daje osobne drzewo git na osobnej gałęzi.

NIE należy używać do krótkiego odczytu ani jednego polecenia; służą do tego `danaco_read` i `danaco_shell`. NIE należy używać do pracy wymagającej kontekstu rozmowy. Agent główny prowadzi najwyżej 100 jednocześnie pracujących podagentów, podagent najwyżej 10 własnych, a podagent podagenta nie uruchamia kolejnych; na serwerze pracuje łącznie najwyżej 1000 agentów w tle.

Przykład: task „Sprawdź testy w /ścieżka/projekt; nie zmieniaj plików; wynik zapisz w /ścieżka/raport.md”, type „rozpoznanie”."""

RESULT_TEXT = """Zwraca stan i wynik agenta w tle tej sesji; wynik jest skrócony do 40 wierszy i 4000 znaków, pełny leży w pliku.

# Instrukcje
- Należy użyć po zdarzeniu „[danaco-agent] #N” albo przed decyzją zależną od wyniku agenta.
- `wait_s` czeka do końca bieżącej tury agenta, najwyżej 3 s (większa wartość jest skracana do 3 s).
- `full` równe true zwraca wynik do granicy wyniku narzędzia; całość leży w pliku z pola `resultPath`.

NIE należy odpytywać cyklicznie; zdarzenie o końcu tury przychodzi samo. NIE należy używać do wykazu agentów; służy do tego {list}.

Przykłady: number 3; number 3, wait_s 3."""

SEND_TEXT = """Przesyła wiadomość agentowi w tle tej sesji: działający dostaje ją przy najbliższym kroku, zakończony zostaje wznowiony.

# Instrukcje
- Należy użyć do decyzji, o którą agent prosi, korekty zadania albo kolejnego etapu tej samej pracy.
- Wznowienie zakończonego agenta działa w tej samej sesji Code CLI (`--resume`) i zachowuje jego kontekst.
- Wynik zawiera stan agenta i informację, czy wiadomość czeka na krok, czy wznowiła agenta.

NIE należy używać do nowej, niezależnej pracy; służy do tego {start}.

Przykład: number 3, text „Zastosuj wariant B i zakończ raportem.”"""

STOP_TEXT = """Zatrzymuje agenta w tle tej sesji: kończy proces agenta i zachowuje sesję do wznowienia.

# Instrukcje
- Należy użyć, gdy praca agenta jest zbędna, wykracza poza zadanie albo przekracza budżet.
- Zatrzymanego agenta wznawia {send}; ponowne zatrzymanie zwraca ten sam stan.

NIE należy zatrzymywać agenta, aby odczytać wynik; służy do tego {result}.

Przykład: number 3."""

LIST_TEXT = """Zwraca wykaz agentów w tle uruchomionych przez tę sesję: numer, stan, cel, typ, model, czas, koszt i plik wyniku.

# Instrukcje
- Należy użyć po wznowieniu sesji, przed uruchomieniem kolejnego agenta (zakresy zapisu) albo gdy numer agenta jest nieznany.
- `state` filtruje wykaz: all, working, finished (gotowy albo zakończony), failed albo stopped.

NIE należy używać do wyniku jednego agenta; służy do tego {result}.

Przykłady: bez argumentów; state „working”."""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
NUMBER = {"type": "integer", "minimum": 1, "description": "Numer agenta w tej sesji z wyniku uruchomienia albo wykazu. Domyślnie brak (wymagany).",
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
                     "description": "Pełne zadanie: cel, zakres, zakazy, ścieżki bezwzględne i oczekiwany wynik."
                                    "Domyślnie brak (wymagany)."},
            "description": {"type": "string", "maxLength": 120,
                            "description": "Krótki opis celu do wykazu agentów. Domyślnie początek task."},
            "type": {"type": "string", "enum": sorted(config["miejsca"]),
                     "description": "Typ agenta i jego uprawnienia. Domyślnie typ z roli, bez roli typ domyślny konta."},
            "notify": {"type": "string", "enum": list(W.NOTIFY_VALUES),
                       "description": "Powiadomienie dziennika do klienta po zmianie stanu agenta: finish (zakończenie, błąd, zatrzymanie), "
                                      "error (tylko błąd) albo none. Domyślnie wartość DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY (finish)."},
            "role": {"type": "string", "enum": ["researcher", "executor", "controller", "debugger"],
                     "description": "Rola ustawiająca wartości domyślne pozostałych pól. Domyślnie brak roli."},
            "model": {"type": "string", "maxLength": 200,
                      "description": "Model agenta: nazwa krótka albo pełny identyfikator z listy konta "
                                     f"({', '.join(models) or 'lista konta'}). Domyślnie model roli, konta albo typu.",
                      **({"examples": models[:1]} if models else {})},
            "effort": {"type": "string", "enum": list(A.EFFORTY),
                       "description": "Wysiłek modelu: low, medium, high, xhigh albo max. Domyślnie wartość z roli albo konta."},
            "directory": {"type": "string", "maxLength": 4096,
                          "description": "Katalog roboczy agenta jako ścieżka bezwzględna. Domyślnie katalog roboczy tej sesji."},
            "max_turns": {"type": "integer", "minimum": 0, "maximum": A.MAX_TURNS, "default": 0,
                          "description": "Limit tur agenta. Domyślnie 0 (wartość z roli, bez roli brak limitu)."},
            "budget_usd": {"type": "number", "minimum": 0, "maximum": A.MAX_BUDGET_USD, "default": 0,
                           "description": "Budżet w USD łącznie ze wznowieniami; po przekroczeniu agent zostaje zatrzymany. "
                                          "Domyślnie 0 (wartość z roli)."},
            "write_scope": {"type": "array", "maxItems": A.MAX_SCOPE_DIRS, "items": {"type": "string", "minLength": 1},
                            "description": "Jedyne katalogi zapisu agenta, rozłączne z zakresami pracujących agentów. "
                                           "Domyślnie zakres z roli albo konta."},
            "worktree": {"type": "boolean",
                         "description": "Przydziela agentowi własny git worktree na osobnej gałęzi. Domyślnie wartość z roli "
                                        "(executor i debugger: true)."}}, ["task"]),
            {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": True}, None),
        TOOL_NAMES["result"]: (tool_result, "Wynik agenta w tle", RESULT_TEXT.format(**refs), schema({
            "number": NUMBER,
            "wait_s": {"type": "integer", "minimum": 0, "maximum": 3, "default": 0,
                       "description": "Najdłuższy czas oczekiwania na koniec bieżącej tury agenta (s), najwyżej 3. Domyślnie 0."},
            "full": {"type": "boolean", "default": False,
                     "description": "Zwraca wynik do granicy wyniku narzędzia zamiast skróconego. Domyślnie false."}},
            ["number"]), READ_ONLY, RESULT_OUTPUT_SCHEMA),
        TOOL_NAMES["send"]: (tool_send, "Wiadomość do agenta w tle", SEND_TEXT.format(**refs), schema({
            "number": NUMBER,
            "text": {"type": "string", "minLength": 1, "maxLength": 50000,
                     "description": "Treść wiadomości dla agenta. Domyślnie brak (wymagany)."}},
            ["number", "text"]), {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False,
                                  "openWorldHint": False}, None),
        TOOL_NAMES["stop"]: (tool_stop, "Zatrzymanie agenta w tle", STOP_TEXT.format(**refs), schema({"number": NUMBER}, ["number"]),
                             {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True, "openWorldHint": False},
                             None),
        TOOL_NAMES["list"]: (tool_list, "Wykaz agentów w tle", LIST_TEXT.format(**refs), schema({
            "state": {"type": "string", "enum": list(LIST_FILTERS), "default": "all",
                      "description": "Filtr stanu agentów: all, working, finished, failed (obejmuje stan error) albo stopped. Domyślnie all."},
            "wait_s": {"type": "integer", "minimum": 0, "maximum": 3, "default": 0,
                       "description": "Najdłuższy czas oczekiwania na zmianę stanu dowolnego agenta tej sesji (s), najwyżej 3; wykaz "
                                      "wraca po zmianie albo po upływie czasu, a 0 zwraca go od razu. Domyślnie 0."}}), READ_ONLY, None),
    }


def gate(name: str) -> str | None:
    """Plik konta sesji (DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_FILTER_ENABLED): narzędzia dozwolone agentowi głównemu.
    Lista `tools/list` zostaje pełna; odmowa zapada przy wywołaniu."""
    allowed = A.main_agent_tools()
    if allowed is not None and name not in allowed:
        return (f"Błąd: narzędzie {name} jest wyłączone dla agenta głównego w pliku konta Danaco Official "
                f"(DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED: {', '.join(allowed)}). Nie należy szukać obejścia.")
    return None


SERVER = core.Server("danaco-agents-mcp", VERSION, tool_definitions,
                     lambda: INSTRUCTIONS.format(**{key: tool_ref(key) for key in TOOL_NAMES}), names=list(TOOL_NAMES.values()),
                     gate=gate, known_errors=(A.AgentError,))


#: Zasoby agentów: stan i wynik agenta sesji oraz wykaz jak `danaco_agent_list {}`; rejestrowane przed `initialize`.
W.register_resources(lambda: list_render("all", list_selected("all")))


def tools_list() -> list[dict]:
    """Odpowiedź `tools/list`: narzędzia z tytułem, opisem, schematami i adnotacjami."""
    return SERVER.tools_list()


def main():
    SERVER.serve()


if __name__ == "__main__":
    main()
