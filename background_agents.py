"""Agenci w tle Danaco Official (F2.1): podagenci jako osobne procesy Code CLI zamiast wbudowanego narzędzia `Agent`.

Moduł jest wspólny dla trzech użytkowników:
- serwera MCP `danaco-agents` (`danaco-agents.py`): narzędzia `agent_run`, `agent_result`, `agent_message`, `agent_stop`;
- procesu w tle `python3 background_agents.py runner <katalog agenta>`: uruchamia Danaco Code CLI profilu podagenta przez bramę API
  (brama wybiera konto modelu z puli), przekazuje wiadomości i zapisuje przebieg;
- hooka trybów pracy (`work-mode/scripts/event_handler.py`): polecenia `/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz`
  i powiadomienie agenta głównego o zakończonej pracy podagenta (`powiadomienia`).

Konto systemowe procesu podagenta to konto sesji, która go zleciła (proces potomny serwera MCP); do F3.1b jest to `admin`
albo `danaco-agent` (dawniej `agent`; profile podagentów zachowują przyrostek `agent` z `przyrostki_miejsc`). Profil podagenta wybiera typ i konto z `hooks/work-mode/agents.json`.

Stan leży w `/<serwer>/danaco-cache/accounts/<konto>/agenci-w-tle/<sesja>/<nr>/` (0700, jedyny pisarz `agent.json` to proces w tle):
  agent.json     stan, konto modelu, identyfikator sesji Code CLI, ostatni krok, wynik
  przebieg.jsonl surowy strumień stream-json procesu (źródło `/zespol-agenci-podglad`)
  skrzynka/      wiadomości do agenta (`NNNN.json`; odebrane dostają przyrostek `.odebrane`)
  zatrzymaj      znacznik zatrzymania; powiadomiono — znacznik, że agent główny dostał wiadomość o zakończeniu
  prosby/        prośby podagenta do agenta głównego (`NNNN.json`; dostarczone dostają przyrostek `.dostarczone`)
Rejestr wszystkich agentów serwera (pułap łączny, podgląd dla aplikacji desktop): `agent_registry.py`.
W katalogu sesji: `.czuwanie` (blokada jedynego czuwania sesji) i `.ostatnie-wybudzenie` (czas ostatniego wybudzenia).
Dziennik uruchomień (bez tokenów): `/<serwer>/danaco-cache/accounts/<konto>/agenci-w-tle/dziennik.jsonl`.
"""

from __future__ import annotations

import fcntl
import json
import os
import pwd
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import uuid
from datetime import datetime, timezone

KORZEN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SKRYPTY_HOOKA = os.path.join(KORZEN, "danaco-server-config", "hooks", "work-mode", "scripts")
PLIK_KONFIGURACJI = os.path.join(KORZEN, "danaco-server-config", "hooks", "work-mode", "agents.json")
#: Role zespołu (`/zespol`, PA §A4.13): model, effort, limit tur, budżet i zakres zapisu per rola.
PLIK_ROL = os.path.join(KORZEN, "danaco-server-config", "hooks", "work-mode", "roles.json")
sys.dont_write_bytecode = True
if SKRYPTY_HOOKA not in sys.path:
    sys.path.insert(0, SKRYPTY_HOOKA)
KATALOG_MODULU = os.path.dirname(os.path.realpath(__file__))
if KATALOG_MODULU not in sys.path:  # proces w tle startuje z `python3 -I`, które nie dodaje katalogu skryptu
    sys.path.insert(0, KATALOG_MODULU)

import account_variables as ZK  # noqa: E402  (zmienne Danaco plików kont: odczyt wartości, migawka dla agenta w tle)
import agent_display as D  # noqa: E402  (układ komunikatów: cel, zadanie, wiadomość, konto z limitem, liczniki)
import agent_registry as RG  # noqa: E402  (rejestr agentów wszystkich sesji: pułap łączny, dane podglądu dla aplikacji)
import gateway_runner as KM  # noqa: E402  (konta modelu: pomiar zapasu, tokeny, rotacja po błędzie)

#: Narzędzia serwera `danaco-agents` (wartości zmiennej DCC_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED).
SERVER_TOOLS = ("agent_run", "agent_result", "agent_message", "agent_stop")
STANY_KONCOWE = ("gotowy", "zakonczony", "blad", "zatrzymany")
STANY_PRACY = ("uruchamianie", "pracuje")
NAZWY_STANOW = {"uruchamianie": "uruchamianie", "pracuje": "pracuje", "gotowy": "gotowy (czeka na wiadomość)",
                "zakonczony": "zakończony", "blad": "błąd", "zatrzymany": "zatrzymany"}


class BladAgenta(Exception):
    """Błąd zrozumiały dla modelu i Danaco Official (wraca jako treść odpowiedzi narzędzia)."""


#: Zmienne Danaco agentów w tle i orkiestracji: wartości z pliku konfiguracji konta sesji (`danaco-users-config/<account>/environment.json`,
#: środowisko sesji dziedziczone przez ten serwer MCP), decyzja Danaco Official 19.10.2026. Każdy plik konta jest samodzielny: zmienna, której
#: w nim nie ma, ma wartość bezpieczną (agenci i orkiestracja wyłączeni, limity i modele z `agents.json`). Opisy: `docs/session-variables.md`.
ZMIENNA_URUCHAMIANIA = "DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED"
ZMIENNE_LIMITOW = {"limit_jednoczesnych": "DCC_BACKGROUND_AGENTS_RUNNING_LIMIT", "limit_naraz": "DCC_BACKGROUND_AGENTS_START_BURST_LIMIT"}
ZMIENNA_OKNA_NARAZ = "DCC_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS"
ZMIENNA_MODELI = "DCC_BACKGROUND_AGENTS_ALLOWED_MODELS"
ZMIENNA_MODELU_DOMYSLNEGO = "DCC_BACKGROUND_AGENTS_DEFAULT_MODEL"
ZMIENNA_ORKIESTRACJI = "DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_MODE"
ZMIENNA_NARZEDZI_ORKIESTRATORA = "DCC_WORKFLOW_ORCHESTRATOR_TOOLS"
ZMIENNA_LIMITU_POMOCNIKOW = "DCC_WORKFLOW_ORCHESTRATOR_HELPERS_LIMIT"
LIMIT_POMOCNIKOW_DOMYSLNY = 20
#: Zmienne Code CLI, którymi orkiestrator ogranicza liczbę pomocników i agentów przepływu pracy.
ZMIENNE_CODE_CLI_LIMITU_POMOCNIKOW = ("CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS", "CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS")


def zmienna_sesji(nazwa: str, domyslna):
    """Wartość zmiennej Danaco ze środowiska sesji: `1`/`0` dla przełącznika (bool), liczba, lista po przecinkach albo tekst; brak lub zły
    format = `domyslna`."""
    tekst = os.environ.get(nazwa)
    if tekst is None:
        return domyslna
    tekst = tekst.strip()
    if isinstance(domyslna, bool):
        return {"1": True, "0": False}.get(tekst, domyslna)
    if isinstance(domyslna, int):
        return int(tekst) if tekst.isdigit() and int(tekst) > 0 else domyslna
    if isinstance(domyslna, list):
        return [x.strip() for x in tekst.split(",") if x.strip()] or domyslna
    return tekst


def konfiguracja() -> dict:
    with open(PLIK_KONFIGURACJI, encoding="utf-8") as plik:
        dane = json.load(plik)
    for klucz, zmienna in ZMIENNE_LIMITOW.items():
        dane[klucz] = zmienna_sesji(zmienna, int(dane.get(klucz, 0) or 0))
    # Okno startów naraz (agents.json okno_naraz_s) z pliku konta: DCC_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS (1–3600).
    dane["okno_naraz_s"] = ZK.liczba(ZMIENNA_OKNA_NARAZ, int(dane.get("okno_naraz_s", 60) or 60), 1, 3600)
    dane["uruchamianie_wlaczone"] = zmienna_sesji(ZMIENNA_URUCHAMIANIA, False)
    dane["orkiestracja_wlaczona"] = zmienna_sesji(ZMIENNA_ORKIESTRACJI, False)
    dane["modele"] = zmienna_sesji(ZMIENNA_MODELI, list(dane.get("modele") or []))
    dane["model_domyslny_konta"] = zmienna_sesji(ZMIENNA_MODELU_DOMYSLNEGO, "")
    return dane


def srodowisko_orkiestratora() -> dict[str, str]:
    """Zmienne przekazywane procesowi orkiestratora z pliku konta sesji: narzędzia orkiestracji, limit pomocników, model pomocników,
    narzędzie Workflow oraz zasady pomocników i wiadomości orkiestratora (czyta je hook w procesie orkiestratora)."""
    limit = str(zmienna_sesji(ZMIENNA_LIMITU_POMOCNIKOW, LIMIT_POMOCNIKOW_DOMYSLNY))
    wynik = {z: limit for z in ZMIENNE_CODE_CLI_LIMITU_POMOCNIKOW}
    if os.environ.get(ZMIENNA_NARZEDZI_ORKIESTRATORA):
        wynik[ZMIENNA_NARZEDZI_ORKIESTRATORA] = os.environ[ZMIENNA_NARZEDZI_ORKIESTRATORA]
    if ZK.wlaczona(G_MODEL_POMOCNIKOW):
        wynik.update(CLAUDE_CODE_SUBAGENT_MODEL=ZK.tekst(Z_MODEL_POMOCNIKOW, ZK.MODELE, ZK.MODELE[0]), CLAUDE_CODE_SUBAGENT_MODEL_FORCE="1")
    przeplywy = ZK.tekst(G_PRZEPLYWY, ("1", "0"), "")
    if przeplywy:
        wynik["CLAUDE_CODE_DISABLE_WORKFLOWS"] = "0" if przeplywy == "1" else "1"
    wynik.update(ZK.migawka(ZK.DLA_ORKIESTRATORA))
    return wynik


# --- zmienne pliku konta: agent główny → agenci w tle (wykaz: danaco-code-cli-config/variables/code-cli-variables.json) ----------------
# Głowa grupy (pełna nazwa) równa 1 włącza grupę; członkowie (DCC_…) działają tylko przy włączonej głowie. Brak zmiennej w pliku
# konta = zachowanie sprzed indeksu. Czyta je ten serwer (środowisko sesji zlecającej); to, co działa w procesie w tle, trafia do
# `agent.json` przy uruchomieniu (proces w tle startuje bez środowiska sesji).
G_TYPY, Z_TYPY, Z_TYP_DOMYSLNY = ("DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_FILTER_ENABLED", "DCC_BACKGROUND_AGENT_TYPES_ALLOWED",
                                  "DCC_BACKGROUND_AGENT_DEFAULT_TYPE")
G_ROLE, Z_ROLE, Z_ROLA_WYMAGANA = ("DANACO_CODE_CLI_BACKGROUND_AGENT_ROLES_FILTER_ENABLED", "DCC_BACKGROUND_AGENT_ROLES_ALLOWED",
                                   "DCC_BACKGROUND_AGENT_ROLE_REQUIRED")
G_EFFORT, Z_EFFORT_MAKS, Z_EFFORT_DOMYSLNY = ("DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_EFFORT_MAX",
                                              "DCC_BACKGROUND_AGENT_EFFORT_DEFAULT")
G_TURY, Z_TURY_MAKS, Z_TURY_DOMYSLNE = ("DANACO_CODE_CLI_BACKGROUND_AGENT_TURNS_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_TURNS_MAX",
                                        "DCC_BACKGROUND_AGENT_TURNS_DEFAULT")
G_BUDZET, Z_BUDZET_MAKS, Z_BUDZET_DOMYSLNY, Z_BUDZET_WYMAGANY = (
    "DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_BUDGET_MAX_USD", "DCC_BACKGROUND_AGENT_BUDGET_DEFAULT_USD",
    "DCC_BACKGROUND_AGENT_BUDGET_REQUIRED")
G_KOSZT_SESJI, Z_KOSZT_SESJI = "DANACO_CODE_CLI_BACKGROUND_AGENTS_COST_LIMIT_ENABLED", "DCC_BACKGROUND_AGENTS_SESSION_COST_MAX_USD"
G_LACZNIE, Z_LACZNIE = "DANACO_CODE_CLI_BACKGROUND_AGENTS_TOTAL_LIMIT_ENABLED", "DCC_BACKGROUND_AGENTS_SESSION_TOTAL_MAX"
G_LIMITY_TYPOW = "DANACO_CODE_CLI_BACKGROUND_AGENT_TYPE_LIMITS_ENABLED"
Z_LIMITY_TYPOW = {"ogolny": "DCC_BACKGROUND_AGENT_GENERAL_RUNNING_MAX", "rozpoznanie": "DCC_BACKGROUND_AGENT_RESEARCH_RUNNING_MAX",
                  "wykonawca": "DCC_BACKGROUND_AGENT_EXECUTOR_RUNNING_MAX", "planowanie": "DCC_BACKGROUND_AGENT_PLANNING_RUNNING_MAX",
                  "weryfikator": "DCC_BACKGROUND_AGENT_VERIFIER_RUNNING_MAX", "orkiestrator": "DCC_BACKGROUND_AGENT_ORCHESTRATOR_RUNNING_MAX"}
G_ZADANIE, Z_ZADANIE_MIN, Z_ZADANIE_MAKS, Z_OPIS_WYMAGANY = (
    "DANACO_CODE_CLI_BACKGROUND_AGENT_TASK_SIZE_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_TASK_MIN_CHARS", "DCC_BACKGROUND_AGENT_TASK_MAX_CHARS",
    "DCC_BACKGROUND_AGENT_DESCRIPTION_REQUIRED")
G_ZAKRES, Z_ZAKRES_ZWOLNIONE, Z_ZAKRES_MAKS = ("DANACO_CODE_CLI_BACKGROUND_AGENT_WRITE_SCOPE_REQUIRED_ENABLED",
                                               "DCC_BACKGROUND_AGENT_WRITE_SCOPE_EXEMPT_TYPES", "DCC_BACKGROUND_AGENT_WRITE_SCOPE_MAX_PATHS")
G_WORKTREE, Z_WORKTREE_ZAKAZ, Z_WORKTREE_TYPY = ("DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_POLICY_ENABLED",
                                                 "DCC_BACKGROUND_AGENT_WORKTREE_FORBIDDEN", "DCC_BACKGROUND_AGENT_WORKTREE_FORCED_TYPES")
G_KATALOG = "DANACO_CODE_CLI_BACKGROUND_AGENT_WORKDIR_CONFINE_ENABLED"
G_CZAS, Z_CZAS, Z_BEZCZYNNOSC = ("DANACO_CODE_CLI_BACKGROUND_AGENT_RUNTIME_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_RUNTIME_SECONDS",
                                 "DCC_BACKGROUND_AGENT_IDLE_CLOSE_SECONDS")
G_WZNOWIENIA, Z_WZNOWIENIA, Z_WIADOMOSCI = ("DANACO_CODE_CLI_BACKGROUND_AGENT_RESUME_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_RESUME_MAX",
                                            "DCC_BACKGROUND_AGENT_MESSAGES_MAX")
