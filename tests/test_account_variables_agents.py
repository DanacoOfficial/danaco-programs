"""Zmienne pliku konta (wykaz danaco-code-cli-config/variables/code-cli-variables.json) w serwerze agentów w tle: agent główny zarządza agentami
w tle i orkiestratorem.

Uruchomienie: python3 tests/test_account_variables_agents.py. Stan agentów leży w katalogu tymczasowym (podmiana `baza`); proces w tle
i Code CLI nie są uruchamiane. Każdy test ustawia zmienne pliku konta w środowisku procesu (jak sesja zlecająca) i sprawdza skutek;
bez zmiennych zachowanie jest dotychczasowe (pozostałe testy `test_agents.py`).
"""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

KORZEN = Path(__file__).resolve().parents[2]
MCP = KORZEN / "danaco-mcp-programs-config"
SKRYPTY = KORZEN / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
sys.dont_write_bytecode = True
sys.path[:0] = [str(MCP), str(SKRYPTY)]

import account_variables as ZK  # noqa: E402
import agent_registry as RG  # noqa: E402
import background_agents as A  # noqa: E402
import state as S  # noqa: E402

URUCHAMIANIE = {"DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED": "1", "DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_MODE": "1"}


def bez_zmiennych_konta() -> dict:
    """Środowisko procesu bez zmiennych Danaco plików kont (test nie dziedziczy wartości z sesji, w której go uruchomiono)."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("DANACO_CODE_CLI_", "DCC_"))}


class MagazynProbny:
    """Mock magazynu trybów hooka dla zgody `/zespol-zgoda-on` (bez prawdziwego katalogu stanu)."""

    def __init__(self, *argumenty) -> None:
        self.wpisy: list[dict] = []

    def blokada(self):
        return contextlib.nullcontext()

    def wczytaj(self, sesja: str) -> dict:
        return {}

    def zapisz(self, *argumenty) -> None:
        return None

    def dopisz(self, wpis: dict) -> None:
        self.wpisy.append(wpis)


class Baza(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.path.join(self.tmp.name, "projekt")
        os.makedirs(self.cwd)
        self.stare = (A.baza, A.konto_systemowe, A.blokady_dla_podagenta, A.czekaj_na_konto, A.uruchom_runner, A.katalog_stanu_zlecajacej,
                      A.katalog_sesji_glownej, A.kontekst_widoku, A.dziennik_hooka)
        A.baza = lambda konto=None: os.path.join(self.tmp.name, "agenci")
        A.konto_systemowe = lambda: "danaco-official"
        A.blokady_dla_podagenta = lambda sesja: ("sleep", "test")
        A.czekaj_na_konto = lambda sesja, nr, limit: A.wczytaj(sesja, nr)
        A.uruchom_runner = lambda katalog: os.getpid()
        A.katalog_stanu_zlecajacej = lambda: ""
        A.katalog_sesji_glownej = lambda sesja: ""
        A.kontekst_widoku = lambda sesja: {"sesja": 0, "serwer": 0, "niepelne": False, "stan_kont": {}, "konfig_kont": {}}
        A.dziennik_hooka = lambda sesja, zdarzenie, opis: None
        self.stary_rejestr = RG.registry_dir
        RG.registry_dir = lambda: os.path.join(self.tmp.name, "rejestr")
        self.srodowisko = mock.patch.dict(os.environ, URUCHAMIANIE, clear=False)
        self.srodowisko.start()
        for nazwa in [k for k in os.environ if k.startswith("DCC_") or (k.startswith("DANACO_CODE_CLI_") and k not in URUCHAMIANIE)
                      or k in ("DANACO_SUBAGENT", "CLAUDE_CODE_SESSION_ID")]:
            os.environ.pop(nazwa)

    def tearDown(self) -> None:
        self.srodowisko.stop()
        RG.registry_dir = self.stary_rejestr
        (A.baza, A.konto_systemowe, A.blokady_dla_podagenta, A.czekaj_na_konto, A.uruchom_runner, A.katalog_stanu_zlecajacej,
         A.katalog_sesji_glownej, A.kontekst_widoku, A.dziennik_hooka) = self.stare
        self.tmp.cleanup()

    def konto(self, **zmienne: str) -> None:
        os.environ.update(zmienne)

    def start(self, sesja: str = "s1", typ: str = "ogolny", zadanie: str = "zadanie testowe", **parametry) -> dict:
        parametry.setdefault("katalog_roboczy", self.cwd)
        return A.uruchom(sesja, typ, zadanie, czekaj_s=0, **parametry)

    def odmowa(self, wzor: str, **parametry) -> None:
        with self.assertRaisesRegex(A.BladAgenta, wzor):
            self.start(**parametry)

    def agent(self, sesja: str, nr: int, **pola) -> str:
        katalog = A.katalog_agenta(sesja, nr)
        os.makedirs(os.path.join(katalog, "skrzynka"), exist_ok=True)
        dane = {"nr": nr, "id": f"id-{nr}", "sesja": sesja, "typ": "ogolny", "miejsce": "m", "model": "claude-sonnet-5-5",
                "opis": "opis", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(), "koniec": None, "konto_systemowe": "x",
                "uid": os.getuid(), "konto_modelu": "account-2", "konto_modelu_sesji": "account-3", "ostatni_krok": "", "wynik": "",
                "blad": "", "tur": 0, "pid_runnera": os.getpid(), "pid_procesu": None, "sesja_zalozona": True}
        dane.update(pola)
        A.zapisz_json(os.path.join(katalog, "agent.json"), dane)
        return katalog


class UruchamianieTests(Baza):
    def test_bez_zmiennych_start_jak_dotad(self) -> None:
        dane = self.start()
        self.assertEqual((dane["typ"], dane["effort"], dane["max_turns"], dane["budget_usd"]), ("ogolny", "", 0, 0))
        self.assertEqual(dane["zmienne_konta"], {})
        self.assertNotIn("czas_pracy_s", dane)

    def test_rodzaje_dozwolone_i_domyslny(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_FILTER_ENABLED="1", DCC_BACKGROUND_AGENT_TYPES_ALLOWED="rozpoznanie,planowanie",
                   DCC_BACKGROUND_AGENT_DEFAULT_TYPE="rozpoznanie")
        self.odmowa(r"rodzaj agenta 'wykonawca' niedozwolony.*DCC_BACKGROUND_AGENT_TYPES_ALLOWED", typ="wykonawca")
        self.assertEqual(A.uruchom("s1", "", "zadanie", katalog_roboczy=self.cwd, czekaj_s=0)["typ"], "rozpoznanie")
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_FILTER_ENABLED"] = "0"  # głowa 0: członkowie nie działają
        self.assertEqual(self.start(typ="wykonawca")["typ"], "wykonawca")

    def test_role_dozwolone_i_obowiazkowe(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_ROLES_FILTER_ENABLED="1", DCC_BACKGROUND_AGENT_ROLES_ALLOWED="researcher",
                   DCC_BACKGROUND_AGENT_ROLE_REQUIRED="1")
        self.odmowa(r"wymaga roli zespołu")
        self.odmowa(r"rola 'controller' niedozwolona", typ="", role="controller")
        self.assertEqual(self.start(typ="", role="researcher")["rola"], "researcher")

    def test_effort_najwyzszy_i_domyslny(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_EFFORT_MAX="medium",
                   DCC_BACKGROUND_AGENT_EFFORT_DEFAULT="low")
        self.odmowa(r"effort 'high' powyżej najwyższego dozwolonego 'medium'.*DCC_BACKGROUND_AGENT_EFFORT_MAX", effort="high")
        self.assertEqual(self.start()["effort"], "low")
        self.assertEqual(self.start(effort="medium")["effort"], "medium")

    def test_tury_i_budzet(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_TURNS_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_TURNS_MAX="50",
                   DCC_BACKGROUND_AGENT_TURNS_DEFAULT="20", DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_LIMIT_ENABLED="1",
                   DCC_BACKGROUND_AGENT_BUDGET_MAX_USD="5")
        self.odmowa(r"max_turns 60 powyżej limitu 50", max_turns=60)
        self.odmowa(r"budget_usd 9 USD powyżej limitu 5 USD", budget_usd=9)
        dane = self.start()
        self.assertEqual((dane["max_turns"], dane["budget_usd"]), (20, 5.0))  # bez budżetu w zleceniu: budżet najwyższy
        os.environ.pop("DCC_BACKGROUND_AGENT_BUDGET_MAX_USD")
        self.konto(DCC_BACKGROUND_AGENT_BUDGET_REQUIRED="1")
        self.odmowa(r"wymaga budżetu.*DCC_BACKGROUND_AGENT_BUDGET_REQUIRED")
        self.assertEqual(self.start(budget_usd=2)["budget_usd"], 2.0)

    def test_limity_sesji_laczny_rodzaju_i_koszt(self) -> None:
        self.agent("s9", 1, typ="weryfikator", koszt_laczny_usd=3.0)
        self.agent("s9", 2, typ="ogolny", stan="gotowy", koszt_laczny_usd=4.5)
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_TYPE_LIMITS_ENABLED="1", DCC_BACKGROUND_AGENT_VERIFIER_RUNNING_MAX="1")
        self.odmowa(r"pracuje już 1 agentów rodzaju weryfikator", sesja="s9", typ="weryfikator")
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENTS_COST_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENTS_SESSION_COST_MAX_USD="7")
        self.odmowa(r"wydali już 7.50 USD \(limit sesji 7 USD\)", sesja="s9")
        os.environ["DCC_BACKGROUND_AGENTS_SESSION_COST_MAX_USD"] = "100"
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENTS_TOTAL_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENTS_SESSION_TOTAL_MAX="2")
        self.odmowa(r"uruchomiła już 2 agentów w tle \(limit łączny 2\)", sesja="s9")
        self.assertEqual(self.start(sesja="inna")["nr"], 1)  # limity dotyczą jednej sesji

    def test_tresc_zlecenia(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_TASK_SIZE_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_TASK_MIN_CHARS="30",
                   DCC_BACKGROUND_AGENT_TASK_MAX_CHARS="60", DCC_BACKGROUND_AGENT_DESCRIPTION_REQUIRED="1")
        self.odmowa(r"zadanie ma 15 znaków, najmniej 30", zadanie="zadanie krótkie", opis="cel")
        self.odmowa(r"najwyżej 60", zadanie="x" * 61, opis="cel")
        self.odmowa(r"wymaga krótkiego opisu", zadanie="z" * 40)
        self.assertEqual(self.start(zadanie="z" * 40, opis="cel")["nr"], 1)

    def test_zakres_zapisu_obowiazkowy(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_WRITE_SCOPE_REQUIRED_ENABLED="1",
                   DCC_BACKGROUND_AGENT_WRITE_SCOPE_EXEMPT_TYPES="rozpoznanie", DCC_BACKGROUND_AGENT_WRITE_SCOPE_MAX_PATHS="1")
        self.odmowa(r"agent rodzaju ogolny wymaga zakresu zapisu")
        self.assertEqual(self.start(typ="rozpoznanie")["typ"], "rozpoznanie")
        a, b = os.path.join(self.cwd, "a"), os.path.join(self.cwd, "b")
        self.odmowa(r"write_scope ma 2 ścieżek, najwyżej 1", write_scope=[a, b])
        self.assertEqual(self.start(write_scope=[a])["write_scope"], [os.path.realpath(a)])

    def test_worktree_zakaz_i_obowiazek(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_POLICY_ENABLED="1", DCC_BACKGROUND_AGENT_WORKTREE_FORBIDDEN="1")
        self.odmowa(r"worktree\) jest wyłączone", worktree=True)
        os.environ["DCC_BACKGROUND_AGENT_WORKTREE_FORBIDDEN"] = "0"
        self.konto(DCC_BACKGROUND_AGENT_WORKTREE_FORCED_TYPES="wykonawca")
        self.odmowa(r"worktree wymaga repozytorium git", typ="wykonawca")  # obowiązek: start z worktree (katalog bez gita)
        self.assertIsNone(self.start(typ="ogolny")["worktree"])

    def test_katalog_roboczy_w_katalogu_sesji(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_WORKDIR_CONFINE_ENABLED="1")
        wewnatrz = os.path.join(self.cwd, "pod")
        os.makedirs(wewnatrz)
        with mock.patch.object(A.os, "getcwd", return_value=self.cwd):
            self.odmowa(r"leży poza katalogiem sesji zlecającej", katalog_roboczy=self.tmp.name)
            self.assertEqual(self.start(katalog_roboczy=wewnatrz)["katalog_roboczy"], wewnatrz)

    def test_zgoda_wymagana_dla_rodzaju(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_CONSENT_REQUIRED_ENABLED="1", DCC_BACKGROUND_AGENT_CONSENT_TYPES="orkiestrator")
        with mock.patch.object(S, "Magazyn", MagazynProbny), mock.patch.object(S, "zuzyj_zgode", return_value=None):
            self.odmowa(r"rodzaju orkiestrator wymaga zgody Danaco Official.*/zespol-zgoda-on", typ="orkiestrator")
            self.assertEqual(self.start(typ="ogolny")["typ"], "ogolny")  # rodzaj spoza listy: bez zgody
        with mock.patch.object(S, "Magazyn", MagazynProbny), mock.patch.object(S, "zuzyj_zgode", return_value=0):
            self.assertEqual(self.start(typ="orkiestrator")["typ"], "orkiestrator")

    def test_parametry_procesu_i_migawka_dla_agenta(self) -> None:
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_RUNTIME_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_RUNTIME_SECONDS="600",
                   DCC_BACKGROUND_AGENT_IDLE_CLOSE_SECONDS="30", DANACO_CODE_CLI_BACKGROUND_AGENT_MODEL_ACCOUNTS_FILTER_ENABLED="1",
                   DCC_BACKGROUND_AGENT_MODEL_ACCOUNTS_ALLOWED="account-1,account-4", DCC_BACKGROUND_AGENT_SESSION_ACCOUNT_SHARED="1",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENY_ENABLED="1", DCC_BACKGROUND_AGENT_TOOLS_DENIED="WebFetch",
                   DANACO_CODE_CLI_MAIN_AGENT_TOOLS_DENY_ENABLED="1", DCC_MAIN_AGENT_TOOLS_DENIED="Bash")
        dane = self.start()
        self.assertEqual((dane["czas_pracy_s"], dane["zamkniecie_po_bezczynnosci_s"]), (600, 30))
        self.assertEqual((dane["konta_modelu_dozwolone"], dane["konto_sesji_wspolne"]), (["account-1", "account-4"], True))
        # Do procesu agenta trafiają tylko zasady agentów w tle, nie zasady agenta głównego.
        self.assertEqual(dane["zmienne_konta"], {"DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENY_ENABLED": "1",
                                                 "DCC_BACKGROUND_AGENT_TOOLS_DENIED": "WebFetch"})
        self.assertEqual(A.zmienne_konta_agenta({**dane, "zmienne_konta": {**dane["zmienne_konta"], "PATH": "/zly"}}),
                         dane["zmienne_konta"])
        # Konto modelu wybiera pula bramy API (plan 4.2 G2–G4): proces w tle dostaje wyłącznie zmienne procesu w tle.
        tlo = A.srodowisko_procesu_w_tle({**dane, "nr": 7, "typ": "ogolny", "blokady": "sleep", "write_scope": ["/x"]})
        self.assertEqual((tlo["DANACO_SUBAGENT"], tlo["DANACO_SUBAGENT_NUMBER"], tlo["DANACO_WORK_DEFAULT_LOCKS"], tlo["DANACO_MODEL_ACCOUNT"]),
                         ("1", "7", "sleep", "gateway"))
        self.assertEqual(tlo["DCC_BACKGROUND_AGENT_TOOLS_DENIED"], "WebFetch")
        self.assertNotIn("DCC_MAIN_AGENT_TOOLS_DENIED", tlo)
        self.assertFalse(hasattr(A, "kolejnosc_kont_agenta"))


class ZasadyZPlikowTrybowTests(Baza):
    """Wartości dotąd tylko w agents.json i limits.json, teraz z pliku konta (decyzja Danaco Official 19.10.2026)."""

    def test_okno_startow_naraz(self) -> None:
        self.assertEqual(A.konfiguracja()["okno_naraz_s"], 60)
        self.konto(DCC_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS="300")
        self.assertEqual(A.konfiguracja()["okno_naraz_s"], 300)
        self.konto(DCC_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS="0")  # spoza zakresu = agents.json
        self.assertEqual(A.konfiguracja()["okno_naraz_s"], 60)

    def test_budzet_zespolu(self) -> None:
        self.assertEqual(A.budzet_zespolu("t1"), 30.0)
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENTS_TEAM_BUDGET_ENABLED="1", DCC_BACKGROUND_AGENTS_TEAM_BUDGET_USD="12")
        self.assertEqual(A.budzet_zespolu("t1"), 12.0)
        sesja = os.path.join(self.tmp.name, "sesja")
        os.makedirs(sesja)
        with open(os.path.join(sesja, "zespol.json"), "w", encoding="utf-8") as plik:
            json.dump({"budget_usd": 7}, plik)
        A.katalog_sesji_glownej = lambda s: sesja  # /zespol z budżetem ma pierwszeństwo
        self.assertEqual(A.budzet_zespolu("t1"), 7.0)


class WiadomosciIWidokiTests(Baza):
    def test_limity_wiadomosci_i_wznowien_dla_agenta_glownego(self) -> None:
        self.agent("w1", 1, stan="gotowy", pid_runnera=None, wznowien=2)
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_RESUME_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_RESUME_MAX="2")
        with self.assertRaisesRegex(A.BladAgenta, r"wznawiany 2 razy \(limit 2\)"):
            A.wiadomosc("w1", 1, "dalej", "agent główny")
        self.assertTrue(A.wiadomosc("w1", 1, "od Danaco Official", "Danaco Official")["_wznowiony"])  # Danaco Official bez limitu
        self.assertEqual(A.czytaj_json(os.path.join(A.katalog_agenta("w1", 1), "agent.json"))["wznowien"], 3)
        self.agent("w1", 2)  # pracujący: wiadomość bez wznowienia
        A.dopisz_wiadomosc(A.katalog_agenta("w1", 2), "agent główny", "zadanie")
        self.konto(DCC_BACKGROUND_AGENT_MESSAGES_MAX="1")
        A.wiadomosc("w1", 2, "pierwsza", "agent główny")
        with self.assertRaisesRegex(A.BladAgenta, r"dostał już 1 wiadomości \(limit 1\)"):
            A.wiadomosc("w1", 2, "druga", "agent główny")

    def test_koszt_sesji_blokuje_wznowienie(self) -> None:
        self.agent("w2", 1, stan="gotowy", pid_runnera=None, koszt_laczny_usd=12.0)
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENTS_COST_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENTS_SESSION_COST_MAX_USD="10")
        with self.assertRaisesRegex(A.BladAgenta, r"limit sesji 10 USD"):
            A.wiadomosc("w2", 1, "dalej", "agent główny")

    def test_powiadomienia_wylaczone_i_dlugosc(self) -> None:
        self.agent("p1", 1, stan="gotowy", koniec=A.teraz(), wynik="Pierwsze zdanie wyniku jest dość długie i ma ciąg dalszy. Drugie.")
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED="0")
        self.assertEqual(A.powiadomienia("p1"), "")
        self.assertEqual(A.czuwaj("p1", limit_s=0.2), "")
        self.assertFalse(A.wybudzenia_wlaczone())
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED"] = "1"
        self.konto(DCC_BACKGROUND_AGENT_NOTIFICATION_MAX_CHARS="40", DCC_BACKGROUND_AGENT_WAKEUP_INTERVAL_SECONDS="120")
        self.assertEqual((A.limit_powiadomienia(), A.odstep_wybudzen()), (40, 120.0))
        tekst = A.powiadomienia("p1")
        self.assertIn("zakończył: Pierwsze zdanie wyniku jest dość długie…;", tekst)
        self.konto(DCC_BACKGROUND_AGENT_WAKEUP_ENABLED="0")
        self.assertFalse(A.wybudzenia_wlaczone())

    def test_bez_zmiennych_powiadomienia_jak_dotad(self) -> None:
        self.assertEqual((A.limit_powiadomienia(), A.odstep_wybudzen(), A.wybudzenia_wlaczone()), (160, 5.0, True))
        self.assertEqual(A.limity_wyniku(), (40, 4000))
        self.assertTrue(A.pelny_wynik_dozwolony())
        self.assertEqual(A.podglad_konta(), (None, 300))
        self.assertIsNone(A.narzedzia_agenta_glownego())

    def test_wynik_skrocony_i_bez_pelnego(self) -> None:
        wynik = "\n".join(f"wiersz {i}" for i in range(30))
        self.agent("r1", 1, stan="gotowy", koniec=A.teraz(), wynik=wynik)
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_SIZE_LIMIT_ENABLED="1", DCC_BACKGROUND_AGENT_RESULT_MAX_LINES="5",
                   DCC_BACKGROUND_AGENT_RESULT_FULL_ALLOWED="0")
        tekst = A.opis_agenta(A.wczytaj("r1", 1), True, pelny=True)
        self.assertIn("skrócony do 5 wierszy", tekst)
        self.assertNotIn("wiersz 5", tekst)
        self.assertNotIn("Pełny wynik w pliku", tekst)
        self.assertIn("DCC_BACKGROUND_AGENT_RESULT_FULL_ALLOWED=0", tekst)

    def test_podglad_kroki_i_dlugosc(self) -> None:
        katalog = self.agent("v1", 1)
        with open(os.path.join(katalog, "przebieg.jsonl"), "w", encoding="utf-8") as plik:
            for i in range(6):
                plik.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": f"krok {i} " + "x" * 200}]}}) + "\n")
        self.konto(DANACO_CODE_CLI_BACKGROUND_AGENT_PREVIEW_DETAIL_ENABLED="1", DCC_BACKGROUND_AGENT_PREVIEW_STEPS="2",
                   DCC_BACKGROUND_AGENT_PREVIEW_STEP_CHARS="50")
        tekst = A.podglad_tekst("v1", 1)
        self.assertIn("Ostatnie kroki (2 z 6)", tekst)
        self.assertNotIn("krok 3", tekst)
        self.assertTrue(all(len(w) < 70 for w in tekst.splitlines() if w.startswith("- pisze: krok")))

    def test_zgloszenia_wylaczone_i_limit(self) -> None:
        self.agent("z1", 1)
        podagent = {"DANACO_SUBAGENT": "1", "DANACO_PARENT_SESSION": "z1", "DANACO_SUBAGENT_NUMBER": "1"}
        with mock.patch.dict(os.environ, {**podagent, "DANACO_CODE_CLI_BACKGROUND_AGENT_REQUESTS_ENABLED": "0"}):
            with self.assertRaisesRegex(A.BladAgenta, r"wyłączone w pliku konta"):
                A.zglos("pytanie")
        with mock.patch.dict(os.environ, {**podagent, "DCC_BACKGROUND_AGENT_REQUESTS_MAX": "1"}):
            self.assertIn("Zgłoszenie #1", A.zglos("pierwsze"))
            with self.assertRaisesRegex(A.BladAgenta, r"Limit 1 zgłoszeń"):
                A.zglos("drugie")


class OrkiestratorIAgentGlownyTests(Baza):
    def test_srodowisko_orkiestratora(self) -> None:
        self.assertNotIn("CLAUDE_CODE_SUBAGENT_MODEL", A.srodowisko_orkiestratora())
        self.konto(DANACO_CODE_CLI_WORKFLOW_HELPERS_MODEL_FORCE_ENABLED="1", DCC_WORKFLOW_HELPERS_MODEL="claude-opus-4-8",
                   DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_WORKFLOWS_ENABLED="0", DANACO_CODE_CLI_WORKFLOW_HELPERS_TOOLS_DENY_ENABLED="1",
                   DCC_WORKFLOW_HELPERS_TOOLS_DENIED="Bash", DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_MESSAGES_ENABLED="0")
        srodowisko = A.srodowisko_orkiestratora()
        self.assertEqual((srodowisko["CLAUDE_CODE_SUBAGENT_MODEL"], srodowisko["CLAUDE_CODE_SUBAGENT_MODEL_FORCE"],
                          srodowisko["CLAUDE_CODE_DISABLE_WORKFLOWS"]), ("claude-opus-4-8", "1", "1"))
        for nazwa in [n for n in ZK.DLA_ORKIESTRATORA if n in os.environ]:
            self.assertEqual(srodowisko[nazwa], os.environ[nazwa])
        dane = self.start(typ="orkiestrator")
        self.assertEqual(dane["srodowisko_orkiestratora"]["DCC_WORKFLOW_HELPERS_TOOLS_DENIED"], "Bash")

    def test_narzedzia_serwera_dla_agenta_glownego(self) -> None:
        wejscie = "\n".join(json.dumps(m) for m in (
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "agent_run", "arguments": {"task": "x"}}})) + "\n"
        env = {**bez_zmiennych_konta(), "DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_FILTER_ENABLED": "1",
               "DCC_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED": "agent_result,agent_message"}
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents.py")], input=wejscie, capture_output=True, text=True,
                               env=env, check=True, timeout=60)
        odpowiedzi = {json.loads(w)["id"]: json.loads(w) for w in wynik.stdout.splitlines()}
        self.assertEqual(len(odpowiedzi[2]["result"]["tools"]), 4)  # lista pełna (składanie profili)
        self.assertTrue(odpowiedzi[3]["result"]["isError"])
        self.assertIn("agent_run jest wyłączone dla agenta głównego", odpowiedzi[3]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
