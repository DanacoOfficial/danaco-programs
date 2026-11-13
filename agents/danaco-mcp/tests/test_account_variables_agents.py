# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zmienne pliku konta (wykaz danaco-code-cli-config/variables/code-cli-variables.json) w serwerze agentów w tle: agent główny zarządza agentami
w tle i orkiestratorem.

Uruchomienie: python3 tests/test_account_variables_agents.py. Stan agentów leży w katalogu tymczasowym (podmiana `baza`); proces w tle
i Code CLI nie są uruchamiane. Każdy test ustawia zmienne pliku konta w środowisku procesu (jak sesja zlecająca) i sprawdza skutek;
bez zmiennych zachowanie jest dotychczasowe (pozostałe testy `test_agents.py`).
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(MCP))
import mcp_environment  # noqa: E402

ROOT = Path(mcp_environment.config_root())  # repozytorium konfiguracji: DANACO_CONFIG_ROOT albo /<serwer>/danaco-config
HOOK_SCRIPTS = ROOT / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
sys.path[:0] = [str(MCP), str(HOOK_SCRIPTS)]

import account_variables as ZK  # noqa: E402
import agent_registry as RG  # noqa: E402
import background_agents as A  # noqa: E402
import state as S  # noqa: E402

URUCHAMIANIE = {"DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED": "1", "DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_MODE": "1"}