G_KONTA, Z_KONTA, Z_KONTO_SESJI = ("DANACO_CODE_CLI_BACKGROUND_AGENT_MODEL_ACCOUNTS_FILTER_ENABLED", "DCC_BACKGROUND_AGENT_MODEL_ACCOUNTS_ALLOWED",
                                   "DCC_BACKGROUND_AGENT_SESSION_ACCOUNT_SHARED")
G_ZGODA, Z_ZGODA_TYPY = "DANACO_CODE_CLI_BACKGROUND_AGENT_CONSENT_REQUIRED_ENABLED", "DCC_BACKGROUND_AGENT_CONSENT_TYPES"
G_POWIADOMIENIA, Z_POWIADOMIENIE_ZNAKI, Z_WYBUDZENIA, Z_ODSTEP_WYBUDZEN = (
    "DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED", "DCC_BACKGROUND_AGENT_NOTIFICATION_MAX_CHARS", "DCC_BACKGROUND_AGENT_WAKEUP_ENABLED",
    "DCC_BACKGROUND_AGENT_WAKEUP_INTERVAL_SECONDS")
G_WYNIK, Z_WYNIK_WIERSZE, Z_WYNIK_ZNAKI, Z_WYNIK_PELNY = (
    "DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_SIZE_LIMIT_ENABLED", "DCC_BACKGROUND_AGENT_RESULT_MAX_LINES", "DCC_BACKGROUND_AGENT_RESULT_MAX_CHARS",
    "DCC_BACKGROUND_AGENT_RESULT_FULL_ALLOWED")
G_PODGLAD, Z_PODGLAD_KROKI, Z_PODGLAD_ZNAKI = ("DANACO_CODE_CLI_BACKGROUND_AGENT_PREVIEW_DETAIL_ENABLED", "DCC_BACKGROUND_AGENT_PREVIEW_STEPS",
                                               "DCC_BACKGROUND_AGENT_PREVIEW_STEP_CHARS")
G_MODEL_POMOCNIKOW, Z_MODEL_POMOCNIKOW = "DANACO_CODE_CLI_WORKFLOW_HELPERS_MODEL_FORCE_ENABLED", "DCC_WORKFLOW_HELPERS_MODEL"
G_PRZEPLYWY = "DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_WORKFLOWS_ENABLED"
G_BUDZET_ZESPOLU, Z_BUDZET_ZESPOLU = "DANACO_CODE_CLI_BACKGROUND_AGENTS_TEAM_BUDGET_ENABLED", "DCC_BACKGROUND_AGENTS_TEAM_BUDGET_USD"


def odmowa_konta(powod: str, zmienna: str) -> BladAgenta:
    return BladAgenta(f"Odmowa: {powod} (plik konta Danaco Official, {zmienna}). Nie ponawiaj i nie szukaj obejścia; "
                      "zmianę zasad zleca wyłącznie Danaco Official.")


def typ_domyslny_konta() -> str:
    """Rodzaj agenta, gdy zlecenie nie podaje typu ani roli (brak = `ogolny`)."""
    return ZK.tekst(Z_TYP_DOMYSLNY, ZK.TYPY_AGENTOW, "ogolny") if ZK.wlaczona(G_TYPY) else "ogolny"


def sprawdz_typ_i_role(typ: str, rola: str) -> None:
    dozwolone = ZK.czlonek_listy(G_TYPY, Z_TYPY, ZK.TYPY_AGENTOW)
    if dozwolone and typ not in dozwolone:
        raise odmowa_konta(f"rodzaj agenta {typ!r} niedozwolony; dozwolone: {', '.join(dozwolone)}", Z_TYPY)
    if not ZK.wlaczona(G_ROLE):
        return
    if not rola and ZK.przelacznik(Z_ROLA_WYMAGANA):
        raise odmowa_konta("agent w tle wymaga roli zespołu (parametr role)", Z_ROLA_WYMAGANA)
    role = ZK.lista(Z_ROLE, ZK.ROLE_AGENTOW)
    if rola and role and rola not in role:
        raise odmowa_konta(f"rola {rola!r} niedozwolona; dozwolone: {', '.join(role)}", Z_ROLE)


def effort_konta(effort: str) -> str:
    """Effort po zasadach konta: domyślny, gdy zlecenie go nie podaje; powyżej najwyższego = odmowa."""
    if not ZK.wlaczona(G_EFFORT):
        return effort
    effort = effort or ZK.tekst(Z_EFFORT_DOMYSLNY, ZK.EFFORTY, "")
    maks = ZK.tekst(Z_EFFORT_MAKS, ZK.EFFORTY, "")
    if effort and maks and effort in ZK.EFFORTY and ZK.EFFORTY.index(effort) > ZK.EFFORTY.index(maks):
        raise odmowa_konta(f"effort {effort!r} powyżej najwyższego dozwolonego {maks!r}", Z_EFFORT_MAKS)
    return effort


def tury_i_budzet_konta(max_turns: int, budget_usd: float) -> tuple[int, float]:
    """Limit tur i budżet po zasadach konta: wartości domyślne i najwyższe (zlecenie bez limitu dostaje limit najwyższy) oraz budżet
    obowiązkowy."""
    if ZK.wlaczona(G_TURY):
        max_turns = max_turns or ZK.liczba(Z_TURY_DOMYSLNE, 0, 1, MAKS_TUR)
        maks = ZK.liczba(Z_TURY_MAKS, 0, 1, MAKS_TUR)
        max_turns = max_turns or maks
        if maks and max_turns > maks:
            raise odmowa_konta(f"max_turns {max_turns} powyżej limitu {maks}", Z_TURY_MAKS)
    if ZK.wlaczona(G_BUDZET):
        budget_usd = budget_usd or float(ZK.liczba(Z_BUDZET_DOMYSLNY, 0, 1, int(MAKS_BUDZETU_USD)))
        maks = ZK.liczba(Z_BUDZET_MAKS, 0, 1, int(MAKS_BUDZETU_USD))
        budget_usd = budget_usd or float(maks)
        if maks and budget_usd > maks:
            raise odmowa_konta(f"budget_usd {budget_usd:g} USD powyżej limitu {maks} USD", Z_BUDZET_MAKS)
        if not budget_usd and ZK.przelacznik(Z_BUDZET_WYMAGANY):
            raise odmowa_konta("agent w tle wymaga budżetu (parametr budget_usd)", Z_BUDZET_WYMAGANY)
    return max_turns, budget_usd


def sprawdz_zlecenie_konta(typ: str, zadanie: str, opis: str, zakres: list[str], worktree: bool, zakres_roli: bool,
                           katalog_roboczy: str) -> None:
    """Zadanie (długość, opis), zakres zapisu (obowiązkowy, liczba ścieżek) i katalog roboczy (w katalogu sesji zlecającej)."""
    if ZK.wlaczona(G_ZADANIE):
        najmniej, najwiecej = ZK.liczba(Z_ZADANIE_MIN, 0, 1, 100000), ZK.liczba(Z_ZADANIE_MAKS, 0, 1, 1000000)
        if najmniej and len(zadanie) < najmniej:
            raise odmowa_konta(f"zadanie ma {len(zadanie)} znaków, najmniej {najmniej} (pełny zakres, zakazy i wynik)", Z_ZADANIE_MIN)
        if najwiecej and len(zadanie) > najwiecej:
            raise odmowa_konta(f"zadanie ma {len(zadanie)} znaków, najwyżej {najwiecej} (długą treść podaj w pliku)", Z_ZADANIE_MAKS)
        if not (opis or "").strip() and ZK.przelacznik(Z_OPIS_WYMAGANY):
            raise odmowa_konta("agent w tle wymaga krótkiego opisu celu (parametr description)", Z_OPIS_WYMAGANY)
    if ZK.wlaczona(G_ZAKRES):
        maks = ZK.liczba(Z_ZAKRES_MAKS, 0, 1, MAKS_KATALOGOW_ZAKRESU)
        if maks and len(zakres) > maks:
            raise odmowa_konta(f"write_scope ma {len(zakres)} ścieżek, najwyżej {maks}", Z_ZAKRES_MAKS)
        if typ not in ZK.lista(Z_ZAKRES_ZWOLNIONE, ZK.TYPY_AGENTOW) and not (zakres or worktree or zakres_roli):
            raise odmowa_konta(f"agent rodzaju {typ} wymaga zakresu zapisu (write_scope albo worktree)", G_ZAKRES)
    if ZK.wlaczona(G_KATALOG):
        katalog, sesji = os.path.realpath(katalog_roboczy), os.path.realpath(os.getcwd())
        if not (katalog == sesji or katalog.startswith(sesji.rstrip("/") + "/")):
            raise odmowa_konta(f"katalog roboczy {katalog} leży poza katalogiem sesji zlecającej {sesji}", G_KATALOG)


def worktree_konta(typ: str, worktree: bool) -> bool:
    """Worktree po zasadach konta: zakaz dla wszystkich albo obowiązek dla wskazanych rodzajów (zakaz ma pierwszeństwo)."""
    if not ZK.wlaczona(G_WORKTREE):
        return worktree
    if ZK.przelacznik(Z_WORKTREE_ZAKAZ):
        if worktree:
            raise odmowa_konta("własne drzewo robocze git (worktree) jest wyłączone", Z_WORKTREE_ZAKAZ)
        return False
    return worktree or typ in ZK.lista(Z_WORKTREE_TYPY, ZK.TYPY_AGENTOW)


def sprawdz_sesje_konta(typ: str, agenci: list[dict]) -> None:
    """Limity sesji z pliku konta (pod blokadą sesji): łączna liczba agentów, pracujący danego rodzaju, koszt łączny agentów."""
    laczny = ZK.liczba(Z_LACZNIE, 0, 1, 100000) if ZK.wlaczona(G_LACZNIE) else 0
    if laczny and len(agenci) >= laczny:
        raise odmowa_konta(f"ta sesja uruchomiła już {len(agenci)} agentów w tle (limit łączny {laczny})", Z_LACZNIE)
    if ZK.wlaczona(G_LIMITY_TYPOW) and typ in Z_LIMITY_TYPOW:
        limit = ZK.liczba(Z_LIMITY_TYPOW[typ], 0, 1, 1000)
        pracujacych = sum(1 for a in agenci if a.get("stan") in STANY_PRACY and a.get("typ") == typ)
        if limit and pracujacych >= limit:
            raise odmowa_konta(f"pracuje już {pracujacych} agentów rodzaju {typ} (limit {limit})", Z_LIMITY_TYPOW[typ])
    sprawdz_koszt_sesji(agenci)


def sprawdz_koszt_sesji(agenci: list[dict]) -> None:
    limit = ZK.liczba(Z_KOSZT_SESJI, 0, 1, 100000) if ZK.wlaczona(G_KOSZT_SESJI) else 0
    wydano = sum(koszt_agenta(a) for a in agenci)
    if limit and wydano >= limit:
        raise odmowa_konta(f"agenci w tle tej sesji wydali już {wydano:.2f} USD (limit sesji {limit} USD)", Z_KOSZT_SESJI)


def zgoda_wymagana(typ: str) -> bool:
    """Czy start agenta tego rodzaju wymaga zgody Danaco Official (`/zespol-zgoda-on N`) niezależnie od limitu startów naraz."""
    if not ZK.wlaczona(G_ZGODA):
        return False
    typy = ZK.lista(Z_ZGODA_TYPY, ZK.TYPY_AGENTOW)
    return not typy or typ in typy


def parametry_procesu_konta() -> dict:
    """Pola `agent.json` dla procesu w tle (startuje bez środowiska sesji): czas pracy, zamknięcie po bezczynności, konta modelu
    i migawka zmiennych działających w procesie agenta (`zmienne_konta`)."""
    wynik: dict = {"zmienne_konta": ZK.migawka(ZK.DLA_AGENTA_W_TLE)}
    if ZK.wlaczona(G_CZAS):
        wynik["czas_pracy_s"] = ZK.liczba(Z_CZAS, None, 60, 86400)
        wynik["zamkniecie_po_bezczynnosci_s"] = ZK.liczba(Z_BEZCZYNNOSC, None, 5, 3600)
    if ZK.wlaczona(G_KONTA):
        wynik["konta_modelu_dozwolone"] = list(ZK.lista(Z_KONTA, ZK.KONTA_MODELU))
        wynik["konto_sesji_wspolne"] = ZK.przelacznik(Z_KONTO_SESJI)
    return {k: v for k, v in wynik.items() if v not in (None, [])}


def sprawdz_wiadomosc_konta(dane: dict, katalog: str, wznowienie: bool) -> None:
    """Wiadomość agenta głównego do agenta w tle: limit wiadomości, limit wznowień i koszt sesji (Danaco Official bez limitów)."""
    if ZK.wlaczona(G_WZNOWIENIA):
        maks = ZK.liczba(Z_WIADOMOSCI, 0, 1, 10000)
        try:
            wyslane = len([n for n in os.listdir(os.path.join(katalog, "skrzynka")) if n.endswith((".json", ".odebrane"))]) - 1
        except OSError:
            wyslane = 0
        if maks and wyslane >= maks:
            raise odmowa_konta(f"agent #{dane.get('nr')} dostał już {wyslane} wiadomości (limit {maks})", Z_WIADOMOSCI)
        wznowien = ZK.liczba(Z_WZNOWIENIA, None, 0, 1000)
        if wznowienie and wznowien is not None and int(dane.get("wznowien") or 0) >= wznowien:
            raise odmowa_konta(f"agent #{dane.get('nr')} był już wznawiany {int(dane.get('wznowien') or 0)} razy (limit {wznowien})",
                               Z_WZNOWIENIA)
    if wznowienie:
        sprawdz_koszt_sesji(agenci_sesji(dane["sesja"]))


def limit_powiadomienia() -> int:
    return ZK.liczba(Z_POWIADOMIENIE_ZNAKI, POWIADOMIENIE_MAKS, 40, 2000) if ZK.wlaczona(G_POWIADOMIENIA, brak=True) else POWIADOMIENIE_MAKS


def wybudzenia_wlaczone() -> bool:
    """Czuwanie budzi bezczynną sesję główną (brak = tak); głowa powiadomień równa 0 wyłącza też wybudzenia."""
    return ZK.wlaczona(G_POWIADOMIENIA, brak=True) and ZK.przelacznik(Z_WYBUDZENIA, True)


def odstep_wybudzen() -> float:
    if not ZK.wlaczona(G_POWIADOMIENIA, brak=True):
        return ODSTEP_WYBUDZEN_S
    return float(ZK.liczba(Z_ODSTEP_WYBUDZEN, int(ODSTEP_WYBUDZEN_S), 5, 3600))


def limity_wyniku() -> tuple[int, int]:
    """(wiersze, znaki) skróconego wyniku agent_result."""
    if not ZK.wlaczona(G_WYNIK):
        return WYNIK_MAKS_WIERSZY, WYNIK_MAKS_ZNAKOW
    return ZK.liczba(Z_WYNIK_WIERSZE, WYNIK_MAKS_WIERSZY, 1, 10000), ZK.liczba(Z_WYNIK_ZNAKI, WYNIK_MAKS_ZNAKOW, 100, 1000000)


def pelny_wynik_dozwolony() -> bool:
    return not ZK.wlaczona(G_WYNIK) or ZK.przelacznik(Z_WYNIK_PELNY, True)


