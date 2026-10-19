#!/usr/bin/env python3
"""Serwer MCP (stdio) `danaco-agents`: podagenci Danaco Official jako osobne procesy Code CLI (F2.1, decyzje D4, D5, D15).

Narzędzia: `agent_uruchom`, `agent_wynik`, `agent_wiadomosc`, `agent_zatrzymaj`. Cała logika jest w `background_agents.py`
(ten sam moduł obsługuje proces w tle i polecenia `/agent-lista`, `/agent-podglad`, `/agent-napisz` w hooku). Sesję zlecającą
serwer rozpoznaje po `CLAUDE_CODE_SESSION_ID` (ta sama wartość trafia do hooków jako `session_id`); bez niej używa pid procesu
nadrzędnego. Odpowiedź na `tools/list` nie wymaga żadnej zmiennej środowiska (składanie miejsc pyta serwer o listę narzędzi).
"""

import json
import os
import sys
import threading

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import background_agents as A  # noqa: E402

VERSION = "1.0"
OUTPUT_LOCK = threading.Lock()
TOOL_THREADS: list[threading.Thread] = []

INSTRUCTIONS = (
    "Narzędzia uruchamiają podagentów jako osobne procesy Code CLI na koncie tej sesji, na koncie modelu z największym zapasem "
    "(innym niż konto sesji). Podagent nie widzi rozmowy: w zadaniu podaj pełny zakres, zakazy i oczekiwany wynik. Praca idzie w "
    "tle; gdy podagent zakończy turę, zawiedzie albo poprosi o decyzję, bezczynna sesja zostanie wybudzona zdarzeniem systemowym „[danaco-agent] #N … — odbierz agent_wynik N” (w trakcie tury przyjdzie ono przy najbliższym narzędziu); to nie jest wiadomość Danaco Official. Wynik odbierzesz przez agent_wynik, decyzję prześlesz przez agent_wiadomosc. Danaco "
    "Official widzi podagentów poleceniem /agent-lista, ich przebieg poleceniem /agent-podglad i może do nich pisać "
    "(/agent-napisz). Podagent nie uruchamia kolejnych agentów."
)


def sesja() -> str:
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or f"proces-{os.getppid()}"


def schema(properties: dict, required: list | None = None) -> dict:
    return {"type": "object", "properties": properties, "required": required or [], "additionalProperties": False}


NR = {"type": "integer", "description": "Numer podagenta w tej sesji (z odpowiedzi agent_uruchom albo z /agent-lista)"}


def tool_uruchom(arg: dict) -> str:
    # Typ pusty: z roli (roles.json), bez roli `ogolny` (background_agents.uruchom).
    typ = str(arg.get("typ") or "")
    dane = A.uruchom(sesja(), typ, str(arg.get("zadanie") or ""), str(arg.get("opis") or ""), str(arg.get("model") or ""),
                     str(arg.get("katalog") or ""), role=str(arg.get("role") or ""), effort=str(arg.get("effort") or ""),
                     max_turns=arg.get("max_turns") or 0, budget_usd=arg.get("budget_usd") or 0,
                     write_scope=arg.get("write_scope"), worktree=arg.get("worktree") if isinstance(arg.get("worktree"), bool) else None)
    if dane["stan"] not in A.STANY_PRACY:
        return A.opis_agenta(dane, False, z_zadaniem=True)
    return A.opis_agenta(dane, False, z_zadaniem=True) + "\nPraca idzie w tle; wynik: agent_wynik, dalsze zlecenie: agent_wiadomosc."


def tool_wynik(arg: dict) -> str:
    return A.opis_agenta(A.wynik(sesja(), int(arg["nr"]), min(float(arg.get("czekaj_s") or 0), 1800)), True,
                         arg.get("pelny") is True)


def tool_wiadomosc(arg: dict) -> str:
    tekst = str(arg.get("tekst") or "")
    dane = A.wiadomosc(sesja(), int(arg["nr"]), tekst, "agent główny")
    wznowiony = dane.pop("_wznowiony", False)
    return (A.opis_agenta(dane, False, wiadomosc=tekst) + "\n"
            + ("Wznowiono zakończonego podagenta (--resume) z tą wiadomością." if wznowiony
               else "Wiadomość trafi do działającego podagenta przy jego najbliższym kroku."))


def tool_zatrzymaj(arg: dict) -> str:
    return A.opis_agenta(A.zatrzymaj(sesja(), int(arg["nr"])), False)