def without_account_variables() -> dict:
    """Środowisko procesu bez zmiennych Danaco plików kont (test nie dziedziczy wartości z sesji, w której go uruchomiono)."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("DANACO_CODE_CLI_", "DANACO_CODE_CLI_"))}


class MockStore:
    """Mock magazynu trybów hooka dla zgody `/zespol-zgoda-on` (bez prawdziwego katalogu stanu)."""

    def __init__(self, *argumenty) -> None:
        self.wpisy: list[dict] = []

    def lock(self):
        return contextlib.nullcontext()

    def load(self, sesja: str) -> dict:
        return {}

    def save(self, *argumenty) -> None:
        return None

    def append_entry(self, wpis: dict) -> None:
        self.wpisy.append(wpis)


class BaseCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.path.join(self.tmp.name, "projekt")
        os.makedirs(self.cwd)
        self.stare = (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
                      A.main_session_dir, A.view_context, A.hook_log)
        A.base_dir = lambda konto=None: os.path.join(self.tmp.name, "agenci")
        A.system_account = lambda: "danaco-official"
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.launch_runner = lambda katalog: os.getpid()
        A.ordering_state_dir = lambda: ""
        A.main_session_dir = lambda sesja: ""
        A.view_context = lambda sesja: {"sesja": 0, "serwer": 0, "niepelne": False, "stan_kont": {}, "konfig_kont": {}}
        A.hook_log = lambda sesja, zdarzenie, opis: None
        self.stary_rejestr = RG.registry_dir
        RG.registry_dir = lambda: os.path.join(self.tmp.name, "rejestr")
        self.srodowisko = mock.patch.dict(os.environ, URUCHAMIANIE, clear=False)
        self.srodowisko.start()
        for nazwa in [k for k in os.environ if (k.startswith("DANACO_CODE_CLI_") and k not in URUCHAMIANIE)
                      or k in ("DANACO_SUBAGENT", "CLAUDE_CODE_SESSION_ID")]:
            os.environ.pop(nazwa)

    def tearDown(self) -> None:
        self.srodowisko.stop()
        RG.registry_dir = self.stary_rejestr
        (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
         A.main_session_dir, A.view_context, A.hook_log) = self.stare
        self.tmp.cleanup()

    def set_account(self, **zmienne: str) -> None:
        os.environ.update(zmienne)

    def start(self, sesja: str = "s1", typ: str = "ogolny", zadanie: str = "zadanie testowe", **parametry) -> dict:
        parametry.setdefault("katalog_roboczy", self.cwd)
        return A.launch(sesja, typ, zadanie, czekaj_s=0, **parametry)

    def assert_refusal(self, wzor: str, **parametry) -> None:
        with self.assertRaisesRegex(A.AgentError, wzor):
            self.start(**parametry)

    def agent(self, sesja: str, nr: int, **pola) -> str:
        katalog = A.agent_dir(sesja, nr)
        os.makedirs(os.path.join(katalog, "skrzynka"), exist_ok=True)
        dane = {"nr": nr, "id": f"id-{nr}", "sesja": sesja, "typ": "ogolny", "miejsce": "m", "model": "claude-sonnet-5-5",
                "opis": "opis", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(), "koniec": None, "konto_systemowe": "x",
                "uid": os.getuid(), "konto_modelu": "account-2", "konto_modelu_sesji": "account-3", "ostatni_krok": "", "wynik": "",
                "blad": "", "tur": 0, "pid_runnera": os.getpid(), "pid_procesu": None, "sesja_zalozona": True}
        dane.update(pola)
        A.write_json(os.path.join(katalog, "agent.json"), dane)
        return katalog


class UruchamianieTests(BaseCase):
    def test_start_unchanged_without_variables(self) -> None:
        dane = self.start()
        self.assertEqual((dane["typ"], dane["effort"], dane["max_turns"], dane["budget_usd"]), ("ogolny", "", 0, 0))
        self.assertEqual(dane["zmienne_konta"], {})
        self.assertNotIn("czas_pracy_s", dane)

    def test_allowed_types_and_default(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_FILTER_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_ALLOWED="rozpoznanie,planowanie",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_DEFAULT_TYPE="rozpoznanie")
        self.assert_refusal(r"rodzaj agenta 'wykonawca' niedozwolony.*DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_ALLOWED", typ="wykonawca")
        self.assertEqual(A.launch("s1", "", "zadanie", katalog_roboczy=self.cwd, czekaj_s=0)["typ"], "rozpoznanie")
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENT_TYPES_FILTER_ENABLED"] = "0"  # głowa 0: członkowie nie działają
        self.assertEqual(self.start(typ="wykonawca")["typ"], "wykonawca")

    def test_allowed_and_required_roles(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_ROLES_FILTER_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_ROLES_ALLOWED="researcher",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_ROLE_REQUIRED="1")
        self.assert_refusal(r"wymaga roli zespołu")
        self.assert_refusal(r"rola 'controller' niedozwolona", typ="", role="controller")
        self.assertEqual(self.start(typ="", role="researcher")["rola"], "researcher")

    def test_effort_highest_and_default(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_MAX="medium",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_DEFAULT="low")
        self.assert_refusal(r"effort 'high' powyżej najwyższego dozwolonego 'medium'.*DANACO_CODE_CLI_BACKGROUND_AGENT_EFFORT_MAX", effort="high")
        self.assertEqual(self.start()["effort"], "low")
        self.assertEqual(self.start(effort="medium")["effort"], "medium")

    def test_turns_and_budget(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_TURNS_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_TURNS_MAX="50",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_TURNS_DEFAULT="20", DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_LIMIT_ENABLED="1",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_MAX_USD="5")
        self.assert_refusal(r"max_turns 60 powyżej limitu 50", max_turns=60)
        self.assert_refusal(r"budget_usd 9 USD powyżej limitu 5 USD", budget_usd=9)
        dane = self.start()
        self.assertEqual((dane["max_turns"], dane["budget_usd"]), (20, 5.0))  # bez budżetu w zleceniu: budżet najwyższy
        os.environ.pop("DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_MAX_USD")
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_REQUIRED="1")
        self.assert_refusal(r"wymaga budżetu.*DANACO_CODE_CLI_BACKGROUND_AGENT_BUDGET_REQUIRED")
        self.assertEqual(self.start(budget_usd=2)["budget_usd"], 2.0)

    def test_session_limits_total_type_and_cost(self) -> None:
        self.agent("s9", 1, typ="weryfikator", koszt_laczny_usd=3.0)
        self.agent("s9", 2, typ="ogolny", stan="gotowy", koszt_laczny_usd=4.5)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_TYPE_LIMITS_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_VERIFIER_RUNNING_MAX="1")
        self.assert_refusal(r"pracuje już 1 agentów rodzaju weryfikator", sesja="s9", typ="weryfikator")
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_COST_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENTS_SESSION_COST_MAX_USD="7")
        self.assert_refusal(r"wydali już 7.50 USD \(limit sesji 7 USD\)", sesja="s9")
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENTS_SESSION_COST_MAX_USD"] = "100"
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_TOTAL_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENTS_SESSION_TOTAL_MAX="2")
        self.assert_refusal(r"uruchomiła już 2 agentów w tle \(limit łączny 2\)", sesja="s9")
        self.assertEqual(self.start(sesja="inna")["nr"], 1)  # limity dotyczą jednej sesji

    def test_order_content(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_TASK_SIZE_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_TASK_MIN_CHARS="30",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_TASK_MAX_CHARS="60", DANACO_CODE_CLI_BACKGROUND_AGENT_DESCRIPTION_REQUIRED="1")
        self.assert_refusal(r"zadanie ma 15 znaków, najmniej 30", zadanie="zadanie krótkie", opis="cel")
        self.assert_refusal(r"najwyżej 60", zadanie="x" * 61, opis="cel")
        self.assert_refusal(r"wymaga krótkiego opisu", zadanie="z" * 40)
        self.assertEqual(self.start(zadanie="z" * 40, opis="cel")["nr"], 1)

    def test_write_scope_required(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_WRITE_SCOPE_REQUIRED_ENABLED="1",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_WRITE_SCOPE_EXEMPT_TYPES="rozpoznanie", DANACO_CODE_CLI_BACKGROUND_AGENT_WRITE_SCOPE_MAX_PATHS="1")
        self.assert_refusal(r"agent rodzaju ogolny wymaga zakresu zapisu")
        self.assertEqual(self.start(typ="rozpoznanie")["typ"], "rozpoznanie")
        a, b = os.path.join(self.cwd, "a"), os.path.join(self.cwd, "b")
        self.assert_refusal(r"write_scope ma 2 ścieżek, najwyżej 1", write_scope=[a, b])
        self.assertEqual(self.start(write_scope=[a])["write_scope"], [os.path.realpath(a)])

    def test_worktree_prohibition_and_obligation(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_POLICY_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_FORBIDDEN="1")
        self.assert_refusal(r"worktree\) jest wyłączone", worktree=True)
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_FORBIDDEN"] = "0"
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_WORKTREE_FORCED_TYPES="wykonawca")
        self.assert_refusal(r"worktree wymaga repozytorium git", typ="wykonawca")  # obowiązek: start z worktree (katalog bez gita)
        self.assertIsNone(self.start(typ="ogolny")["worktree"])

    def test_working_directory_in_session_directory(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_WORKDIR_CONFINE_ENABLED="1")
        wewnatrz = os.path.join(self.cwd, "pod")
        os.makedirs(wewnatrz)
        with mock.patch.object(A.os, "getcwd", return_value=self.cwd):
            self.assert_refusal(r"leży poza katalogiem sesji zlecającej", katalog_roboczy=self.tmp.name)
            self.assertEqual(self.start(katalog_roboczy=wewnatrz)["katalog_roboczy"], wewnatrz)

    def test_consent_required_for_type(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_CONSENT_REQUIRED_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_CONSENT_TYPES="orkiestrator")
        with mock.patch.object(S, "Store", MockStore), mock.patch.object(S, "consume_approval", return_value=None):
            self.assert_refusal(r"rodzaju orkiestrator wymaga zgody Danaco Official.*/zespol-zgoda-on", typ="orkiestrator")
            self.assertEqual(self.start(typ="ogolny")["typ"], "ogolny")  # rodzaj spoza listy: bez zgody
        with mock.patch.object(S, "Store", MockStore), mock.patch.object(S, "consume_approval", return_value=0):
            self.assertEqual(self.start(typ="orkiestrator")["typ"], "orkiestrator")

    def test_process_parameters_and_snapshot_for_agent(self) -> None:
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_RUNTIME_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_RUNTIME_SECONDS="600",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_IDLE_CLOSE_SECONDS="30", DANACO_CODE_CLI_BACKGROUND_AGENT_MODEL_ACCOUNTS_FILTER_ENABLED="1",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_MODEL_ACCOUNTS_ALLOWED="account-1,account-4", DANACO_CODE_CLI_BACKGROUND_AGENT_SESSION_ACCOUNT_SHARED="1",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENY_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENIED="WebFetch",
                   DANACO_CODE_CLI_MAIN_AGENT_TOOLS_DENY_ENABLED="1", DANACO_CODE_CLI_MAIN_AGENT_TOOLS_DENIED="Bash")
        dane = self.start()
        self.assertEqual((dane["czas_pracy_s"], dane["zamkniecie_po_bezczynnosci_s"]), (600, 30))
        self.assertEqual((dane["konta_modelu_dozwolone"], dane["konto_sesji_wspolne"]), (["account-1", "account-4"], True))
        # Do procesu agenta trafiają tylko zasady agentów w tle, nie zasady agenta głównego.
        self.assertEqual(dane["zmienne_konta"], {"DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENY_ENABLED": "1",
                                                 "DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENIED": "WebFetch"})
        self.assertEqual(A.agent_account_variables({**dane, "zmienne_konta": {**dane["zmienne_konta"], "PATH": "/zly"}}),
                         dane["zmienne_konta"])
        # Konto modelu wybiera pula bramy API (plan 4.2 G2–G4): proces w tle dostaje wyłącznie zmienne procesu w tle.
        tlo = A.background_environment({**dane, "nr": 7, "typ": "ogolny", "blokady": "sleep", "write_scope": ["/x"]})
        self.assertEqual((tlo["DANACO_SUBAGENT"], tlo["DANACO_SUBAGENT_NUMBER"], tlo["DANACO_WORK_DEFAULT_LOCKS"], tlo["DANACO_MODEL_ACCOUNT"]),
                         ("1", "7", "sleep", "gateway"))
        self.assertEqual(tlo["DANACO_CODE_CLI_BACKGROUND_AGENT_TOOLS_DENIED"], "WebFetch")
        self.assertNotIn("DANACO_CODE_CLI_MAIN_AGENT_TOOLS_DENIED", tlo)
        self.assertFalse(hasattr(A, "kolejnosc_kont_agenta"))


class RulesFromModeFilesTests(BaseCase):
    """Wartości dotąd tylko w agents.json i limits.json, teraz z pliku konta (decyzja Danaco Official 19.10.2026)."""

    def test_start_burst_window(self) -> None:
        self.assertEqual(A.load_config()["okno_naraz_s"], 60)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS="300")
        self.assertEqual(A.load_config()["okno_naraz_s"], 300)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_START_BURST_WINDOW_SECONDS="0")  # spoza zakresu = agents.json
        self.assertEqual(A.load_config()["okno_naraz_s"], 60)

    def test_team_budget(self) -> None:
        self.assertEqual(A.team_budget("t1"), 30.0)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_TEAM_BUDGET_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENTS_TEAM_BUDGET_USD="12")
        self.assertEqual(A.team_budget("t1"), 12.0)
        sesja = os.path.join(self.tmp.name, "sesja")
        os.makedirs(sesja)
        with open(os.path.join(sesja, "zespol.json"), "w", encoding="utf-8") as plik:
            json.dump({"budget_usd": 7}, plik)
        A.main_session_dir = lambda s: sesja  # /zespol z budżetem ma pierwszeństwo
        self.assertEqual(A.team_budget("t1"), 7.0)


class MessagesAndViewsTests(BaseCase):
    def test_message_and_resume_limits_for_main_agent(self) -> None:
        self.agent("w1", 1, stan="gotowy", pid_runnera=None, wznowien=2)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_RESUME_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_RESUME_MAX="2")
        with self.assertRaisesRegex(A.AgentError, r"wznawiany 2 razy \(limit 2\)"):
            A.message("w1", 1, "dalej", "agent główny")
        self.assertTrue(A.message("w1", 1, "od Danaco Official", "Danaco Official")["_wznowiony"])  # Danaco Official bez limitu
        self.assertEqual(A.read_json(os.path.join(A.agent_dir("w1", 1), "agent.json"))["wznowien"], 3)
        self.agent("w1", 2)  # pracujący: wiadomość bez wznowienia
        A.append_message(A.agent_dir("w1", 2), "agent główny", "zadanie")
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_MESSAGES_MAX="1")
        A.message("w1", 2, "pierwsza", "agent główny")
        with self.assertRaisesRegex(A.AgentError, r"dostał już 1 wiadomości \(limit 1\)"):
            A.message("w1", 2, "druga", "agent główny")

    def test_session_cost_blocks_resume(self) -> None:
        self.agent("w2", 1, stan="gotowy", pid_runnera=None, koszt_laczny_usd=12.0)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENTS_COST_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENTS_SESSION_COST_MAX_USD="10")
        with self.assertRaisesRegex(A.AgentError, r"limit sesji 10 USD"):
            A.message("w2", 1, "dalej", "agent główny")

    def test_notifications_disabled_and_length(self) -> None:
        self.agent("p1", 1, stan="gotowy", koniec=A.teraz(), wynik="Pierwsze zdanie wyniku jest dość długie i ma ciąg dalszy. Drugie.")
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED="0")
        self.assertEqual(A.notifications("p1"), "")
        self.assertEqual(A.watch("p1", limit_s=0.2), "")
        self.assertFalse(A.wakeups_enabled())
        os.environ["DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATIONS_ENABLED"] = "1"
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_NOTIFICATION_MAX_CHARS="40", DANACO_CODE_CLI_BACKGROUND_AGENT_WAKEUP_INTERVAL_SECONDS="120")
        self.assertEqual((A.notification_limit(), A.odstep_wybudzen()), (40, 120.0))
        tekst = A.notifications("p1")
        self.assertIn("zakończył: Pierwsze zdanie wyniku jest dość długie…;", tekst)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_WAKEUP_ENABLED="0")
        self.assertFalse(A.wakeups_enabled())

    def test_notifications_unchanged_without_variables(self) -> None:
        self.assertEqual((A.notification_limit(), A.odstep_wybudzen(), A.wakeups_enabled()), (160, 5.0, True))
        self.assertEqual(A.result_limits(), (40, 4000))
        self.assertTrue(A.full_result_allowed())
        self.assertEqual(A.account_preview(), (None, 300))
        self.assertIsNone(A.main_agent_tools())

    def test_truncated_result_without_full(self) -> None:
        wynik = "\n".join(f"wiersz {i}" for i in range(30))
        self.agent("r1", 1, stan="gotowy", koniec=A.teraz(), wynik=wynik)
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_SIZE_LIMIT_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_MAX_LINES="5",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_FULL_ALLOWED="0")
        tekst = A.agent_description(A.load("r1", 1), True, pelny=True)
        self.assertIn("skrócony do 5 wierszy", tekst)
        self.assertNotIn("wiersz 5", tekst)
        self.assertNotIn("Pełny wynik w pliku", tekst)
        self.assertIn("DANACO_CODE_CLI_BACKGROUND_AGENT_RESULT_FULL_ALLOWED=0", tekst)

    def test_preview_steps_and_length(self) -> None:
        katalog = self.agent("v1", 1)
        with open(os.path.join(katalog, "przebieg.jsonl"), "w", encoding="utf-8") as plik:
            for i in range(6):
                plik.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": f"krok {i} " + "x" * 200}]}}) + "\n")
        self.set_account(DANACO_CODE_CLI_BACKGROUND_AGENT_PREVIEW_DETAIL_ENABLED="1", DANACO_CODE_CLI_BACKGROUND_AGENT_PREVIEW_STEPS="2",
                   DANACO_CODE_CLI_BACKGROUND_AGENT_PREVIEW_STEP_CHARS="50")
        tekst = A.preview_text("v1", 1)
        self.assertIn("Ostatnie kroki (2 z 6)", tekst)
        self.assertNotIn("krok 3", tekst)
        self.assertTrue(all(len(w) < 70 for w in tekst.splitlines() if w.startswith("- pisze: krok")))

    def test_requests_disabled_and_limit(self) -> None:
        self.agent("z1", 1)
        podagent = {"DANACO_SUBAGENT": "1", "DANACO_PARENT_SESSION": "z1", "DANACO_SUBAGENT_NUMBER": "1"}
        with mock.patch.dict(os.environ, {**podagent, "DANACO_CODE_CLI_BACKGROUND_AGENT_REQUESTS_ENABLED": "0"}):
            with self.assertRaisesRegex(A.AgentError, r"wyłączone w pliku konta"):
                A.zglos("pytanie")
        with mock.patch.dict(os.environ, {**podagent, "DANACO_CODE_CLI_BACKGROUND_AGENT_REQUESTS_MAX": "1"}):
            self.assertIn("Zgłoszenie #1", A.zglos("pierwsze"))
            with self.assertRaisesRegex(A.AgentError, r"Limit 1 zgłoszeń"):
                A.zglos("drugie")


class SourceHeaderTests(BaseCase):
    """Nagłówek pochodzenia wiadomości agenta głównego przekazywanych agentowi w tle (`AgentRun.wyslij_skrzynke`)."""

    HEADER = "[Danaco Agent | sesja {sesja} | wiadomość {nr} | klucz abcd1234abcd1234]"
    OFFICIAL_HEADER = "[Danaco Official | sesja {sesja} | wiadomość {nr} | klucz abcd1234abcd1234]"

    def run_inbox(self, sesja: str, nr: int, wiadomosci: list[tuple[str, str]]) -> tuple[list[str], list[str]]:
        """Przekazuje wiadomości ze skrzynki przez `AgentRun.wyslij_skrzynke`; zwraca teksty z wejścia procesu i z `przebieg.jsonl`."""
        katalog = self.agent(sesja, nr, channel_key="abcd1234abcd1234")
        for od, tekst in wiadomosci:
            A.append_message(katalog, od, tekst)
        przebieg = A.AgentRun(katalog, A.read_json(os.path.join(katalog, "agent.json")), {})
        przebieg.proces = mock.Mock(stdin=io.StringIO())
        self.assertEqual(przebieg.wyslij_skrzynke(), len(wiadomosci))
        wejscie = [json.loads(w)["message"]["content"][0]["text"] for w in przebieg.proces.stdin.getvalue().splitlines()]
        with open(os.path.join(katalog, "przebieg.jsonl"), encoding="utf-8") as plik:
            zapis = [json.loads(w)["message"]["content"][0]["text"] for w in plik.read().splitlines()]
        return wejscie, zapis

    def test_header_for_main_agent_and_unchanged_for_danaco_official(self) -> None:
        wejscie, zapis = self.run_inbox("h1", 1, [("agent główny", "zadanie"), ("agent główny", "korekta"), ("Danaco Official", "uwaga")])
        self.assertEqual(zapis, wejscie)  # ten sam tekst trafia do przebieg.jsonl
        self.assertEqual(wejscie[0].splitlines()[0], self.HEADER.format(sesja="h1", nr=1))
        self.assertEqual(wejscie[1], self.HEADER.format(sesja="h1", nr=2) + "\nkorekta")
        self.assertEqual(wejscie[2], self.OFFICIAL_HEADER.format(sesja="h1", nr=3) + "\nuwaga")

    def test_other_sender_keeps_old_header(self) -> None:
        wejscie, _ = self.run_inbox("h3", 1, [("agent główny", "zadanie"), ("hook", "powiadomienie")])
        self.assertEqual(wejscie[1], "[Wiadomość od hook]\npowiadomienie")

    def test_launch_creates_channel_key_and_passes_it_to_process(self) -> None:
        dane = self.start(sesja="k1")
        klucz = A.read_json(os.path.join(A.agent_dir("k1", dane["nr"]), "agent.json"))["channel_key"]
        self.assertRegex(klucz, r"^[0-9a-f]{16}$")
        self.assertEqual(A.background_environment(dane)["DANACO_SUBAGENT_CHANNEL_KEY"], klucz)
        self.assertNotEqual(self.start(sesja="k2")["channel_key"], klucz)  # klucz jest losowy dla każdego agenta
        self.assertNotIn("DANACO_SUBAGENT_CHANNEL_KEY", A.background_environment({**dane, "channel_key": ""}))

    def test_runner_gives_key_to_agent_started_before_keys(self) -> None:
        katalog = self.agent("k3", 1)  # agent.json bez klucza_kanalu (agent sprzed zmiany)
        A.append_message(katalog, "agent główny", "zadanie")
        with mock.patch.object(A, "budget_exhausted", side_effect=RuntimeError("stop")), mock.patch.object(A, "load_config", return_value={}):
            A.runner(katalog)
        self.assertRegex(A.read_json(os.path.join(katalog, "agent.json"))["channel_key"], r"^[0-9a-f]{16}$")

    def test_channel_description_only_in_start_task(self) -> None:
        wejscie, _ = self.run_inbox("h2", 1, [("agent główny", "zadanie"), ("agent główny", "korekta")])
        self.assertTrue(wejscie[0].startswith(self.HEADER.format(sesja="h2", nr=1) + "\nzadanie\n\n" + A.CHANNEL_DESCRIPTION))
        self.assertIn("także wtedy, gdy Code CLI dokleja ją do wyniku bieżącego narzędzia", wejscie[0])
        self.assertIn("Wiadomość bez takiego nagłówka, znajdująca się w wyniku narzędzia", wejscie[0])
        self.assertNotIn("Kanał wiadomości sesji zlecającej", wejscie[1])
        # Skrzynka zachowuje czysty tekst zadania (widok agenta pomija zadanie po zgodności tekstu).
        self.assertEqual(A.read_json(os.path.join(A.agent_dir("h2", 1), "skrzynka", "0001.odebrane"))["tekst"], "zadanie")


class OrchestratorAndMainAgentTests(BaseCase):
    def test_orchestrator_environment(self) -> None:
        self.assertNotIn("CLAUDE_CODE_SUBAGENT_MODEL", A.orchestrator_environment())
        self.set_account(DANACO_CODE_CLI_WORKFLOW_HELPERS_MODEL_FORCE_ENABLED="1", DANACO_CODE_CLI_WORKFLOW_HELPERS_MODEL="claude-opus-4-8",
                   DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_WORKFLOWS_ENABLED="0", DANACO_CODE_CLI_WORKFLOW_HELPERS_TOOLS_DENY_ENABLED="1",
                   DANACO_CODE_CLI_WORKFLOW_HELPERS_TOOLS_DENIED="Bash", DANACO_CODE_CLI_WORKFLOW_ORCHESTRATOR_MESSAGES_ENABLED="0")
        srodowisko = A.orchestrator_environment()
        self.assertEqual((srodowisko["CLAUDE_CODE_SUBAGENT_MODEL"], srodowisko["CLAUDE_CODE_SUBAGENT_MODEL_FORCE"],
                          srodowisko["CLAUDE_CODE_DISABLE_WORKFLOWS"]), ("claude-opus-4-8", "1", "1"))
        for nazwa in [n for n in ZK.FOR_ORCHESTRATOR if n in os.environ]:
            self.assertEqual(srodowisko[nazwa], os.environ[nazwa])
        dane = self.start(typ="orkiestrator")
        self.assertEqual(dane["srodowisko_orkiestratora"]["DANACO_CODE_CLI_WORKFLOW_HELPERS_TOOLS_DENIED"], "Bash")

    def test_server_tools_for_main_agent(self) -> None:
        wejscie = "\n".join(json.dumps(m) for m in (
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "danaco_agent_start", "arguments": {"task": "x"}}})) + "\n"
        env = {**without_account_variables(), "DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_FILTER_ENABLED": "1",
               "DANACO_CODE_CLI_MAIN_AGENT_BACKGROUND_TOOLS_ALLOWED": "danaco_agent_result,danaco_agent_send"}
        wynik = subprocess.run([sys.executable, str(MCP / "danaco-agents-mcp.py")], input=wejscie, capture_output=True, text=True,
                               env=env, check=True, timeout=60)
        odpowiedzi = {json.loads(w)["id"]: json.loads(w) for w in wynik.stdout.splitlines()}
        self.assertEqual(len(odpowiedzi[2]["result"]["tools"]), 5)  # lista pełna (składanie profili)
        self.assertTrue(odpowiedzi[3]["result"]["isError"])
        self.assertIn("danaco_agent_start jest wyłączone dla agenta głównego", odpowiedzi[3]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