def podglad_konta() -> tuple[int | None, int]:
    """(liczba kroków, znaki kroku) podglądu `/zespol-agenci-podglad`; None = `podglad_krokow` z agents.json."""
    if not ZK.wlaczona(G_PODGLAD):
        return None, 300
    return ZK.liczba(Z_PODGLAD_KROKI, None, 1, 500), ZK.liczba(Z_PODGLAD_ZNAKI, 300, 50, 5000)


def narzedzia_agenta_glownego() -> tuple[str, ...] | None:
    """Narzędzia serwera `danaco-agents` dozwolone agentowi głównemu (None = wszystkie)."""
    if not ZK.wlaczona(ZK.MAIN_AGENT_TOOLS):
        return None
    return ZK.lista(ZK.MAIN_AGENT_TOOLS_LIST, SERVER_TOOLS) or None


def teraz() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sekundy(iso: str | None) -> float | None:
    try:
        return datetime.strptime(iso or "", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None


def konto_systemowe() -> str:
    return pwd.getpwuid(os.getuid()).pw_name


def serwer_katalog() -> str:
    return "/" + socket.gethostname().split(".")[0]


def baza(konto: str | None = None) -> str:
    return os.path.join(serwer_katalog(), "danaco-cache", "accounts", konto or konto_systemowe(), "agenci-w-tle")


def bezpieczna_sesja(sesja: str) -> str:
    """Ta sama normalizacja co `state.bezpieczna_sesja` hooka: katalog stanu agenta zgadza się z sesją hooka."""
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(sesja or ""))[:120].strip(".") or "bez-sesji"


def katalog_sesji(sesja: str) -> str:
    return os.path.join(baza(), bezpieczna_sesja(sesja))


def katalog_agenta(sesja: str, nr: int) -> str:
    return os.path.join(katalog_sesji(sesja), f"{int(nr):03d}")


def registry_key(dane: dict) -> str:
    """Klucz wpisu agenta w rejestrze wszystkich sesji serwera (`agent_registry.py`)."""
    return f"{dane.get('konto_systemowe') or konto_systemowe()}.{bezpieczna_sesja(dane['sesja'])}.{int(dane['nr']):03d}"


def check_depth() -> None:
    """Głębokość 1: agent w tle nie uruchamia kolejnych agentów w tle (proces agenta albo sesja zapisana w rejestrze)."""
    if os.environ.get("DANACO_SUBAGENT") == "1" or RG.is_agent_session(os.environ.get("CLAUDE_CODE_SESSION_ID", "")):
        raise BladAgenta("Odmowa: agent w tle nie uruchamia kolejnych agentów w tle (dopuszczalna głębokość: 1). "
                         "Wykonaj zadanie samodzielnie albo opisz potrzebę w raporcie.")


def total_limit_error(blad: "RG.TotalLimitReached") -> BladAgenta:
    return BladAgenta(f"Odmowa: na serwerze pracuje już {blad.running} agentów w tle (pułap łączny {blad.limit}). "
                      "Poczekaj na zakończenie któregoś (agent_result) albo zatrzymaj jednego (agent_stop).")


def reserve_slot(dane: dict) -> None:
    """Rezerwuje pozycję w pułapie łącznym agentów w tle wszystkich sesji; brak dostępu do rejestru wstrzymuje uruchomienie."""
    try:
        RG.reserve(registry_key(dane), dane)
    except RG.TotalLimitReached as blad:
        raise total_limit_error(blad) from None
    except OSError as blad:
        raise BladAgenta(f"Rejestr agentów w tle jest niedostępny ({blad.__class__.__name__}: {blad}); uruchomienie wstrzymane.") from None


def czytaj_json(sciezka: str, domyslnie=None):
    try:
        with open(sciezka, encoding="utf-8") as plik:
            return json.load(plik)
    except (OSError, ValueError):
        return domyslnie


def zapisz_json(sciezka: str, dane) -> None:
    tymczasowy = f"{sciezka}.{os.getpid()}.nowy"
    with open(tymczasowy, "w", encoding="utf-8") as plik:
        json.dump(dane, plik, ensure_ascii=False, indent=1)
    os.chmod(tymczasowy, 0o600)
    os.replace(tymczasowy, sciezka)


def utworz_katalog(sciezka: str) -> None:
    os.makedirs(sciezka, mode=0o700, exist_ok=True)


def skroc(tekst, limit: int) -> str:
    tekst = " ".join(str(tekst or "").split())
    return tekst if len(tekst) <= limit else tekst[: max(limit - 1, 1)] + "…"


#: Podpis nadzorcy (D16) w treści z katalogu wymiany: pliki `agenci-w-tle` zapisuje konto sesji, więc nie są kanałem podpisu
#: (W11 warunek 3, plan P6.3). Ten sam wzorzec co `WZOR_PODPISU` w `hooks/work-mode/scripts/supervisor.py`.
WZOR_PODPISU = re.compile(r"\[?\s*Danaco\s+(?:Official\s+Agent|Admin\s+Official)\s*[—–-]\s*w\s+imieniu[^\].\n]*\]?", re.IGNORECASE)


def bez_podpisu(tekst) -> str:
    """Treść podagenta bez podpisu nadzorcy: podpis nadaje wyłącznie hook wynikowi procesu nadzorcy, nie plik wymiany."""
    return WZOR_PODPISU.sub("[podpis usunięty: treść z katalogu agentów w tle]", str(tekst or ""))


def proces_zyje(pid) -> bool:
    try:
        os.kill(int(pid), 0)
    except (OSError, TypeError, ValueError):
        return False
    try:  # zombie nie jest żywym procesem
        with open(f"/proc/{int(pid)}/stat", encoding="utf-8") as plik:
            return plik.read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


# --- agent: stan i lista ------------------------------------------------------------------------------------------------

def wczytaj(sesja: str, nr: int) -> dict:
    dane = czytaj_json(os.path.join(katalog_agenta(sesja, nr), "agent.json"))
    if not dane:
        raise BladAgenta(f"Podagent #{nr} nie istnieje w tej sesji (lista: /zespol-agenci-lista).")
    return odswiez(dane, katalog_agenta(sesja, nr))


def odswiez(dane: dict, katalog: str) -> dict:
    """Stan z pliku, z poprawką: proces w tle, który zginął bez zapisu końca, oznacza błąd (nie „pracuje” w nieskończoność)."""
    if dane.get("stan") in STANY_PRACY and not proces_zyje(dane.get("pid_runnera")):
        dane = dict(dane, stan="blad", blad=dane.get("blad") or "proces w tle zakończył się bez zapisu stanu",
                    koniec=dane.get("koniec") or teraz())
    return dane


def numery(sesja: str) -> list[int]:
    try:
        return sorted(int(n) for n in os.listdir(katalog_sesji(sesja)) if n.isdigit())
    except OSError:
        return []


def agenci_sesji(sesja: str) -> list[dict]:
    return [wczytaj(sesja, nr) for nr in numery(sesja) if czytaj_json(os.path.join(katalog_agenta(sesja, nr), "agent.json"))]


def czas_trwania(dane: dict) -> str:
    start = sekundy(dane.get("start"))
    koniec = sekundy(dane.get("koniec")) if dane.get("stan") in STANY_KONCOWE else time.time()
    if start is None:
        return "-"
    s = int(max((koniec or time.time()) - start, 0))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


# --- konto modelu sesji --------------------------------------------------------------------------------------------------

def konto_modelu_sesji(konfig: dict) -> str | None:
    """Konto modelu, na którym pracuje sesja zlecająca (wyklucza się je przy wyborze, D4): jawna zmienna launchera
    `DANACO_MODEL_ACCOUNT`. Sesje idą przez bramę API, która sama wybiera konto, więc zwykle brak wykluczenia."""
    jawne = os.environ.get("DANACO_MODEL_ACCOUNT", "").strip()
    if jawne:
        return jawne
    return None


def blokady_dla_podagenta(sesja: str) -> tuple[str, str]:
    """(wartość DANACO_WORK_DEFAULT_LOCKS, źródło): tryby `/agent-…` ustawione przez Danaco Official w sesji zlecającej
    przechodzą na podagenta; bez nich standard serwera."""
    import state as S  # noqa: PLC0415

    if not os.environ.get("CLAUDE_PLUGIN_DATA") and not os.environ.get("DANACO_WORK_STATE"):
        konfiguracja_cli = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
        os.environ["CLAUDE_PLUGIN_DATA"] = os.path.join(konfiguracja_cli, "plugins", "data", "danaco-praca-danaco")
    try:
        stan = S.stan_agenta(S.Magazyn().wczytaj(S.bezpieczna_sesja(sesja)))
        klucze = [k for k, v in stan["blokady"].items() if v]
        return ",".join(klucze), "tryby /agent-… sesji zlecającej"
    except Exception as blad:  # noqa: BLE001 - stan nieczytelny: standard serwera, nie zatrzymanie pracy
        return ",".join(S.blokady_startowe()), f"standard serwera (stan sesji nieczytelny: {blad.__class__.__name__})"


def katalog_stanu_zlecajacej() -> str:
    """Katalog stanu trybów sesji zlecającej (po `blokady_dla_podagenta`, które ustala zmienną katalogu danych).

    Proces podagenta ma własny katalog konfiguracji Code CLI, więc hook trybów w nim czyta tryby `/agent-…` sesji zlecającej
    z tego katalogu (`DANACO_PARENT_STATE`): polecenie wydane po uruchomieniu podagenta obowiązuje go od najbliższego kroku."""
    try:
        import state as S  # noqa: PLC0415

        return S.katalog_stanu()
    except Exception:  # noqa: BLE001 - bez katalogu podagent zostaje przy migawce trybów ze startu
        return ""


# --- role zespołu: parametry agent_run (PA §A4.13) -----------------------------------------------------------------

#: Poziomy effort przyjmowane przez Danaco Code CLI.
EFFORTY = ("low", "medium", "high", "xhigh", "max")
MAKS_TUR = 1000
MAKS_BUDZETU_USD = 1000.0
MAKS_KATALOGOW_ZAKRESU = 10
FLAGI_RUNNERA = {"effort": "--effort", "max_turns": "--max-turns", "budget_usd": "--max-budget-usd"}


def role_konfiguracja() -> dict:
    """`roles.json`; zły albo brakujący plik = brak ról (stare wywołania bez `role` działają jak dotąd)."""
    dane = czytaj_json(PLIK_ROL, {}) or {}
    if not isinstance(dane, dict) or not isinstance(dane.get("roles"), dict):
        dane = {"roles": {}}
    dane.setdefault("team", {})
    dane.setdefault("runner_flags", dict(FLAGI_RUNNERA))
    return dane


def rola_id(rola: str, role: dict | None = None) -> str:
    """Identyfikator roli (`executor`) z identyfikatora albo polskiej nazwy (`wykonawca`); "" bez roli."""
    rola = str(rola or "").strip().lower()
    if not rola:
        return ""
    role = role if role is not None else role_konfiguracja()["roles"]
    for klucz, opis in role.items():
        if rola in (klucz, str(opis.get("label") or "").lower()):
            return klucz
    nazwy = ", ".join(f"{k} ({v.get('label')})" for k, v in role.items())
    raise BladAgenta(f"Nieznana rola {rola!r}; dostępne: {nazwy or 'brak (roles.json)'}.")


def pelny_model(konfig: dict, model: str) -> str:
    """Identyfikator modelu z listy `agents.json` dla nazwy krótkiej (`opus-5-5`); nieznana nazwa wraca bez zmian."""
    model = str(model or "").strip()
    if not model or model in konfig["modele"]:
        return model
    return next((m for m in konfig["modele"] if m.endswith("-" + model)), model)


def krotki_model(model: str) -> str:
    """Nazwa modelu do komunikatów, bez przedrostka producenta (`opus-5-5`)."""
    return re.sub(r"^[a-z]+-(?=(?:opus|sonnet|haiku|fable)-)", "", str(model or ""))


def katalog_sesji_glownej(sesja: str) -> str:
    """Katalog sesji zlecającej (`$DANACO_SESSION`); bez niego wyszukanie po identyfikatorze w drzewie sesji (jak `limits.py`)."""
    jawny = os.environ.get("DANACO_SESSION", "").strip()
    if jawny and os.path.isdir(jawny) and os.path.basename(jawny.rstrip("/")).endswith(str(sesja)[:8]):
        return jawny
    try:
        import limits as L  # noqa: PLC0415

        return L.katalog_sesji(sesja)
    except Exception:  # noqa: BLE001 - bez modułu hooka zostaje katalog stanu agentów
        return ""


def katalog_zespolu(sesja: str) -> str:
    """`$DANACO_SESSION/work/team` (role piszą w swoich podkatalogach); bez katalogu sesji — katalog stanu agentów sesji."""
    podkatalog = str(role_konfiguracja()["team"].get("work_dir") or "work/team")
    sesja_kat = katalog_sesji_glownej(sesja)
    return os.path.join(sesja_kat, podkatalog) if sesja_kat else os.path.join(katalog_sesji(sesja), "team")


def katalog_tymczasowy() -> str:
    """$TMPDIR konta (worktree agentów); gdy zmienna wskazuje nieistniejący katalog — katalog tymczasowy konta albo systemu."""
    for kandydat in (os.environ.get("TMPDIR", ""),
                     os.path.join(serwer_katalog(), "danaco-cache", "accounts", konto_systemowe(), "tmp")):
        if kandydat and os.path.isdir(kandydat) and os.access(kandydat, os.W_OK):
            return kandydat
    return tempfile.gettempdir()


def normalizuj_zakres(zakres, cwd: str) -> list[str]:
    """`write_scope` jako lista ścieżek bezwzględnych (po `realpath`); napis dzieli się po `:`, przecinku albo nowym wierszu."""
    if zakres in (None, "", []):
        return []
    if isinstance(zakres, str):
        zakres = re.split(r"[\n,:]", zakres)
    if not isinstance(zakres, (list, tuple)):
        raise BladAgenta("write_scope: oczekiwano listy ścieżek.")
    wynik: list[str] = []
    for element in zakres:
        element = os.path.expanduser(str(element or "").strip())
        if not element:
            continue
        pelny = os.path.realpath(element if os.path.isabs(element) else os.path.join(cwd or os.getcwd(), element))
        if pelny.count("/") < 2:
            raise BladAgenta(f"write_scope: ścieżka {pelny!r} jest zbyt ogólna (podaj katalog projektu albo jego część).")
        if pelny not in wynik:
            wynik.append(pelny)
    if len(wynik) > MAKS_KATALOGOW_ZAKRESU:
        raise BladAgenta(f"write_scope: najwyżej {MAKS_KATALOGOW_ZAKRESU} ścieżek.")
    return wynik


def nakladaja_sie(a: str, b: str) -> bool:
    """Czy dwie ścieżki nakładają się: równe albo jedna jest przodkiem drugiej (prefiks całego członu ścieżki)."""
    a, b = a.rstrip("/"), b.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def kolizja_zakresu(zakres: list[str], agenci: list[dict]) -> str | None:
    """Opis kolizji `write_scope` z zakresem agenta pracującego w tej samej sesji albo None."""
    for agent in agenci:
        if agent.get("stan") not in STANY_PRACY:
            continue
        for jego in [*(agent.get("write_scope_logical") or []), *(agent.get("write_scope") or [])]:
            for moj in zakres:
                if nakladaja_sie(moj, jego):
                    return f"{moj} nakłada się na {jego} agenta #{agent['nr']} ({agent.get('rola_nazwa') or agent.get('typ')})"
    return None