TOOLS = {
    "agent_uruchom": (tool_uruchom,
                      "Uruchamia podagenta jako osobny proces Code CLI w tle (konto systemowe tej sesji, konto modelu z największym zapasem, "
                      "inne niż konta sesji). Typy: ogolny (odczyt, zmiany, powłoka), rozpoznanie (czytanie kodu i serwera bez zmian), "
                      "wykonawca (wykonanie wydzielonej części zadania do końca), planowanie (plan bez zmian), weryfikator (sprawdzenie "
                      "wyniku prawdziwą drogą, bez zmian), orkiestrator (agent-pośrednik, który we własnej sesji prowadzi całą orkiestrację: pomocnicy narzędziem Agent i przepływy pracy Workflow; używaj go, gdy Danaco Official zleca orkiestrację albo workflow). Podagent nie widzi rozmowy — zadanie ma być samowystarczalne. Zwraca numer; "
                      "wynik odbierasz przez agent_wynik, a po zakończeniu dostajesz powiadomienie. Zespół (/zespol): role badacz, "
                      "wykonawca, kontroler, debuger z roles.json (typ, model, effort, limit tur, budżet); write_scope to jedyne katalogi "
                      "zapisu agenta (nakładanie na zakres pracującego agenta = odmowa), worktree daje własne drzewo git na osobnej gałęzi.",
                      schema({"typ": {"type": "string", "enum": sorted(A.konfiguracja()["miejsca"]),
                                      "description": "Typ podagenta (domyślnie z roli, bez roli ogolny)"},
                              "zadanie": {"type": "string", "description": "Pełne zadanie: zakres, zakazy, oczekiwany wynik, ścieżki"},
                              "opis": {"type": "string", "description": "Krótki opis do listy (domyślnie początek zadania)"},
                              "model": {"type": "string", "description": "sonnet-5-5 (domyślny), opus-5-5 albo opus-4-8 (także pełny identyfikator)"},
                              "katalog": {"type": "string", "description": "Katalog roboczy podagenta (domyślnie katalog tej sesji)"},
                              "role": {"type": "string", "enum": ["researcher", "executor", "controller", "debugger",
                                                                  "badacz", "wykonawca", "kontroler", "debuger"],
                                       "description": "Rola w zespole: wartości domyślne typu, modelu, effortu, tur, budżetu i zakresu z roles.json"},
                              "effort": {"type": "string", "enum": list(A.EFFORTY), "description": "Wysiłek modelu (domyślnie z roli albo miejsca)"},
                              "max_turns": {"type": "integer", "minimum": 0, "maximum": A.MAKS_TUR,
                                            "description": "Limit tur jednego uruchomienia (0 = z roli albo bez limitu)"},
                              "budget_usd": {"type": "number", "minimum": 0, "maximum": A.MAKS_BUDZETU_USD,
                                             "description": "Budżet USD łącznie ze wznowieniami; po przekroczeniu agent zatrzymany (0 = z roli)"},
                              "write_scope": {"type": "array", "items": {"type": "string"}, "maxItems": A.MAKS_KATALOGOW_ZAKRESU,
                                              "description": "Katalogi, w których agent może zapisywać (poza nimi hook odmawia); rozłączne z innymi agentami"},
                              "worktree": {"type": "boolean",
                                           "description": "Własny git worktree w $TMPDIR na osobnej gałęzi (wykonawca domyślnie tak); scala koordynator"}},
                             ["zadanie"])),
    "agent_wynik": (tool_wynik,
                    "Stan i wynik podagenta, skrócony do 40 wierszy / 4000 znaków, ze ścieżką pliku z pełnym wynikiem (pelny=true zwraca całość). "
                    "Z czekaj_s czeka do tylu sekund (maks. 1800) na koniec bieżącej tury; bez niej odpowiada od razu.",
                    schema({"nr": NR, "czekaj_s": {"type": "integer", "description": "Ile sekund czekać na wynik (domyślnie 0)"},
                            "pelny": {"type": "boolean", "description": "Zwróć cały wynik (domyślnie skrócony, pełny w pliku)"}}, ["nr"])),
    "agent_wiadomosc": (tool_wiadomosc,
                        "Wiadomość do podagenta: do działającego trafia przy jego najbliższym kroku, zakończonego wznawia (--resume tej samej "
                        "sesji, na koncie modelu z największym zapasem).",
                        schema({"nr": NR, "tekst": {"type": "string", "description": "Treść wiadomości"}}, ["nr", "tekst"])),
    "agent_zatrzymaj": (tool_zatrzymaj, "Zatrzymuje podagenta (kończy jego proces; sesję można wznowić agent_wiadomosc).",
                        schema({"nr": NR}, ["nr"])),
}


def respond(id_, result=None, error=None):
    message = {"jsonrpc": "2.0", "id": id_}
    if error:
        message["error"] = error
    else:
        message["result"] = result
    with OUTPUT_LOCK:
        sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def call_tool(id_, name: str, arg: dict):
    # Plik konta sesji (DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_FILTER_ENABLED): narzędzia dozwolone agentowi głównemu.
    # Lista `tools/list` zostaje pełna (składanie miejsc pyta o nią bez środowiska sesji); odmowa zapada przy wywołaniu.
    dozwolone = A.narzedzia_agenta_glownego()
    if dozwolone is not None and name not in dozwolone:
        respond(id_, {"content": [{"type": "text", "text": (
            f"Błąd: narzędzie {name} jest wyłączone dla agenta głównego w pliku konta Danaco Official "
            f"(DCC_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED: {', '.join(dozwolone)}). Nie szukaj obejścia.")}], "isError": True})
        return
    try:
        respond(id_, {"content": [{"type": "text", "text": TOOLS[name][0](arg)}], "isError": False})
    except A.BladAgenta as error:
        respond(id_, {"content": [{"type": "text", "text": f"Błąd: {error}"}], "isError": True})
    except (KeyError, ValueError, TypeError) as error:
        respond(id_, {"content": [{"type": "text", "text": f"Błąd argumentów: {error.__class__.__name__}: {error}"}], "isError": True})
    except Exception as error:  # błąd narzędzia wraca do modelu, serwer działa dalej
        respond(id_, {"content": [{"type": "text", "text": f"Błąd: {error.__class__.__name__}: {error}"}], "isError": True})


def handle(message: dict):
    method, id_ = message.get("method"), message.get("id")
    if id_ is None:
        return
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion") or "2025-06-18"
        respond(id_, {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "danaco-agents", "version": VERSION}, "instructions": INSTRUCTIONS})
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
        watek = threading.Thread(target=call_tool, args=(id_, name, params.get("arguments") or {}), daemon=True)
        TOOL_THREADS[:] = [t for t in TOOL_THREADS if t.is_alive()]
        TOOL_THREADS.append(watek)
        watek.start()
    else:
        respond(id_, error={"code": -32601, "message": f"Nieobsługiwana metoda: {method}"})


def main():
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
    for watek in list(TOOL_THREADS):
        watek.join()


if __name__ == "__main__":
    main()