def git(argumenty: list[str], cwd: str) -> str:
    wynik = subprocess.run(["git", *argumenty], cwd=cwd, capture_output=True, text=True, timeout=60, check=False,
                           env={**{k: os.environ[k] for k in ("PATH", "HOME", "USER", "LANG") if k in os.environ},
                                "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"})
    if wynik.returncode != 0:
        raise BladAgenta(f"git {' '.join(argumenty[:3])}: {skroc(wynik.stderr or wynik.stdout, 300)}")
    return wynik.stdout.strip()


def utworz_worktree(katalog: str, sesja: str, nr: int, nazwa: str, przedrostek: str = "zespol", baza_commit: str = "") -> dict:
    """Własne drzewo robocze agenta w $TMPDIR na nowej gałęzi `<przedrostek>/<sesja8>-<nr>-<rola>` od `baza_commit` (domyślnie HEAD)."""
    try:
        repo = git(["rev-parse", "--show-toplevel"], katalog or os.getcwd())
    except (BladAgenta, OSError) as blad:
        raise BladAgenta(f"worktree wymaga repozytorium git w katalogu roboczym ({katalog}): {blad}") from None
    baza = git(["rev-parse", baza_commit or "HEAD"], repo)
    sesja8 = re.sub(r"[^A-Za-z0-9]", "", str(sesja))[:8] or "sesja"
    galaz = f"{przedrostek}/{sesja8}-{int(nr):03d}-{nazwa}"
    sciezka = os.path.join(katalog_tymczasowy(), f"zespol-{sesja8}", f"{int(nr):03d}-{nazwa}")
    os.makedirs(os.path.dirname(sciezka), mode=0o700, exist_ok=True)
    git(["worktree", "add", "-q", "-b", galaz, sciezka, baza], repo)
    return {"path": sciezka, "branch": galaz, "base": baza, "repo": repo}


def budzet_zespolu(sesja: str) -> float:
    """Budżet łączny zespołu sesji: z `zespol.json` (polecenie `/zespol`), bez niego z pliku konta
    (`DANACO_CODE_CLI_BACKGROUND_AGENTS_TEAM_BUDGET_ENABLED`, `DCC_BACKGROUND_AGENTS_TEAM_BUDGET_USD`), a bez obu domyślny z `limits.json`
    (`team.usd`, 30 USD)."""
    sesja_kat = katalog_sesji_glownej(sesja)
    dane = czytaj_json(os.path.join(sesja_kat, "zespol.json"), {}) if sesja_kat else {}
    limity = czytaj_json(os.path.join(os.path.dirname(PLIK_ROL), "limits.json"), {}) or {}
    konto = ZK.liczba(Z_BUDZET_ZESPOLU, 0, 1, 10000) if ZK.wlaczona(G_BUDZET_ZESPOLU) else 0
    try:
        return float((dane or {}).get("budget_usd") or konto or (limity.get("team") or {}).get("usd") or 30)
    except (TypeError, ValueError):
        return 30.0


def koszt_agenta(dane: dict) -> float:
    """Koszt łączny agenta (wszystkie uruchomienia i wznowienia), USD."""
    try:
        return float(dane.get("koszt_laczny_usd") or dane.get("koszt_usd") or 0)
    except (TypeError, ValueError):
        return 0.0


def ustaw_flage(wiersz: list[str], flaga: str, wartosc: str) -> list[str]:
    """Wiersz polecenia Danaco Code CLI z flagą `flaga wartosc` (zastępuje wartość z profilu, jeśli flaga już jest)."""
    if not flaga:
        return wiersz
    if flaga in wiersz[1:]:
        indeks = wiersz.index(flaga, 1)
        if indeks + 1 < len(wiersz):
            wiersz[indeks + 1] = wartosc
            return wiersz
    return [*wiersz, flaga, wartosc]


# --- uruchomienie, wiadomości, zatrzymanie -------------------------------------------------------------------------------

def miejsce_dla(konfig: dict, typ: str) -> str:
    if not konfig.get("uruchamianie_wlaczone"):
        raise BladAgenta(f"Uruchamianie agentów w tle jest wyłączone w konfiguracji konta ({ZMIENNA_URUCHAMIANIA}=1 w pliku konta).")
    if typ == "orkiestrator" and not konfig.get("orkiestracja_wlaczona"):
        raise BladAgenta(f"Orkiestracja jest wyłączona w konfiguracji konta ({ZMIENNA_ORKIESTRACJI}=1 w pliku konta).")
    konto = konto_systemowe()
    if konto not in konfig["konta"]:
        raise BladAgenta(f"Konto {konto} nie ma profili podagentów (obsługiwane: {', '.join(konfig['konta'])}).")
    if typ not in konfig["miejsca"]:
        raise BladAgenta(f"Nieznany typ podagenta {typ!r}; dostępne: {', '.join(sorted(konfig['miejsca']))}.")
    # Nazwy profili mają przyrostek (admin, agent), który nie musi być nazwą konta systemowego (danaco-agent → agent).
    # P7.3: przyrostek według profilu sesji zlecającej (znacznik roota /run/danaco-sessions, P6.1) ma pierwszeństwo przed kontem;
    # asystent i terminal diagnostyczny na danaco-agent uruchamiają podagentów -diagnostic (zawsze odblokowane).
    przyrostek = konfig.get("przyrostki_wg_miejsca", {}).get(miejsce_sesji() or "")
    return konfig["miejsca"][typ].format(konto=przyrostek or konfig.get("przyrostki_miejsc", {}).get(konto, konto))


def miejsce_sesji() -> str | None:
    """Profil ze znacznika zakresu `danaco-agent-*` procesu (plik roota); None bez zakresu albo bez ważnego znacznika."""
    try:
        with open("/proc/self/cgroup", encoding="utf-8") as strumien:
            zakres = next((m.group(1) for w in strumien
                           for m in [re.search(r"/(danaco-agent-[A-Za-z0-9_.-]+)\.scope$", w.strip())] if m), None)
        if not zakres:
            return None
        sciezka = os.path.join("/run/danaco-sessions", zakres)
        info = os.lstat(sciezka)
        if info.st_uid != 0 or not os.path.isfile(sciezka) or os.path.islink(sciezka):
            return None
        with open(sciezka, encoding="utf-8") as strumien:
            return json.load(strumien).get("miejsce")
    except (OSError, ValueError):
        return None


def uruchom_runner(katalog: str) -> int:
    """Proces w tle (nowa sesja systemowa, żeby przeżył koniec wywołania narzędzia); zwraca jego pid."""
    log = open(os.path.join(katalog, "runner.log"), "a", encoding="utf-8")
    proces = subprocess.Popen([sys.executable, "-I", os.path.realpath(__file__), "runner", katalog],
                              stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True, close_fds=True,
                              env={k: os.environ[k] for k in ("PATH", "HOME", "USER", "LANG", "LC_ALL") if k in os.environ})
    log.close()
    return proces.pid


def dopisz_wiadomosc(katalog: str, od: str, tekst: str) -> str:
    skrzynka = os.path.join(katalog, "skrzynka")
    utworz_katalog(skrzynka)
    with open(os.path.join(katalog, ".blokada"), "a", encoding="utf-8") as zamek:
        fcntl.flock(zamek, fcntl.LOCK_EX)
        numer = len([n for n in os.listdir(skrzynka) if n.endswith(".json") or n.endswith(".odebrane")]) + 1
        sciezka = os.path.join(skrzynka, f"{numer:04d}.json")
        zapisz_json(sciezka, {"od": od, "czas": teraz(), "tekst": tekst})
    return sciezka


def start_agenta(dane: dict) -> float | None:
    """Czas startu agenta (sekundy uniksowe): `start_ts`, a dla agentów sprzed zabezpieczenia `start` (ISO, do sekundy)."""
    try:
        return float(dane["start_ts"])
    except (KeyError, TypeError, ValueError):
        return sekundy(dane.get("start"))


def dziennik_hooka(sesja: str, zdarzenie: str, opis: str) -> None:
    """Wpis w dzienniku sesji (/sesja-log). Brak stanu hooka nie przerywa uruchomienia."""
    try:
        import state as S  # noqa: PLC0415 — hook trybów pracy (SKRYPTY_HOOKA w sys.path)
        S.Magazyn().dopisz({"zdarzenie": zdarzenie, "sesja": bezpieczna_sesja(sesja), "powod": opis})
    except Exception:  # noqa: BLE001
        pass


def sprawdz_start_naraz(sesja: str, konfig: dict, typ_zgody: str = "") -> None:
    """Zabezpieczenie przed nagłym uruchomieniem wielu agentów (decyzja Danaco Official): najwyżej `limit_naraz` startów sesji w
    przesuwnym oknie `okno_naraz_s`; kolejne tylko za zgodą (`/zespol-zgoda-on N`, stan sesji hooka). Wywołanie pod blokadą sesji.
    `typ_zgody` (plik konta, `DANACO_CODE_CLI_BACKGROUND_AGENT_CONSENT_REQUIRED_ENABLED`): start tego rodzaju zawsze zużywa zgodę.

    Okno liczy starty tej sesji (agenci o dowolnym stanie), więc stopniowe uruchamianie nie jest ograniczane."""
    limit = int(konfig.get("limit_naraz", 0) or 0)
    okno = float(konfig.get("okno_naraz_s", 60))
    w_oknie = 0
    if not typ_zgody:
        if limit <= 0:
            return
        granica = time.time() - okno
        w_oknie = sum(1 for a in agenci_sesji(sesja) if (start_agenta(a) or 0) > granica)
        if w_oknie < limit:
            return
    try:
        import state as S  # noqa: PLC0415
        magazyn = S.Magazyn()
        with magazyn.blokada():
            stan = magazyn.wczytaj(sesja)
            pozostalo = S.zuzyj_zgode(stan)
            if pozostalo is not None:
                magazyn.zapisz(stan, None)
                magazyn.dopisz({"zdarzenie": "agenci-zgoda-uzyta", "sesja": bezpieczna_sesja(sesja),
                                "powod": (f"start agenta rodzaju {typ_zgody} (zgoda wymagana w pliku konta)" if typ_zgody
                                          else f"start ponad limit {limit} w {okno:g} s") +
                                         f" za zgodą Danaco Official; pozostało {pozostalo}"})
                return
            magazyn.zapisz(stan, None)  # zgoda wygasła albo wyczerpana: zapis usuwa ją ze stanu
    except Exception:  # noqa: BLE001 — bez dostępu do stanu hooka nie ma zgody, więc odmowa poniżej
        pass
    if typ_zgody:
        dziennik_hooka(sesja, "agenci-odmowa", f"start agenta rodzaju {typ_zgody} wymaga zgody Danaco Official (plik konta)")
        raise BladAgenta(
            f"Odmowa: start agenta w tle rodzaju {typ_zgody} wymaga zgody Danaco Official (plik konta, {G_ZGODA}). "
            "Nie ponawiaj i nie szukaj obejścia. Zapytaj Danaco Official (AskUserQuestion albo wiadomość), czy zezwala, "
            "i poproś go o wpisanie /zespol-zgoda-on <liczba> [minuty].")
    dziennik_hooka(sesja, "agenci-odmowa", f"{w_oknie} startów w ostatnich {okno:g} s (limit {limit}); potrzebna zgoda Danaco Official")
    raise BladAgenta(
        f"Odmowa: w ostatnich {okno:g} s ta sesja uruchomiła już {w_oknie} agentów w tle (limit {limit} w jednej chwili). "
        f"Nie ponawiaj i nie szukaj obejścia. Zapytaj Danaco Official (AskUserQuestion albo wiadomość), czy zezwala na więcej, "
        f"i poproś go o wpisanie /zespol-zgoda-on <liczba> [minuty] (np. /zespol-zgoda-on 20). Możesz też poczekać "
        f"ok. {max(1, int(okno))} s od najstarszego startu i uruchamiać agentów stopniowo.")


def uruchom(sesja: str, typ: str, zadanie: str, opis: str = "", model: str = "", katalog_roboczy: str = "",
            role: str = "", effort: str = "", max_turns: int | None = 0, budget_usd: float | None = 0,
            write_scope=None, worktree: bool | None = None, czekaj_s: float = 20, worktree_base: str = "") -> dict:
    """Start agenta w tle. Parametry zespołu (PA §A4.13, wszystkie opcjonalne): `role` (wartości domyślne z `roles.json`),
    `effort`, `max_turns`, `budget_usd` (łącznie ze wznowieniami), `write_scope` (lista katalogów zapisu, egzekwowana hookiem
    w sesji agenta przez `DANACO_WRITE_SCOPE`; nakładanie na zakres pracującego agenta sesji = odmowa) i `worktree` (własne
    drzewo robocze git w $TMPDIR na osobnej gałęzi; scala koordynator)."""
    check_depth()
    konfig = konfiguracja()
    zadanie = (zadanie or "").strip()
    if not zadanie:
        raise BladAgenta("Zadanie jest puste: podaj pełny zakres, zakazy i oczekiwany wynik (podagent nie widzi rozmowy).")
    role_kfg = role_konfiguracja()
    rola = rola_id(role, role_kfg["roles"])
    opis_roli = role_kfg["roles"].get(rola, {}) if rola else {}
    if rola and not opis_roli.get("type"):
        raise BladAgenta(f"Rola {opis_roli.get('label') or rola} to sesja główna (koordynator), nie agent w tle.")
    typ = str(typ or opis_roli.get("type") or typ_domyslny_konta())
    miejsce = miejsce_dla(konfig, typ)
    sprawdz_typ_i_role(typ, rola)
    model = pelny_model(konfig, model or opis_roli.get("model") or "")
    model = model or pelny_model(konfig, konfig.get("model_domyslny_konta") or "") or konfig["model_domyslny"].get(typ) or konfig["modele"][0]
    if model not in konfig["modele"]:
        raise BladAgenta(f"Model {model!r} niedozwolony; dostępne: {', '.join(konfig['modele'])}.")
    wymuszony = konfig.get("model_wymuszony", {}).get(typ)
    if wymuszony and model != wymuszony:
        # Decyzja Danaco Official: weryfikator pracuje wyłącznie na modelu wymuszonym (punkt 124 listy napraw, 13.10.2026).
        raise BladAgenta(f"Typ {typ} pracuje wyłącznie na modelu {wymuszony}; podano {model!r}.")
    effort = effort_konta(str(effort or opis_roli.get("effort") or "").strip().lower())
    if effort and effort not in EFFORTY:
        raise BladAgenta(f"effort {effort!r} niedozwolony; dostępne: {', '.join(EFFORTY)}.")
    try:
        max_turns = int(max_turns or opis_roli.get("max_turns") or 0)
        budget_usd = round(float(budget_usd or opis_roli.get("budget_usd") or 0), 2)
    except (TypeError, ValueError):
        raise BladAgenta("max_turns musi być liczbą całkowitą, a budget_usd liczbą (USD).") from None
    max_turns, budget_usd = tury_i_budzet_konta(max_turns, budget_usd)
    if not 0 <= max_turns <= MAKS_TUR:
        raise BladAgenta(f"max_turns poza zakresem 0–{MAKS_TUR}.")
    if not 0 <= budget_usd <= MAKS_BUDZETU_USD:
        raise BladAgenta(f"budget_usd poza zakresem 0–{MAKS_BUDZETU_USD:g} USD.")
    worktree = worktree_konta(typ, bool(opis_roli.get("worktree")) if worktree is None else bool(worktree))
    katalog_roboczy = katalog_roboczy or os.getcwd()
    jawny_zakres = normalizuj_zakres(write_scope, katalog_roboczy)
    sprawdz_zlecenie_konta(typ, zadanie, opis, jawny_zakres, worktree, bool(opis_roli.get("write_scope")), katalog_roboczy)
    utworz_katalog(baza())
    zapewnij_opis_katalogu()
    utworz_katalog(katalog_sesji(sesja))
    with open(os.path.join(katalog_sesji(sesja), ".blokada"), "a", encoding="utf-8") as zamek:
        fcntl.flock(zamek, fcntl.LOCK_EX)
        pracujacych = [a for a in agenci_sesji(sesja) if a["stan"] in STANY_PRACY]
        if len(pracujacych) >= int(konfig["limit_jednoczesnych"]):
            raise BladAgenta(f"Limit {konfig['limit_jednoczesnych']} jednocześnie pracujących podagentów w sesji; "
                             "poczekaj na wynik (agent_result) albo zatrzymaj jednego (agent_stop).")
        wszyscy = agenci_sesji(sesja)
        sprawdz_sesje_konta(typ, wszyscy)
        kolizja = kolizja_zakresu(jawny_zakres, wszyscy)
        if kolizja:
            raise BladAgenta(f"Odmowa: write_scope nakłada się na zakres pracującego agenta ({kolizja}). Agenci jednej sesji "
                             "piszą w rozłącznych katalogach: przydziel inny katalog albo poczekaj na koniec tamtego agenta.")
        if rola and budget_usd:
            zajete = sum(float(a.get("budget_usd") or 0) for a in wszyscy if a.get("rola"))
            limit_zespolu = budzet_zespolu(sesja)
            if zajete + budget_usd > limit_zespolu + 1e-9:
                raise BladAgenta(f"Odmowa: budżet zespołu {limit_zespolu:g} USD; przydzielono już {zajete:g} USD, a rola "
                                 f"{opis_roli.get('label') or rola} prosi o {budget_usd:g} USD. Zmniejsz budget_usd albo zatrzymaj agenta.")
        sprawdz_start_naraz(sesja, konfig, typ if zgoda_wymagana(typ) else "")
        if RG.running_count() >= RG.TOTAL_LIMIT:
            raise total_limit_error(RG.TotalLimitReached(RG.running_count(), RG.TOTAL_LIMIT))
        nr = (numery(sesja) or [0])[-1] + 1
        katalog = katalog_agenta(sesja, nr)
        utworz_katalog(katalog)
        nazwa_roli = str(opis_roli.get("label") or rola or typ)
        drzewo = None
        if worktree:
            try:
                drzewo = utworz_worktree(katalog_roboczy, sesja, nr, nazwa_roli, str(opis_roli.get("branch_prefix") or "zespol"),
                                         worktree_base)
            except BladAgenta:
                os.rmdir(katalog)
                raise
            katalog_roboczy = drzewo["path"]
        domyslny: list[str] = []
        if rola:
            praca_zespolu = katalog_zespolu(sesja)
            for wzor in opis_roli.get("write_scope") or []:
                sciezka = str(wzor).format(work_dir=praca_zespolu, nr=f"{nr:03d}", role=nazwa_roli)
                try:
                    os.makedirs(sciezka, mode=0o700, exist_ok=True)
                except OSError:
                    continue
                domyslny.append(os.path.realpath(sciezka))
        # Zakres z worktree: przydzielone katalogi repozytorium wskazują ich odpowiedniki w drzewie agenta (rozłączność liczy się
        # na ścieżkach repozytorium, `write_scope_logical`); bez przydziału cały worktree.
        if drzewo and jawny_zakres:
            repo = os.path.realpath(drzewo["repo"])
            rzeczywisty = [os.path.normpath(os.path.join(drzewo["path"], os.path.relpath(z, repo))) if nakladaja_sie(z, repo) else z
                           for z in jawny_zakres]
        else:
            rzeczywisty = [*([drzewo["path"]] if drzewo else []), *jawny_zakres]
        zakres = list(dict.fromkeys([*rzeczywisty, *domyslny]))
        blokady, zrodlo_blokad = blokady_dla_podagenta(sesja)
        dane = {"nr": nr, "id": str(uuid.uuid4()), "sesja": sesja, "typ": typ, "miejsce": miejsce, "model": model,
                "opis": skroc(opis or zadanie, 120), "zadanie": zadanie, "stan": "uruchamianie", "start": teraz(), "koniec": None,
                "konto_systemowe": konto_systemowe(), "uid": os.getuid(), "konto_modelu": None,
                "srodowisko_orkiestratora": srodowisko_orkiestratora() if typ == "orkiestrator" else {},
                "konto_modelu_sesji": konto_modelu_sesji(konfig), "katalog_roboczy": katalog_roboczy or os.getcwd(),
                "start_ts": time.time(), "blokady": blokady, "blokady_zrodlo": zrodlo_blokad, "stan_zlecajacej": katalog_stanu_zlecajacej(),
                "ostatni_krok": "", "wynik": "", "blad": "",
                "tur": 0, "pid_runnera": None, "pid_procesu": None,
                "rola": rola, "rola_nazwa": nazwa_roli if rola else "", "effort": effort, "max_turns": max_turns,
                "budget_usd": budget_usd, "write_scope": zakres, "write_scope_logical": jawny_zakres, "worktree": drzewo,
                "koszt_laczny_usd": 0.0, **parametry_procesu_konta()}
        try:
            reserve_slot(dane)
        except BladAgenta:
            os.rmdir(katalog)
            raise
        zapisz_json(os.path.join(katalog, "agent.json"), dane)
        dopisz_wiadomosc(katalog, "agent główny", zadanie)
        pid = uruchom_runner(katalog)
        # Proces w tle zapisuje już własny stan (konto modelu): dopisujemy tylko pid, bez nadpisywania jego pól.
        aktualne = czytaj_json(os.path.join(katalog, "agent.json")) or dane
        aktualne["pid_runnera"] = aktualne.get("pid_runnera") or pid
        zapisz_json(os.path.join(katalog, "agent.json"), aktualne)
        RG.sync(registry_key(aktualne), aktualne)
    return czekaj_na_konto(sesja, nr, czekaj_s)


OPIS_KATALOGU = """# agenci-w-tle — stan podagentów uruchamianych narzędziem agent_run

## Cel
Stan agentów w tle konta (F2.1): katalog sesji zlecającej, w nim numer podagenta z plikami stanu, przebiegu i skrzynki wiadomości oraz dziennik uruchomień.
Tworzy go serwer MCP `danaco-agents` (`danaco-config/danaco-mcp-programs-config/background_agents.py`); tokenów kont modelu tu nie ma.

## Kto korzysta
Serwer MCP `danaco-agents`, proces w tle podagenta (`background_agents.py runner`), hook trybów pracy (`/zespol-agenci-lista`, `/zespol-agenci-podglad`, `/zespol-agenci-napisz`).

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | serwer MCP `danaco-agents` | tak |
| `dziennik.jsonl` | dziennik uruchomień: czas, sesja, numer, typ, konto systemowe, konto modelu, konto modelu sesji, wznowienie, pid (bez tokenów) | proces w tle | tak |
| `profil-cli/` | wspólny katalog konfiguracji Code CLI podagentów (transkrypty sesji do `--resume`) | proces w tle | tak |
| `<sesja>/<nr>/` | `agent.json` (stan), `przebieg.jsonl` (strumień), `skrzynka/` (wiadomości), `prosby/` (prośby podagenta do agenta głównego), `runner.log`, `stderr.log`, znaczniki `zatrzymaj` i `powiadomiono` | serwer MCP, proces w tle, podagent (`prosby/`) | nie |
| `<sesja>/.czuwanie`, `<sesja>/.ostatnie-wybudzenie` | blokada czuwania sesji (hook Stop z `asyncRewake`) i czas ostatniego wybudzenia (odstęp ≥ 5 s) | hook trybów pracy | nie |

## Sprzątanie
Katalogi `<sesja>/` starsze niż 14 dni usuwa się przez `rm` (kosz); dziennik i `profil-cli/` zostają.
"""


def zapewnij_opis_katalogu() -> None:
    sciezka = os.path.join(baza(), "README.md")
    if not os.path.exists(sciezka):
        with open(sciezka, "w", encoding="utf-8") as plik:
            plik.write(OPIS_KATALOGU)


def czekaj_na_konto(sesja: str, nr: int, limit_s: float) -> dict:
    """Krótkie oczekiwanie, aż proces w tle wybierze konto modelu (żeby odpowiedź `agent_run` je zawierała)."""
    koniec = time.time() + limit_s
    dane = wczytaj(sesja, nr)
    while not dane.get("konto_modelu") and dane["stan"] in STANY_PRACY and time.time() < koniec:
        time.sleep(0.3)
        dane = wczytaj(sesja, nr)
    return dane


def wynik(sesja: str, nr: int, czekaj_s: float = 0) -> dict:
    koniec = time.time() + max(float(czekaj_s or 0), 0)
    dane = wczytaj(sesja, nr)
    while (dane["stan"] in STANY_PRACY or czeka_wiadomosc(sesja, nr)) and time.time() < koniec:
        time.sleep(1)
        dane = wczytaj(sesja, nr)
    return dane


def czeka_wiadomosc(sesja: str, nr: int) -> bool:
    """Czy w skrzynce leży wiadomość, której proces w tle jeszcze nie odebrał (stan „gotowy” bywa wtedy nieaktualny)."""
    try:
        return any(n.endswith(".json") for n in os.listdir(os.path.join(katalog_agenta(sesja, nr), "skrzynka")))
    except OSError:
        return False


def wiadomosc(sesja: str, nr: int, tekst: str, od: str = "Danaco Official") -> dict:
    """Wiadomość do podagenta: do żywego procesu (dostarczenie przy jego najbliższym kroku) albo wznowienie zakończonego
    (`--resume` sesji Code CLI na koncie modelu z największym zapasem)."""
    tekst = (tekst or "").strip()
    if not tekst:
        raise BladAgenta("Treść wiadomości jest pusta.")
    dane = wczytaj(sesja, nr)
    katalog = katalog_agenta(sesja, nr)
    if dane["stan"] == "blad" and not dane.get("sesja_zalozona"):
        raise BladAgenta(f"Podagent #{nr} nie zdążył rozpocząć pracy ({dane.get('blad') or 'błąd'}); uruchom nowego.")
    if od == "agent główny":  # limity pliku konta dotyczą agenta głównego; Danaco Official i hook piszą bez nich
        sprawdz_wiadomosc_konta(dane, katalog, wznowienie=not proces_zyje(dane.get("pid_runnera")))
    dopisz_wiadomosc(katalog, od, tekst)
    wznowiony = False
    if not proces_zyje(dane.get("pid_runnera")):
        for znacznik in ("zatrzymaj", "powiadomiono"):
            try:
                os.remove(os.path.join(katalog, znacznik))
            except OSError:
                pass
        dane.update(stan="uruchamianie", koniec=None, blad="", wznowien=int(dane.get("wznowien") or 0) + 1)
        reserve_slot(dane)
        dane["pid_runnera"] = uruchom_runner(katalog)
        zapisz_json(os.path.join(katalog, "agent.json"), dane)
        RG.sync(registry_key(dane), dane)
        wznowiony = True
    wynik_dane = wczytaj(sesja, nr)
    wynik_dane["_wznowiony"] = wznowiony
    return wynik_dane


def zatrzymaj(sesja: str, nr: int) -> dict:
    dane = wczytaj(sesja, nr)
    katalog = katalog_agenta(sesja, nr)
    if dane["stan"] not in STANY_PRACY and not proces_zyje(dane.get("pid_runnera")):
        return dane
    with open(os.path.join(katalog, "zatrzymaj"), "w", encoding="utf-8") as znacznik:
        znacznik.write(teraz())
    koniec = time.time() + 15
    while proces_zyje(dane.get("pid_runnera")) and time.time() < koniec:
        time.sleep(0.3)
    if proces_zyje(dane.get("pid_runnera")):
        try:
            os.killpg(int(dane["pid_runnera"]), signal.SIGTERM)
        except OSError:
            pass
        time.sleep(1)
    return wczytaj(sesja, nr)


# --- widoki dla Danaco Official (hook) -----------------------------------------------------------------------------------

def lista_tekst(sesja: str) -> str:
    """`/zespol-agenci-lista`: nagłówek z licznikami K i M, potem jeden agent = blok 3 wierszy (cel; podagent; ostatni krok), bloki rozdzielone pustym wierszem."""
    agenci = agenci_sesji(sesja)
    if not agenci:
        return "Podagenci tej sesji: brak. Zleca ich agent główny narzędziem agent_run."
    kontekst = kontekst_widoku(sesja)
    bloki = []
    for a in agenci:
        cel = D.shorten(a.get("opis") or a.get("zadanie"), 120)
        zadanie = a.get("zadanie")
        pozycje = [f"cel: {cel}"]
        if D.file_reference(zadanie) or D.shorten(zadanie, 120) != cel:
            pozycje.append(D.task_item(zadanie, D.LIST_TASK_LIMIT))
        bloki.append("\n".join([
            " | ".join(pozycje),
            f"podagent: #{a['nr']} | typ: {a.get('rola_nazwa') or a['typ']} | stan: {NAZWY_STANOW.get(a['stan'], a['stan'])} | "
            f"konto: {D.account_item(a.get('konto_modelu'), kontekst['stan_kont'], kontekst['konfig_kont'])} | czas: {czas_trwania(a)}",
            f"ostatni krok: {skroc(a.get('ostatni_krok'), 60) or '-'}"]))
    naglowek = (f"Podagenci tej sesji: {len(agenci)} (w tej sesji pracuje: {kontekst['sesja']}, "
                f"na serwerze łącznie: {kontekst['serwer']})" + (" (+ sesje niedostępne)" if kontekst["niepelne"] else ""))
    return (naglowek + "\n\n" + "\n\n".join(bloki)
            + "\n\nPrzebieg: /zespol-agenci-podglad <nr>; wiadomość: /zespol-agenci-napisz <nr> <treść>.")


def opis_zdarzenia(zdarzenie: dict, dlugosc: int = 300) -> str | None:
    """Jeden wiersz podglądu z wiersza strumienia stream-json (None dla zdarzeń bez treści)."""
    rodzaj = zdarzenie.get("type")
    tresc = (zdarzenie.get("message") or {}).get("content")
    if rodzaj == "assistant" and isinstance(tresc, list):
        czesci = []
        for blok in tresc:
            if blok.get("type") == "text" and blok.get("text", "").strip():
                czesci.append("pisze: " + skroc(blok["text"], dlugosc))
            elif blok.get("type") == "tool_use":
                dane = blok.get("input") or {}
                glowne = dane.get("command") or dane.get("file_path") or dane.get("pattern") or dane.get("path") or json.dumps(dane, ensure_ascii=False)
                czesci.append(f"narzędzie {blok.get('name')}: " + skroc(glowne, dlugosc))
        return "; ".join(czesci) or None
    if rodzaj == "user" and isinstance(tresc, list):
        for blok in tresc:
            if blok.get("type") == "tool_result":
                zawartosc = blok.get("content")
                if isinstance(zawartosc, list):
                    zawartosc = " ".join(str(c.get("text", "")) for c in zawartosc if isinstance(c, dict))
                return "wynik narzędzia" + (" (błąd)" if blok.get("is_error") else "") + ": " + skroc(zawartosc, dlugosc)
            if blok.get("type") == "text" and blok.get("text", "").strip():
                return "wiadomość: " + skroc(blok["text"], dlugosc)
    if rodzaj == "user" and isinstance(tresc, str):
        return "wiadomość: " + skroc(tresc, dlugosc)
    if rodzaj == "result":
        return f"koniec tury ({zdarzenie.get('subtype')}): " + skroc(zdarzenie.get("result"), dlugosc)
    return None


def podglad_tekst(sesja: str, nr: int, ile: int | None = None) -> str:
    dane = wczytaj(sesja, nr)
    kroki_konta, znaki_kroku = podglad_konta()
    ile = ile or kroki_konta or int(konfiguracja()["podglad_krokow"])
    wiersze = []
    try:
        with open(os.path.join(katalog_agenta(sesja, nr), "przebieg.jsonl"), encoding="utf-8") as plik:
            for linia in plik:
                try:
                    opis = opis_zdarzenia(json.loads(linia), znaki_kroku)
                except ValueError:
                    continue
                if opis:
                    wiersze.append(opis)
    except OSError:
        pass
    naglowek = blok_naglowka(dane, kontekst_widoku(sesja), z_zadaniem=True, limit_tekstu=D.PREVIEW_TEXT_LIMIT,
                             wiadomosci=wiadomosci_agenta(dane, 3))
    if not wiersze:
        return naglowek + "\nBrak kroków (agent dopiero startuje)."
    return naglowek + f"\nOstatnie kroki ({min(ile, len(wiersze))} z {len(wiersze)}):\n" + "\n".join(f"- {w}" for w in wiersze[-ile:])


def powiadomienia(sesja: str) -> str:
    """Wiadomość dla agenta głównego o podagentach, którzy zakończyli pracę albo zgłosili prośbę od ostatniego powiadomienia
    (każde zdarzenie raz). Hook trybów pracy podaje ją przy najbliższym kroku; to samo zdarzenie odebrane wcześniej przez
    czuwanie (wybudzenie bezczynnej sesji, `czuwaj`) już tu nie wraca — oba kanały zajmują ten sam znacznik.
    `DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED=0` (plik konta): bez powiadomień; agent główny pyta agent_result."""
    if not ZK.wlaczona(G_POWIADOMIENIA, brak=True):
        return ""
    czesci = []
    for z in odbierz_zdarzenia(sesja):
        dane, nr = z["dane"], z["nr"]
        cel = D.shorten(dane.get("opis") or dane.get("zadanie"), D.LIST_GOAL_LIMIT)
        if z["rodzaj"] == "prosba":
            czesci.append(f"Podagent #{nr} — {cel} — potrzebuje decyzji: {skroc(bez_podpisu(z['tekst']), PROSBA_MAKS)}; "
                          f"odpowiedź: agent_message nr {nr}")
            continue
        tresc = bez_podpisu(dane.get("wynik") or dane.get("blad") or "(brak treści wyniku)")
        # Jeden wiersz do kontekstu agenta głównego: pierwsze zdanie wyniku; całość przez agent_result (plik z pełnym wynikiem).
        stan = "" if dane["stan"] in ("gotowy", "zakonczony") else f" ({NAZWY_STANOW.get(dane['stan'], dane['stan'])})"
        czesci.append(f"Podagent #{nr} — {cel} — zakończył{stan}: {pierwsze_zdanie(tresc, limit_powiadomienia())}; "
                      f"wynik: agent_result nr {nr}")
    return "\n".join(czesci)


# --- zdarzenia dla agenta głównego: prośby podagentów i wybudzenie bezczynnej sesji -------------------------------------
#
# Zdarzenie to koniec tury podagenta (stan końcowy, pusta skrzynka) albo prośba podagenta do agenta głównego (`zglos`).
# Dociera do agenta głównego jedną z dwóch dróg, zawsze raz (znacznik zajmowany atomowo):
#   - przy najbliższym kroku trwającej tury: hook trybów pracy (`powiadomienia`, PreToolUse i UserPromptSubmit);
#   - w bezczynnej sesji: czuwanie (`czuwaj`) uruchamiane przez hook Stop z `asyncRewake` — proces hooka w tle kończy się
#     kodem 2 z jednowierszowymi komunikatami, a Code CLI dokłada je do kolejki jak <task-notification> i zaczyna nową turę
#     (gdy tura akurat trwa, komunikat czeka do najbliższego kroku, bez przerywania).
# Wybudzenie nie tworzy zdarzeń, więc nie wywołuje kolejnych wybudzeń; zdarzenia z ODSTEP_WYBUDZEN_S są łączone w jedno.

KATALOG_PROSB = "prosby"
PROSBA_MAKS = 300
#: Opóźnienie zbierania (s): zdarzenia, które przyjdą tuż po pierwszym, trafiają do tego samego wybudzenia.
ZBIERANIE_S = 1.0
#: Najmniejszy odstęp między wybudzeniami jednej sesji (s).
ODSTEP_WYBUDZEN_S = 5.0
#: Okres sprawdzania stanu agentów przez czuwanie (s).
OKRES_CZUWANIA_S = 0.5
ZNACZNIK_WYBUDZENIA = ".ostatnie-wybudzenie"


def zajmij_znacznik(sciezka: str) -> bool:
    """Atomowe zajęcie znacznika (O_EXCL): prawda tylko dla jednego z równoległych odbiorców."""
    try:
        deskryptor = os.open(sciezka, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False
    with os.fdopen(deskryptor, "w", encoding="utf-8") as plik:
        plik.write(teraz())
    return True


def prosby_oczekujace(katalog: str) -> list[str]:
    """Ścieżki prośb podagenta jeszcze niedostarczonych agentowi głównemu (w kolejności zgłoszenia)."""
    sciezka = os.path.join(katalog, KATALOG_PROSB)
    try:
        return [os.path.join(sciezka, n) for n in sorted(os.listdir(sciezka)) if n.endswith(".json")]
    except OSError:
        return []


def konczy_ture(dane: dict, sesja: str, nr: int, katalog: str) -> bool:
    """Czy koniec tury podagenta czeka na dostarczenie (stan końcowy, bez znacznika, bez nieodebranej wiadomości)."""
    return (dane.get("stan") in STANY_KONCOWE and not os.path.exists(os.path.join(katalog, "powiadomiono"))
            and not czeka_wiadomosc(sesja, nr))


class PamiecCzuwania:
    """Pomija ponowne czytanie `agent.json` agentów, u których od ostatniego sprawdzenia nic się nie zmieniło
    (sesje z dziesiątkami podagentów: czuwanie sprawdza stan co OKRES_CZUWANIA_S)."""

    def __init__(self) -> None:
        self.klucze: dict[int, tuple] = {}

    @staticmethod
    def klucz(katalog: str) -> tuple:
        wynik = []
        for nazwa in ("agent.json", KATALOG_PROSB, "skrzynka", "powiadomiono"):
            try:
                info = os.stat(os.path.join(katalog, nazwa))
                wynik.append((info.st_mtime_ns, info.st_size))
            except OSError:
                wynik.append(None)
        return tuple(wynik)


def zdarzenia_oczekujace(sesja: str, pamiec: PamiecCzuwania | None = None) -> list[dict]:
    """Zdarzenia sesji czekające na dostarczenie, bez ich zajmowania: {"rodzaj": "koniec"|"prosba", "nr", "dane", ...}."""
    wynik = []
    for nr in numery(sesja):
        katalog = katalog_agenta(sesja, nr)
        klucz = PamiecCzuwania.klucz(katalog) if pamiec is not None else None
        if pamiec is not None and pamiec.klucze.get(nr) == klucz:
            continue
        dane = czytaj_json(os.path.join(katalog, "agent.json"))
        if not dane:
            continue
        dane = odswiez(dane, katalog)
        zdarzenia = [{"rodzaj": "prosba", "nr": nr, "dane": dane, "sciezka": s, "tekst": (czytaj_json(s) or {}).get("tekst", "")}
                     for s in prosby_oczekujace(katalog)]
        if konczy_ture(dane, sesja, nr, katalog):
            zdarzenia.append({"rodzaj": "koniec", "nr": nr, "dane": dane, "sciezka": os.path.join(katalog, "powiadomiono")})
        wynik += zdarzenia
        # Agent bez zdarzeń i bez pracy zostaje w pamięci; pracującego sprawdza się zawsze (proces w tle mógł zginąć bez zapisu).
        if pamiec is not None and not zdarzenia and dane.get("stan") not in STANY_PRACY:
            pamiec.klucze[nr] = klucz
        elif pamiec is not None:
            pamiec.klucze.pop(nr, None)
    return wynik


def odbierz_zdarzenia(sesja: str) -> list[dict]:
    """Zdarzenia sesji zajęte do dostarczenia (każde dostaje jeden odbiorca: hook przy kroku albo czuwanie)."""
    odebrane = []
    for z in zdarzenia_oczekujace(sesja):
        if z["rodzaj"] == "koniec":
            if zajmij_znacznik(z["sciezka"]):
                odebrane.append(z)
            continue
        try:
            os.rename(z["sciezka"], z["sciezka"][: -len(".json")] + ".dostarczone")
        except OSError:  # prośbę zajął w tej chwili drugi odbiorca
            continue
        odebrane.append(z)
    return odebrane


def wiersz_wybudzenia(z: dict) -> str:
    """Jednowierszowy komunikat wybudzenia (zdarzenie systemowe, nie wiadomość Danaco Official)."""
    dane, nr = z["dane"], z["nr"]
    cel = D.shorten(dane.get("opis") or dane.get("zadanie"), D.LIST_GOAL_LIMIT)
    if z["rodzaj"] == "prosba":
        return (f"[danaco-agent] #{nr} {cel} potrzebuje: {skroc(bez_podpisu(z['tekst']), limit_powiadomienia())} "
                f"— odpowiedz agent_message {nr}")
    stan = {"blad": " z błędem", "zatrzymany": " (zatrzymany)"}.get(dane.get("stan"), "")
    return f"[danaco-agent] #{nr} {cel} zakończył{stan} — odbierz agent_result {nr}"


def zglos(tekst: str, sesja: str | None = None, nr: int | str | None = None) -> str:
    """Prośba podagenta do agenta głównego („potrzebuję decyzji”): plik w `prosby/` katalogu podagenta; budzi bezczynną
    sesję główną (czuwanie) albo trafia do niej przy najbliższym kroku. Sesję i numer daje środowisko procesu podagenta
    (`DANACO_PARENT_SESSION`, `DANACO_SUBAGENT_NUMBER`, ustawia je proces w tle)."""
    tekst = (tekst or "").strip()
    sesja = sesja or os.environ.get("DANACO_PARENT_SESSION", "")
    nr = nr or os.environ.get("DANACO_SUBAGENT_NUMBER", "")
    if os.environ.get("DANACO_SUBAGENT") != "1" or not sesja or not str(nr).isdigit():
        raise BladAgenta("Zgłoszenie do agenta głównego jest tylko dla podagenta w tle (brak DANACO_PARENT_SESSION "
                         "albo DANACO_SUBAGENT_NUMBER).")
    if not tekst:
        raise BladAgenta("Treść zgłoszenia jest pusta.")
    katalog = katalog_agenta(sesja, int(nr))
    if not os.path.isfile(os.path.join(katalog, "agent.json")):
        raise BladAgenta(f"Podagent #{nr} sesji {sesja} nie istnieje.")
    # Plik konta zlecającego (migawka `zmienne_konta` w środowisku procesu agenta): zgłoszenia wyłączone albo ich limit.
    if not ZK.wlaczona(ZK.BG_REQUESTS, brak=True):
        raise BladAgenta(f"Zgłoszenia do agenta głównego są wyłączone w pliku konta Danaco Official ({ZK.BG_REQUESTS}=0); "
                         "dokończ pracę w zakresie zlecenia, a pytanie opisz w raporcie.")
    limit_prosb = ZK.liczba(ZK.BG_REQUESTS_MAX, 0, 1, 1000)
    prosby = os.path.join(katalog, KATALOG_PROSB)
    utworz_katalog(prosby)
    with open(os.path.join(katalog, ".blokada"), "a", encoding="utf-8") as zamek:
        fcntl.flock(zamek, fcntl.LOCK_EX)
        if limit_prosb and len(os.listdir(prosby)) >= limit_prosb:
            raise BladAgenta(f"Limit {limit_prosb} zgłoszeń do agenta głównego wyczerpany (plik konta, {ZK.BG_REQUESTS_MAX}); "
                             "dokończ pracę w zakresie zlecenia, a pytanie opisz w raporcie.")
        numer = len(os.listdir(prosby)) + 1
        zapisz_json(os.path.join(prosby, f"{numer:04d}.json"), {"od": f"podagent #{nr}", "czas": teraz(), "czas_ts": time.time(),
                                                                "tekst": skroc(tekst, 2000)})
    return (f"Zgłoszenie #{numer} przekazane agentowi głównemu (sesja główna zostanie wybudzona). Odpowiedź przyjdzie jako "
            "wiadomość „od agent główny”; do tego czasu pracuj dalej w zakresie zlecenia albo zakończ turę z pytaniem.")


def czuwaj(sesja: str, zyje=lambda: True, limit_s: float = 86400.0, okres_s: float = OKRES_CZUWANIA_S,
           zbieranie_s: float = ZBIERANIE_S, odstep_s: float | None = None) -> str:
    """Czeka na zdarzenia agentów sesji i zwraca komunikat wybudzenia (pusty: nie ma czego czekać, czuwa już inny proces
    tej sesji, sesja się zakończyła albo minął limit). Jedno czuwanie na sesję (blokada `.czuwanie`); zdarzenia z okna
    `zbieranie_s` po pierwszym łączą się w jedno wybudzenie, a dwa wybudzenia dzieli co najmniej `odstep_s` (bez niego: plik konta,
    `DCC_BACKGROUND_AGENT_WAKEUP_INTERVAL_SECONDS`, brak = ODSTEP_WYBUDZEN_S). Plik konta może wyłączyć wybudzenia."""
    odstep_s = odstep_wybudzen() if odstep_s is None else odstep_s
    katalog = katalog_sesji(sesja)
    if not os.path.isdir(katalog) or not wybudzenia_wlaczone():
        return ""  # sesja bez podagentów: nie ma na co czekać (agent_run działa w turze, po niej Stop uruchomi czuwanie)
    zamek = open(os.path.join(katalog, ".czuwanie"), "a", encoding="utf-8")
    try:
        # Czuwanie zmarłego klienta (sesja wznowiona w nowym procesie) kończy się samo w OKRES_CZUWANIA_S: krótko czekamy na
        # zwolnienie blokady; żywe czuwanie tej sesji zostaje jedynym (nowe kończy się bez wybudzenia).
        termin_blokady = time.time() + 4 * okres_s + 0.5
        while True:
            try:
                fcntl.flock(zamek, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.time() > termin_blokady or not zyje():
                    return ""
                time.sleep(okres_s / 2)
        pamiec = PamiecCzuwania()
        znacznik = os.path.join(katalog, ZNACZNIK_WYBUDZENIA)
        granica = time.time() + limit_s
        while time.time() < granica and zyje():
            if zdarzenia_oczekujace(sesja, pamiec):
                try:
                    ostatnie = os.stat(znacznik).st_mtime
                except OSError:
                    ostatnie = 0.0
                termin = max(time.time() + zbieranie_s, ostatnie + odstep_s)
                while time.time() < termin and zyje():
                    time.sleep(min(okres_s, max(termin - time.time(), 0.01)))
                if not zyje():
                    return ""
                zdarzenia = odbierz_zdarzenia(sesja)
                if zdarzenia:
                    with open(znacznik, "w", encoding="utf-8") as plik:
                        plik.write(teraz())
                    opoznienia = [time.time() - t for t in (czas_zdarzenia(z) for z in zdarzenia) if t]
                    dziennik_hooka(sesja, "agenci-wybudzenie",
                                   f"{len(zdarzenia)} zdarzeń (#" + ", #".join(str(z["nr"]) for z in zdarzenia) + ")"
                                   + (f"; od zdarzenia {max(opoznienia):.2f} s" if opoznienia else ""))
                    return "\n".join(wiersz_wybudzenia(z) for z in zdarzenia)
                pamiec = PamiecCzuwania()
            time.sleep(okres_s)
        return ""
    finally:
        zamek.close()


def ostatnia_prosba(dane: dict) -> dict | None:
    """Ostatnia prośba podagenta do agenta głównego (dostarczona albo nie) — do komunikatów agent_result i agent_message."""
    try:
        katalog = os.path.join(katalog_agenta(dane["sesja"], dane["nr"]), KATALOG_PROSB)
        nazwy = sorted(n for n in os.listdir(katalog) if n.endswith((".json", ".dostarczone")))
    except (OSError, KeyError, TypeError, ValueError):
        return None
    return czytaj_json(os.path.join(katalog, nazwy[-1])) if nazwy else None


def czas_zdarzenia(z: dict) -> float | None:
    """Chwila zdarzenia (sekundy uniksowe): koniec tury podagenta albo zgłoszenie prośby."""
    if z["rodzaj"] == "prosba":
        return (czytaj_json(z["sciezka"][: -len(".json")] + ".dostarczone") or {}).get("czas_ts")
    try:
        return float(z["dane"].get("koniec_tury_ts") or 0) or sekundy(z["dane"].get("koniec"))
    except (TypeError, ValueError):
        return None


#: Limity skróconego wyniku (agent_result bez `full`) i jednowierszowego powiadomienia.
POWIADOMIENIE_MAKS = 160
WYNIK_MAKS_WIERSZY = 40
WYNIK_MAKS_ZNAKOW = 4000
#: Najwyżej tyle znaków wyniku w odpowiedzi agent_result z full=true (granica wyniku narzędzia MCP); całość zawsze w pliku.
FULL_RESULT_LIMIT = 10000


def pierwsze_zdanie(tekst, limit: int) -> str:
    """Pierwsze zdanie pierwszego niepustego wiersza (bez znaczników Markdown na początku), najwyżej `limit` znaków."""
    wiersz = next((w.strip().lstrip("#*-> `").strip() for w in str(tekst or "").splitlines() if w.strip().lstrip("#*-> `").strip()), "")
    zdanie = re.split(r"(?<=[.!?])\s", wiersz, maxsplit=1)[0]
    return skroc(zdanie, limit)


def skroc_wynik(tekst: str) -> tuple[str, bool]:
    """Wynik skrócony do WYNIK_MAKS_WIERSZY wierszy i WYNIK_MAKS_ZNAKOW znaków (początek; plik konta może je zmienić:
    `limity_wyniku`); drugi element: czy skrócono."""
    maks_wierszy, maks_znakow = limity_wyniku()
    wiersze = tekst.splitlines()
    skrocony = "\n".join(wiersze[:maks_wierszy])
    if len(skrocony) > maks_znakow:
        skrocony = skrocony[:maks_znakow]
    return skrocony, skrocony != tekst.rstrip("\n")


def plik_wyniku(dane: dict, tresc: str) -> str:
    """Zapisuje pełny wynik podagenta do pliku w katalogu agenta (0600) i zwraca jego ścieżkę."""
    sciezka = os.path.join(katalog_agenta(dane["sesja"], dane["nr"]), "wynik.txt")
    tymczasowy = f"{sciezka}.{os.getpid()}.nowy"
    with open(tymczasowy, "w", encoding="utf-8") as plik:
        plik.write(tresc)
    os.chmod(tymczasowy, 0o600)
    os.replace(tymczasowy, sciezka)
    return sciezka


def opis_agenta(dane: dict, z_wynikiem: bool = True, pelny: bool = False, *, z_zadaniem: bool | None = None,
                wiadomosc: str | None = None, wiadomosc_od: str = "agent główny") -> str:
    """Komunikat o agencie (`agent_run`, `agent_result`, `agent_message`, `agent_stop`): cel, zadanie, wiadomość,
    podagent, konto z limitem, proces, ostatni krok, wynik. `z_zadaniem` domyślnie jak `z_wynikiem`; `wiadomosc` to treść
    właśnie wysłanej wiadomości (pokazywana tylko w odpowiedzi `agent_message`)."""
    wiadomosci = [{"od": wiadomosc_od, "czas": teraz(), "tekst": wiadomosc}] if wiadomosc else []
    wiersze = [blok_naglowka(dane, kontekst_widoku(dane.get("sesja")), z_zadaniem=z_wynikiem if z_zadaniem is None else z_zadaniem,
                             wiadomosci=wiadomosci),
               f"ostatni krok: {dane.get('ostatni_krok') or '-'}"]
    if dane.get("rola") or dane.get("write_scope") or dane.get("budget_usd") or dane.get("effort"):
        koszt = f"{koszt_agenta(dane):.2f}" + (f" z {float(dane['budget_usd']):g}" if dane.get("budget_usd") else "") + " USD"
        wiersze.append(f"rola: {dane.get('rola_nazwa') or '-'}, effort: {dane.get('effort') or '-'}, "
                       f"max tur: {dane.get('max_turns') or '-'}, koszt: {koszt}")
        if dane.get("write_scope"):
            wiersze.append("zakres zapisu: " + ", ".join(dane["write_scope"]))
        if dane.get("worktree"):
            drzewo = dane["worktree"]
            wiersze.append(f"worktree: {drzewo['path']} (gałąź {drzewo['branch']}, od {str(drzewo['base'])[:10]})")
    prosba = ostatnia_prosba(dane)
    if prosba:
        wiersze.append(f"prośba do agenta głównego ({prosba.get('czas') or '-'}): {skroc(bez_podpisu(prosba.get('tekst')), PROSBA_MAKS)}")
    if dane.get("blad"):
        wiersze.append(f"błąd: {bez_podpisu(dane['blad'])}")
    if z_wynikiem and dane.get("wynik"):
        tresc = bez_podpisu(dane["wynik"])
        caly = pelny_wynik_dozwolony()  # plik konta: DCC_BACKGROUND_AGENT_RESULT_FULL_ALLOWED=0 — tylko wynik skrócony
        if pelny and caly:
            pokazany = tresc[:FULL_RESULT_LIMIT]
            wiersze += ["", "wynik:", pokazany]
            if len(tresc) > len(pokazany):
                try:
                    wiersze.append(f"[pokazano {len(pokazany)} z {len(tresc)} znaków; całość w pliku: {plik_wyniku(dane, tresc)}]")
                except (OSError, KeyError):
                    wiersze.append(f"[pokazano {len(pokazany)} z {len(tresc)} znaków]")
        else:
            skrocony, ucieto = skroc_wynik(tresc)
            maks_wierszy, maks_znakow = limity_wyniku()
            wiersze += ["", "wynik" + (f" (skrócony do {maks_wierszy} wierszy / {maks_znakow} znaków)" if ucieto else "") + ":", skrocony]
            if not caly:
                wiersze.append("Pełny wynik jest wyłączony dla agenta głównego w pliku konta (DCC_BACKGROUND_AGENT_RESULT_FULL_ALLOWED=0).")
                return "\n".join(wiersze)
            try:
                wiersze.append(f"Pełny wynik w pliku: {plik_wyniku(dane, tresc)}" + (" (albo agent_result z full=true)." if ucieto else "."))
            except (OSError, KeyError):
                wiersze.append("Pełny wynik: agent_result z full=true.")
    elif dane["stan"] in STANY_PRACY:
        wiersze.append("Praca trwa; wynik: agent_result z wait_s albo powiadomienie przy najbliższym kroku.")
    return "\n".join(wiersze)


# --- układ komunikatów: dane do widoku (konta, liczniki, wiadomości) ----------------------------------------------------------

def plik_stanu_kont() -> str:
    """Stan pomiaru limitów kont modelu (tylko ułamki wykorzystania, bez sekretów)."""
    return "/run/danaco-api-gateway/timeout-accounts.json"


def pliki_konfiguracji_kont() -> list[str]:
    """Kolejne źródła `labels` i `max_state_age_s`: jawna zmienna, kopia wdrożona, repozytorium konfiguracji."""
    jawny = os.environ.get("DANACO_ACCOUNTS_CONFIG", "").strip()
    return [p for p in (jawny, os.path.join(KORZEN, "danaco-server-config", "api-gateway", "timeout-accounts", "config.json")) if p]


def kontekst_widoku(sesja: str | None) -> dict:
    """Dane wspólne dla komunikatów: liczniki K (ta sesja) i M (serwer), stan i konfiguracja kont modelu."""
    pracuje = sum(1 for a in agenci_sesji(sesja) if a["stan"] in STANY_PRACY) if sesja else 0
    serwer, niepelne = RG.running_count(), False
    return {"sesja": pracuje, "serwer": serwer, "niepelne": niepelne,
            "stan_kont": czytaj_json(plik_stanu_kont(), {}), "konfig_kont": D.load_accounts_config(pliki_konfiguracji_kont())}


def wiadomosci_agenta(dane: dict, ile: int) -> list[dict]:
    """Ostatnie `ile` wiadomości ze skrzynki agenta (także odebrane), bez pierwszej, która jest samym zadaniem."""
    skrzynka = os.path.join(katalog_agenta(dane["sesja"], dane["nr"]), "skrzynka")
    try:
        nazwy = sorted(n for n in os.listdir(skrzynka) if n.endswith(".json") or n.endswith(".odebrane"))
    except OSError:
        return []
    wpisy = [w for w in (czytaj_json(os.path.join(skrzynka, n)) for n in nazwy) if isinstance(w, dict)]
    if wpisy and wpisy[0].get("tekst") == dane.get("zadanie"):
        wpisy = wpisy[1:]
    return wpisy[-ile:]


def blok_naglowka(dane: dict, kontekst: dict, z_zadaniem: bool, wiadomosci: list[dict] | None = None,
                  limit_tekstu: int | None = None) -> str:
    """Wiersze układu: cel, zadanie, wiadomość, podagent (liczniki, typ, stan), konto (limity, model), proces."""
    wiersze = [D.labeled("cel", dane.get("opis") or skroc(dane.get("zadanie"), 120) or "-")]
    if z_zadaniem:
        wiersze.append(D.task_item(dane.get("zadanie"), limit_tekstu))
    wiersze += [D.message_item(w, limit_tekstu) for w in (wiadomosci or [])]
    liczniki = D.counters_item(dane["nr"], kontekst["sesja"], kontekst["serwer"], kontekst["niepelne"])
    wiersze += [f"podagent: {liczniki} | typ: {dane['typ']} | stan: {NAZWY_STANOW.get(dane['stan'], dane['stan'])}",
                f"konto: {D.account_item(dane.get('konto_modelu'), kontekst['stan_kont'], kontekst['konfig_kont'])}"
                f" | model: {dane.get('model')} | konto systemowe: {dane.get('konto_systemowe')}",
                f"proces: w tle {dane.get('pid_runnera') or '-'}, Code CLI {dane.get('pid_procesu') or '-'}"
                f" | czas: {czas_trwania(dane)} | tur: {dane.get('tur')}"]
    return "\n".join(wiersze)


# --- proces w tle ------------------------------------------------------------------------------------------------------

class Przebieg:
    """Jedno uruchomienie procesu Code CLI (jedno konto modelu) z wiadomościami ze skrzynki."""

    def __init__(self, katalog: str, dane: dict, konfig: dict) -> None:
        self.katalog, self.dane, self.konfig = katalog, dane, konfig
        self.ostatnie_zdarzenie = time.time()
        self.wynik_tury: dict | None = None
        self.bylo_wynik = False
        self.zdarzen = 0
        self.stdin_zamkniete = False
        self.zatrzymano = False
        self.proces: subprocess.Popen | None = None
        self.blokada = threading.Lock()
        #: Koszt poprzednich uruchomień (wznowień): `total_cost_usd` Danaco Code CLI liczy tylko bieżący proces.
        self.koszt_bazowy = koszt_agenta(dane)

    def zapisz(self, **zmiany) -> None:
        with self.blokada:
            self.dane.update(zmiany)
            zapisz_json(os.path.join(self.katalog, "agent.json"), self.dane)
            RG.sync(registry_key(self.dane), self.dane)

    def czytaj_strumien(self) -> None:
        sciezka = os.path.join(self.katalog, "przebieg.jsonl")
        with open(sciezka, "a", encoding="utf-8") as przebieg:
            for linia in self.proces.stdout:
                przebieg.write(linia if linia.endswith("\n") else linia + "\n")
                przebieg.flush()
                self.ostatnie_zdarzenie = time.time()
                self.zdarzen += 1
                try:
                    zdarzenie = json.loads(linia)
                except ValueError:
                    continue
                rodzaj = zdarzenie.get("type")
                if rodzaj == "system" and zdarzenie.get("subtype") == "init":
                    self.zapisz(sesja_cli=zdarzenie.get("session_id") or self.dane.get("id"), sesja_zalozona=True)
                elif rodzaj in ("assistant", "user"):
                    opis = opis_zdarzenia(zdarzenie, 200)
                    if opis and rodzaj == "assistant":
                        self.zapisz(ostatni_krok=skroc(opis, 160), stan="pracuje")
                elif rodzaj == "result":
                    self.wynik_tury = zdarzenie
                    self.bylo_wynik = True
                    self.zapisz(wynik=str(zdarzenie.get("result") or ""), tur=int(self.dane.get("tur", 0)) + 1,
                                koniec_tury_ts=time.time(),
                                stan="gotowy" if not zdarzenie.get("is_error") else "blad",
                                blad=str(zdarzenie.get("result") or "") if zdarzenie.get("is_error") else "",
                                uzycie=zdarzenie.get("usage"), koszt_usd=zdarzenie.get("total_cost_usd"),
                                koszt_laczny_usd=round(self.koszt_bazowy + float(zdarzenie.get("total_cost_usd") or 0), 6))

    def wyslij_skrzynke(self) -> int:
        """Wiadomości ze skrzynki do standardowego wejścia procesu; zwraca liczbę przekazanych."""
        skrzynka = os.path.join(self.katalog, "skrzynka")
        przekazane = 0
        for nazwa in sorted(n for n in os.listdir(skrzynka) if n.endswith(".json")):
            sciezka = os.path.join(skrzynka, nazwa)
            wiadomosc_dane = czytaj_json(sciezka)
            if not wiadomosc_dane:
                continue
            tekst = wiadomosc_dane["tekst"]
            if wiadomosc_dane.get("od") not in (None, "agent główny"):
                tekst = f"[Wiadomość od {wiadomosc_dane['od']}]\n{tekst}"
            linia = json.dumps({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": tekst}]}},
                               ensure_ascii=False)
            self.proces.stdin.write(linia + "\n")
            self.proces.stdin.flush()
            # Wiadomość w przebiegu: strumień wyjściowy Code CLI nie powtarza wiadomości wejściowych, a podgląd ma je pokazywać.
            with open(os.path.join(self.katalog, "przebieg.jsonl"), "a", encoding="utf-8") as przebieg:
                przebieg.write(json.dumps({"type": "user", "zrodlo": "skrzynka", "message": {"role": "user", "content": [
                    {"type": "text", "text": tekst}]}}, ensure_ascii=False) + "\n")
            os.replace(sciezka, sciezka[: -len(".json")] + ".odebrane")
            przekazane += 1
            self.wynik_tury = None
            self.ostatnie_zdarzenie = time.time()
        if przekazane:
            try:
                os.remove(os.path.join(self.katalog, "powiadomiono"))  # nowa tura = nowe powiadomienie o jej końcu
            except OSError:
                pass
            self.zapisz(stan="pracuje", koniec=None)
        return przekazane

    def uruchom(self, wiersz: list[str], srodowisko: dict) -> tuple[int, str]:
        """Pracuje do zamknięcia wejścia przez bezczynność; zwraca (kod wyjścia, stderr)."""
        plik_bledow = os.path.join(self.katalog, "stderr.log")
        self.koszt_bazowy = koszt_agenta(self.dane)
        with open(plik_bledow, "w", encoding="utf-8") as bledy:
            self.proces = subprocess.Popen(wiersz, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=bledy, text=True,
                                           encoding="utf-8", errors="replace", env=srodowisko, cwd=self.dane.get("katalog_roboczy") or None, bufsize=1)
            self.zapisz(pid_procesu=self.proces.pid)
            watek = threading.Thread(target=self.czytaj_strumien, daemon=True)
            watek.start()
            konfig = self.konfig
            # Czas pracy i zamknięcie po bezczynności: z pliku konta zlecającego (agent.json), bez nich z agents.json.
            granica = time.time() + int(self.dane.get("czas_pracy_s") or konfig["czas_pracy_s"])
            bezczynnosc = float(self.dane.get("zamkniecie_po_bezczynnosci_s") or konfig["zamkniecie_po_bezczynnosci_s"])
            while self.proces.poll() is None:
                if os.path.exists(os.path.join(self.katalog, "zatrzymaj")) or time.time() > granica:
                    self.zatrzymano = os.path.exists(os.path.join(self.katalog, "zatrzymaj"))
                    self.proces.terminate()
                    break
                if not self.stdin_zamkniete:
                    try:
                        self.wyslij_skrzynke()
                    except (BrokenPipeError, OSError):
                        break
                    bezczynny = time.time() - self.ostatnie_zdarzenie > bezczynnosc
                    if self.bylo_wynik and self.wynik_tury is not None and bezczynny and not self.skrzynka_niepusta():
                        self.stdin_zamkniete = True
                        try:
                            self.proces.stdin.close()
                        except OSError:
                            pass
                time.sleep(0.4)
            try:
                kod = self.proces.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.proces.kill()
                kod = self.proces.wait()
            watek.join(timeout=5)
        with open(plik_bledow, encoding="utf-8", errors="replace") as bledy:
            return kod, bledy.read()

    def skrzynka_niepusta(self) -> bool:
        return any(n.endswith(".json") for n in os.listdir(os.path.join(self.katalog, "skrzynka")))


def dziennik(dane: dict, **pola) -> None:
    sciezka = os.path.join(baza(), "dziennik.jsonl")
    wiersz = {"czas": teraz(), "sesja": dane["sesja"], "nr": dane["nr"], "typ": dane["typ"], "miejsce": dane["miejsce"],
              "konto_systemowe": dane["konto_systemowe"], "uid": dane["uid"], "konto_modelu_sesji": dane.get("konto_modelu_sesji"), **pola}
    with open(sciezka, "a", encoding="utf-8") as plik:
        fcntl.flock(plik, fcntl.LOCK_EX)
        plik.write(json.dumps(wiersz, ensure_ascii=False) + "\n")
    os.chmod(sciezka, 0o600)


def budzet_wyczerpany(przebieg: Przebieg) -> bool:
    """Przed każdym uruchomieniem i wznowieniem: suma kosztu agenta wobec `budget_usd`; przekroczenie = stan „zatrzymany” (budżet)."""
    budzet = float(przebieg.dane.get("budget_usd") or 0)
    wydano = koszt_agenta(przebieg.dane)
    if not budzet or wydano < budzet:
        return False
    przebieg.zapisz(stan="zatrzymany", koniec=teraz(), powod_zatrzymania="budżet",
                    blad=f"budżet: wydano {wydano:.2f} z {budzet:g} USD; agent zatrzymany przed wznowieniem")
    dziennik(przebieg.dane, zdarzenie="budzet", koszt_usd=wydano, budzet_usd=budzet)
    return True


def wiersz_zespolu(wiersz: list[str], dane: dict) -> list[str]:
    """Flagi Danaco Code CLI z parametrów agenta: `--effort`, `--max-turns`, `--max-budget-usd` (pozostały budżet tego uruchomienia)."""
    flagi = {**FLAGI_RUNNERA, **(role_konfiguracja().get("runner_flags") or {})}
    wiersz = list(wiersz)
    if dane.get("effort"):
        wiersz = ustaw_flage(wiersz, flagi.get("effort", ""), str(dane["effort"]))
    if dane.get("max_turns"):
        wiersz = ustaw_flage(wiersz, flagi.get("max_turns", ""), str(int(dane["max_turns"])))
    if dane.get("budget_usd"):
        pozostalo = max(float(dane["budget_usd"]) - koszt_agenta(dane), 0.01)
        wiersz = ustaw_flage(wiersz, flagi.get("budget_usd", ""), f"{pozostalo:.2f}")
    return wiersz


def kolejnosc_kont_agenta(dane: dict, konta: list[str]) -> list[str]:
    """Kolejność prób kont modelu: bez konta sesji zlecającej (chyba że plik konta pozwala je współdzielić) i tylko konta dozwolone
    w pliku konta (`konta_modelu_dozwolone`, migawka z uruchomienia)."""
    wyklucz = [dane["konto_modelu_sesji"]] if dane.get("konto_modelu_sesji") and not dane.get("konto_sesji_wspolne") else None
    kolejnosc = KM.kolejnosc_prob(konta, wyklucz=wyklucz)
    dozwolone = dane.get("konta_modelu_dozwolone") or []
    return [k for k in kolejnosc if k in dozwolone] if dozwolone else kolejnosc


def zmienne_konta_agenta(dane: dict) -> dict[str, str]:
    """Migawka zmiennych pliku konta dla procesu agenta: tylko nazwy z `account_variables.DLA_AGENTA_W_TLE`."""
    zmienne = dane.get("zmienne_konta") if isinstance(dane.get("zmienne_konta"), dict) else {}
    return {k: str(v) for k, v in zmienne.items() if k in ZK.DLA_AGENTA_W_TLE}


PLACEHOLDER_SESSION_SUFFIX = "session"
SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def background_credential(placeholder: str, parent_session: str) -> str:
    """Token zastępczy procesu w tle z rolą i sesją nadrzędną (`<przedrostek>background-<sesja nadrzędna>`).

    Brama odczytuje rolę `background` i sesję nadrzędną z poświadczenia (atrybucja i podgląd drzewa sesji); konto modelu
    wybiera pula bramy, bez dziedziczenia konta sesji zlecającej. Token o innej postaci zostaje bez zmian (rola background)."""
    if not placeholder.endswith(PLACEHOLDER_SESSION_SUFFIX) or not SESSION_ID_PATTERN.match(parent_session or ""):
        return placeholder
    return placeholder[:-len(PLACEHOLDER_SESSION_SUFFIX)] + "background-" + parent_session


def runner(katalog: str) -> int:
    konfig = konfiguracja()
    dane = czytaj_json(os.path.join(katalog, "agent.json"))
    if not dane:
        print(f"brak {katalog}/agent.json", file=sys.stderr)
        return 2
    dane["pid_runnera"] = os.getpid()
    przebieg = Przebieg(katalog, dane, konfig)
    przebieg.zapisz(stan="uruchamianie", koniec=None, blad="")
    program = konfig["polecenie_code_cli"]
    try:
        _, _, konta = KM.polecenie_miejsca(dane["miejsce"], dane["model"], program)
        kolejnosc = kolejnosc_kont_agenta(dane, konta)
        if not kolejnosc:
            raise RuntimeError("profil podagenta nie ma kont modelu (konta.json)" if not dane.get("konta_modelu_dozwolone")
                               else "żadne konto modelu dozwolone w pliku konta (DCC_BACKGROUND_AGENT_MODEL_ACCOUNTS_ALLOWED) "
                                    "nie jest dostępne dla profilu podagenta")
        utworz_katalog(os.path.join(baza(), "profil-cli"))
        wstrzymane: list[str] = []
        while przebieg.skrzynka_niepusta():
            if budzet_wyczerpany(przebieg):
                return 0
            wykonano = False
            # Jedyna droga do modelu to brama API: proces podagenta dostaje adres lokalny bramy i token zastępczy, a wybór konta
            # i prawdziwy token zostają w bramie. Bez bramy podagent nie startuje (nie ma przejścia na tokeny kont).
            proxy = KM.srodowisko_proxy(konfig) if KM.ustawienia_proxy(konfig) else None
            if proxy:
                wiersz, srodowisko, _ = KM.polecenie_miejsca(dane["miejsce"], dane["model"], program)
                srodowisko.update(zmienne_konta_agenta(dane))
                wznowienie = bool(dane.get("sesja_zalozona"))
                wiersz += ["--resume", dane["sesja_cli"]] if wznowienie else ["--session-id", dane["id"]]
                wiersz = wiersz_zespolu(wiersz, przebieg.dane)
                if srodowisko.get(ZMIENNA_ORKIESTRACJI) == "1":
                    srodowisko.update(dane.get("srodowisko_orkiestratora") or {})
                srodowisko = {k: v for k, v in srodowisko.items() if k not in KM.ZMIENNE_AUTORYZACJI}
                srodowisko.pop("ANTHROPIC_CUSTOM_HEADERS", None)
                srodowisko.update(proxy, CLAUDE_CONFIG_DIR=os.path.join(baza(), "profil-cli"),
                                  DANACO_SUBAGENT="1", DANACO_SUBAGENT_NUMBER=str(dane["nr"]), DANACO_PARENT_SESSION=dane["sesja"],
                                  DANACO_WORK_DEFAULT_LOCKS=dane.get("blokady", ""), DANACO_MODEL_ACCOUNT="gateway",
                                  DANACO_PARENT_STATE=dane.get("stan_zlecajacej") or "")
                # Rola background i sesja nadrzędna w poświadczeniu (nie w nagłówkach); konto modelu wybiera pula bramy.
                srodowisko["CLAUDE_CODE_OAUTH_TOKEN"] = background_credential(proxy["CLAUDE_CODE_OAUTH_TOKEN"], str(dane["sesja"]))
                if dane.get("write_scope"):
                    srodowisko["DANACO_WRITE_SCOPE"] = json.dumps(dane["write_scope"], ensure_ascii=False)
                przebieg.zapisz(konto_modelu="gateway", stan="pracuje")
                przebieg.bylo_wynik, przebieg.wynik_tury, przebieg.stdin_zamkniete = False, None, False
                kod, bledy = przebieg.uruchom(wiersz, srodowisko)
                dziennik(przebieg.dane, zdarzenie="przebieg", konto_modelu="gateway", wyklucz=dane.get("konto_modelu_sesji"),
                         wznowienie=wznowienie, pid_procesu=przebieg.dane.get("pid_procesu"), kod=kod,
                         pid_runnera=os.getpid(), kolejnosc_prob=["gateway"])
                if przebieg.zatrzymano:
                    przebieg.zapisz(stan="zatrzymany", koniec=teraz())
                    return 0
                rodzaj = KM.rodzaj_bledu(types.SimpleNamespace(
                    returncode=kod, stderr=bledy, stdout=json.dumps(przebieg.wynik_tury) if przebieg.wynik_tury else ""))
                if rodzaj is None and (kod == 0 or przebieg.bylo_wynik):
                    wykonano = True
                else:
                    wstrzymane.append(f"gateway: {rodzaj or f'kod {kod}'}")
            else:
                wstrzymane.append("gateway: wyłączona lub nie odpowiada")
            if not wykonano:
                raise RuntimeError("żadne konto modelu nie odpowiada (" + "; ".join(wstrzymane) + ")")
            if not przebieg.skrzynka_niepusta():
                przebieg.zapisz(koniec=teraz())
                time.sleep(0.7)  # wiadomość dopisana tuż przed końcem nie ginie: pętla sprawdza skrzynkę jeszcze raz
        # Tura zakończona; kolejna wiadomość wznawia sesję Code CLI (`agent_message` uruchamia nowy proces w tle).
        return 0
    except Exception as blad:  # noqa: BLE001 - każdy błąd kończy agenta stanem „błąd” z przyczyną
        przebieg.zapisz(stan="blad", blad=skroc(f"{blad.__class__.__name__}: {blad}", 500), koniec=teraz())
        dziennik(przebieg.dane, zdarzenie="blad", blad=skroc(str(blad), 300))
        return 1


# --- wejście z wiersza poleceń (hook, diagnostyka) --------------------------------------------------------------------

def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "runner":
        return runner(argv[2])
    polecenia = {"lista": lambda s, *a: lista_tekst(s),
                 "podglad": lambda s, nr, *a: podglad_tekst(s, int(nr)),
                 "napisz": lambda s, nr, *a: opis_agenta(wiadomosc(s, int(nr), " ".join(a)), False, wiadomosc=" ".join(a), wiadomosc_od="Danaco Official"),
                 "zatrzymaj": lambda s, nr, *a: opis_agenta(zatrzymaj(s, int(nr)), False),
                 "wynik": lambda s, nr, *a: opis_agenta(wynik(s, int(nr), 0))}
    if len(argv) < 3 or argv[1] not in polecenia:
        print("Użycie: background_agents.py runner <katalog> | lista|podglad|napisz|zatrzymaj|wynik <sesja> [nr [treść]]", file=sys.stderr)
        return 2
    try:
        print(polecenia[argv[1]](*argv[2:]))
    except BladAgenta as blad:
        print(blad, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
