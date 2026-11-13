# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy obserwatora rejestru agentów w tle i zasobów agentów (`agent_watch.py`, serwer `danaco-agents-mcp`).

Bez prawdziwego agenta: wpisy rejestru i katalogi agentów powstają w katalogu tymczasowym (jak w `test_agent_registry.py`), proces w tle
nie jest uruchamiany, a zmiany stanu agenta symuluje zapis wpisu rejestru. Serwer działa w procesie testu (odpowiedzi trafiają do listy)."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(MCP))
import mcp_environment  # noqa: E402

sys.path[:0] = [str(MCP), str(TESTS), str(Path(mcp_environment.config_root()) / "danaco-server-config" / "hooks" / "work-mode" / "scripts")]

import agent_registry as RG  # noqa: E402
import agent_watch as W  # noqa: E402
import background_agents as A  # noqa: E402
import mcp_core as core  # noqa: E402
import mcp_notify  # noqa: E402
import mcp_resources  # noqa: E402
import results_output  # noqa: E402
import session_summary  # noqa: E402
from module_loader import load_module  # noqa: E402

os.environ.pop("DANACO_CODE_CLI_BACKGROUND_AGENTS_ALLOWED_MODELS", None)  # lista modeli w opisie `model` ma pochodzić z agents.json, jak w zrzutach, nie ze środowiska sesji
AGENTS = load_module("danaco_agents_mcp_watch", MCP / "danaco-agents-mcp.py")
SESSION = "s1"
ACCOUNT = "danaco-official"
RESULT_TEXT = "wynik próbny agenta\nkolejny wiersz\n"
TOOLS_LIST_SNAPSHOT = TESTS / "snapshots" / "results" / "danaco-agents-mcp" / "tools_list.txt"
TOOLS_LIST_SHA256 = hashlib.sha256(json.dumps(json.loads(TOOLS_LIST_SNAPSHOT.read_text(encoding="utf-8")), ensure_ascii=False,
                                              sort_keys=True).encode("utf-8")).hexdigest()  # zrzut `tools/list` serwera (result_snapshot.py)
LAUNCH_ENABLED = {"DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED": "1"}


class WatchCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(os.path.realpath(self.tmp.name))
        self.root = root
        self.saved = (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
                      A.main_session_dir, A.hook_log, RG.registry_dir, W.INTERVAL_S)
        A.base_dir = lambda konto=None: str(root / "agents")
        A.system_account = lambda: ACCOUNT
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.launch_runner = lambda katalog: os.getpid()
        A.ordering_state_dir = lambda: ""
        A.main_session_dir = lambda sesja: ""
        A.hook_log = lambda sesja, zdarzenie, opis: None
        RG.registry_dir = lambda: str(root / "registry")
        W.INTERVAL_S = 0.05
        (root / "project").mkdir()
        self.env = mock.patch.dict(os.environ, {**LAUNCH_ENABLED, "TMPDIR": str(root), "CLAUDE_CODE_SESSION_ID": SESSION,
                                                "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR": str(root / "results"),
                                                "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE": str(root / "audit.jsonl")})
        self.env.start()
        for name in [k for k in os.environ if (k.startswith("DANACO_CODE_CLI_") and k not in ("DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR", "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE") and k not in LAUNCH_ENABLED)
                     or k == "DANACO_SUBAGENT" or (k.startswith("DANACO_CODE_CLI_") and k not in LAUNCH_ENABLED)]:
            os.environ.pop(name)
        mcp_resources.reset()
        W.reset()
        session_summary._SLOTS.clear()
        self.out: list = []
        self.server = core.Server("danaco-agents-mcp", "test", AGENTS.tool_definitions, "instructions",
                                  names=list(AGENTS.TOOL_NAMES.values()), gate=AGENTS.gate, known_errors=(A.AgentError,), emit=self.out.append)
        W.register_resources(lambda: AGENTS.tool_list({}))
        self.request("initialize", {"protocolVersion": "2025-06-18"})
        self.request("logging/setLevel", {"level": "info"})
        self.out.clear()

    def tearDown(self) -> None:
        W.reset()
        mcp_notify.detach()
        mcp_notify._log_state["level"] = None
        mcp_resources.reset()
        session_summary.flush()
        self.env.stop()
        (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
         A.main_session_dir, A.hook_log, RG.registry_dir, W.INTERVAL_S) = self.saved
        self.tmp.cleanup()

    # -- narzędzia pomocnicze
    def request(self, method: str, params: dict | None = None) -> dict:
        before = len(self.out)
        self.server.handle({"jsonrpc": "2.0", "id": 1000 + before, "method": method, **({"params": params} if params is not None else {})},
                           sync=True)
        return next(m for m in self.out[before:] if m.get("id") == 1000 + before)

    def start_agent(self, session: str = SESSION, **fields) -> dict:
        """Agent powstaje przez `launch` (runner jako mock); wpis rejestru zapisuje `reserve`, a stan zmienia `set_state`."""
        data = A.launch(session, "ogolny", "zadanie testowe", katalog_roboczy=str(self.root / "project"), czekaj_s=0)
        return data

    def set_state(self, number: int, stan: str, session: str = SESSION, **fields) -> None:
        """Symuluje zapis wpisu rejestru przez proces w tle: nowy `stan` w `agent.json` i we wpisie rejestru."""
        agent = A.read_json(os.path.join(A.agent_dir(session, number), "agent.json"))
        notify = fields.pop("notify", None)
        agent.update(stan=stan, **fields)
        A.write_json(os.path.join(A.agent_dir(session, number), "agent.json"), agent)
        key = A.registry_key(agent)
        entry = RG.entry_from_agent(key, agent)
        if notify is not None:
            entry["notify"] = notify
        RG.write_json_atomic(RG.entry_path(key), entry)

    def foreign_entry(self, number: int = 1, session: str = "inna", stan: str = "pracuje") -> None:
        agent = {"nr": number, "id": f"x-{session}-{number}", "sesja": session, "typ": "ogolny", "model": "m", "opis": "cudzy cel",
                 "stan": stan, "start": A.teraz(), "konto_systemowe": ACCOUNT, "pid_runnera": os.getpid(), "tur": 1}
        RG.ensure_dir()
        key = A.registry_key(agent)
        RG.write_json_atomic(RG.entry_path(key), RG.entry_from_agent(key, agent))

    def logs(self) -> list[dict]:
        return [m["params"] for m in self.out if m.get("method") == "notifications/message" and m["params"].get("logger") == W.LOGGER]

    def updates(self) -> list[str]:
        return [m["params"]["uri"] for m in self.out if m.get("method") == "notifications/resources/updated"]

    def wait(self, condition, seconds: float = 3.0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if condition():
                return True
            time.sleep(0.02)
        return bool(condition())

    def write_result(self, number: int = 1, session: str = SESSION) -> str:
        path = os.path.join(A.agent_dir(session, number), W.RESULT_FILE)
        Path(path).write_text(RESULT_TEXT, encoding="utf-8")
        return path

    def read_resource(self, uri: str) -> dict:
        return self.request("resources/read", {"uri": uri})

    def started(self, **fields) -> int:
        """Start przez narzędzie serwera (uruchamia obserwatora) i zmiana stanu na pracuje."""
        AGENTS.tool_start({"task": "Zadanie próbne dla obserwatora rejestru; bez zmian plików.", "directory": str(self.root / "project")})
        self.set_state(1, "pracuje", **fields)
        return 1


class WatchTests(WatchCase):
    def test_finished_notifies_log_and_resources_within_three_seconds(self) -> None:
        W.INTERVAL_S = 2.0
        self.request("resources/subscribe", {"uri": "danaco://agent/1/status"})
        self.request("resources/subscribe", {"uri": "danaco://agent/1/result"})
        self.started()
        self.assertTrue(W.running())
        self.write_result()
        started = time.monotonic()
        self.set_state(1, "zakonczony", koniec=A.teraz(), tur=4, koszt_laczny_usd=1.25)
        self.assertTrue(self.wait(lambda: any("zakończył" in log["data"] for log in self.logs()), 3.0))
        self.assertLessEqual(time.monotonic() - started, 3.0)
        finished = [log for log in self.logs() if "zakończył" in log["data"]][0]
        self.assertEqual(finished["level"], "info")
        self.assertIn("agent 1 (ogolny) zakończył: 1.25 USD, 4 tur,", finished["data"])
        self.assertTrue(self.wait(lambda: {"danaco://agent/1/status", "danaco://agent/1/result"} <= set(self.updates()), 2.0))

    def test_error_logs_error_level_with_registry_message(self) -> None:
        self.started()
        self.set_state(1, "blad", blad="proces w tle zakończył się bez zapisu stanu", koniec=A.teraz())
        self.assertTrue(self.wait(lambda: any(log["level"] == "error" for log in self.logs())))
        error = [log for log in self.logs() if log["level"] == "error"][0]
        self.assertEqual(error["data"], "agent 1 (ogolny) błąd: proces w tle zakończył się bez zapisu stanu")

    def test_default_notify_is_finish_so_working_and_ready_are_silent(self) -> None:
        self.started()
        self.set_state(1, "gotowy")
        self.set_state(1, "zatrzymany", koniec=A.teraz())
        self.assertTrue(self.wait(lambda: any("zatrzymany" in log["data"] for log in self.logs())))
        self.assertEqual([log["data"] for log in self.logs()], ["agent 1 zatrzymany"])

    def test_notify_all_transitions_text_when_variable_not_filtering(self) -> None:
        """Przejścia working/ready mają tekst z tabeli; zgłasza je funkcja tekstu niezależnie od filtra (filtr stosuje `allowed`)."""
        entry = {"number": 2, "type": "ogolny", "model": "claude-sonnet-5-5", "goal": "x" * 200, "state": "working"}
        level, text = W.message_for(entry, "working", True)
        self.assertEqual((level, text), ("info", f"agent 2 (ogolny, sonnet-5-5) pracuje: {'x' * 79}…"))
        self.assertEqual(W.message_for(entry, "ready", False), ("info", "agent 2 gotowy (czeka na wiadomość)"))
        self.assertIsNone(W.message_for(entry, "working", False))
        self.assertEqual([W.allowed(mode, state) for mode in ("none", "error", "finish") for state in ("working", "finished", "error", "stopped")],
                         [False] * 4 + [False, False, True, False] + [False, True, True, True])

    def test_notify_none_and_error_filters(self) -> None:
        self.started(notify="none")
        self.set_state(1, "zakonczony", notify="none", koniec=A.teraz())
        self.assertTrue(self.wait(lambda: W._PREVIOUS.get(1) == "finished"))
        time.sleep(0.3)
        self.assertEqual(self.logs(), [])
        self.set_state(1, "pracuje", notify="error", koniec=None)
        self.set_state(1, "zakonczony", notify="error", koniec=A.teraz())
        time.sleep(0.4)
        self.assertEqual(self.logs(), [])
        self.set_state(1, "blad", notify="error", blad="awaria", koniec=A.teraz())
        self.assertTrue(self.wait(lambda: len(self.logs()) == 1))
        self.assertEqual(self.logs()[0]["level"], "error")

    def test_env_default_notify_applies_without_field(self) -> None:
        with mock.patch.dict(os.environ, {W.NOTIFY_VARIABLE: "none"}):
            self.started()
            self.set_state(1, "zakonczony", koniec=A.teraz())
            self.assertTrue(self.wait(lambda: W._PREVIOUS.get(1) == "finished"))
            time.sleep(0.3)
            self.assertEqual(self.logs(), [])

    def test_other_session_is_ignored(self) -> None:
        self.request("resources/subscribe", {"uri": "danaco://agent/1/status"})
        self.started()
        self.foreign_entry(number=1, session="inna")
        self.foreign_entry(number=7, session="inna")
        self.set_state(1, "zakonczony", koniec=A.teraz())
        self.foreign_entry(number=7, session="inna", stan="zakonczony")
        self.assertTrue(self.wait(lambda: len(self.logs()) >= 1))
        time.sleep(0.3)
        self.assertEqual(len(self.logs()), 1)
        self.assertNotIn("7", self.logs()[0]["data"])
        listed = [item["uri"] for item in self.request("resources/list")["result"]["resources"]]
        self.assertIn("danaco://agent/1/status", listed)
        self.assertNotIn("danaco://agent/7/status", listed)
        self.assertEqual(self.read_resource("danaco://agent/7/status")["error"]["code"], mcp_resources.CODE_NOT_FOUND)

    def test_partial_registry_file_is_skipped(self) -> None:
        self.started()
        key = A.registry_key(A.read_json(os.path.join(A.agent_dir(SESSION, 1), "agent.json")))
        path = RG.entry_path(key)
        good = Path(path).read_text(encoding="utf-8")
        Path(path).write_text(good[: len(good) // 2], encoding="utf-8")
        entries, partial = W.session_entries(SESSION)
        self.assertEqual((entries, partial), ([], True))
        Path(path).write_text(good, encoding="utf-8")
        self.assertEqual(len(W.session_entries(SESSION)[0]), 1)

    def test_resume_by_send_restarts_observer(self) -> None:
        self.started()
        W.stop()
        self.assertFalse(W.running())
        self.set_state(1, "zakonczony", koniec=A.teraz())
        AGENTS.tool_send({"number": 1, "text": "kolejny etap tej samej pracy"})
        self.assertTrue(W.running())


class ResourceTests(WatchCase):
    def test_result_and_status_and_agents_resources(self) -> None:
        self.started()
        self.write_result()
        self.set_state(1, "zakonczony", koniec=A.teraz(), tur=3, koszt_laczny_usd=0.75, ostatni_krok="ostatni krok próbny")
        result = self.read_resource("danaco://agent/1/result")["result"]["contents"][0]
        self.assertEqual((result["mimeType"], result["text"]), ("text/plain", RESULT_TEXT))
        status = self.read_resource("danaco://agent/1/status")["result"]["contents"][0]
        self.assertEqual(status["mimeType"], "text/markdown")
        for fragment in ("stan: finished", "model: claude-sonnet-5-5", "tury: 3", "koszt: 0.75 USD", "ostatni krok: ostatni krok próbny"):
            self.assertIn(fragment, status["text"])
        self.assertNotIn("zadanie testowe", status["text"])
        listing = self.read_resource("danaco://agents")["result"]["contents"][0]
        self.assertEqual((listing["mimeType"], listing["text"]), ("text/markdown", AGENTS.tool_list({})))
        uris = [item["uri"] for item in self.request("resources/list")["result"]["resources"]]
        self.assertTrue({"danaco://agent/1/status", "danaco://agent/1/result", "danaco://agents"} <= set(uris))
        templates = [item["uriTemplate"] for item in self.request("resources/templates/list")["result"]["resourceTemplates"]]
        self.assertTrue({W.STATUS_URI, W.RESULT_URI} <= set(templates))

    def test_result_listed_only_for_final_states_with_file(self) -> None:
        self.started()
        self.write_result()
        before = [item["uri"] for item in self.request("resources/list")["result"]["resources"]]
        self.assertNotIn("danaco://agent/1/result", before)
        self.set_state(1, "zakonczony", koniec=A.teraz())
        after = [item["uri"] for item in self.request("resources/list")["result"]["resources"]]
        self.assertIn("danaco://agent/1/result", after)
        os.remove(os.path.join(A.agent_dir(SESSION, 1), W.RESULT_FILE))
        self.assertEqual(self.read_resource("danaco://agent/1/result")["error"]["code"], mcp_resources.CODE_NOT_FOUND)

    def test_non_digit_number_is_invalid_params(self) -> None:
        self.started()
        for uri in ("danaco://agent/x/status", "danaco://agent/1x/result", "danaco://agent/-1/status"):
            self.assertEqual(self.read_resource(uri)["error"]["code"], mcp_resources.CODE_INVALID, uri)

    def test_unknown_number_is_not_found(self) -> None:
        self.started()
        self.assertEqual(self.read_resource("danaco://agent/9/status")["error"]["code"], mcp_resources.CODE_NOT_FOUND)
        self.assertEqual(self.read_resource("danaco://agent/9/result")["error"]["code"], mcp_resources.CODE_NOT_FOUND)


class SessionSummaryTests(WatchCase):
    def test_session_json_has_agents_section_without_task_text(self) -> None:
        self.started()
        self.set_state(1, "zakonczony", koniec=A.teraz(), tur=5)
        path = Path(results_output.session_dir(SESSION)) / "session.json"

        def finished() -> bool:
            try:
                return json.loads(path.read_text(encoding="utf-8"))["agents"][0]["state"] == "finished"
            except (OSError, ValueError, KeyError, IndexError):
                return False

        self.assertTrue(self.wait(finished, 4.0))
        document = json.loads(path.read_text(encoding="utf-8"))
        agent = document["agents"][0]
        self.assertEqual(sorted(agent), sorted(["number", "state", "type", "model", "started_at", "cost_usd", "turns", "last_step"]))
        self.assertEqual(agent["turns"], 5)
        self.assertNotIn("zadanie testowe", json.dumps(document, ensure_ascii=False))

    def test_read_session_agents_is_read_state(self) -> None:
        self.started()
        self.foreign_entry(number=1, session="inna")
        self.assertIs(RG.read_session_agents, RG.read_state)
        rows = RG.read_session_agents(SESSION)
        self.assertEqual([row["number"] for row in rows], [1])


class LifecycleTests(WatchCase):
    def test_observer_exits_after_sixty_idle_seconds(self) -> None:
        now = [1000.0]
        with mock.patch.object(W, "_clock", lambda: now[0]):
            self.started()
            self.set_state(1, "zakonczony", koniec=A.teraz())
            self.assertTrue(self.wait(lambda: W._PREVIOUS.get(1) == "finished"))
            time.sleep(0.2)
            self.assertTrue(W.running())
            now[0] += W.IDLE_EXIT_S - 1
            time.sleep(0.2)
            self.assertTrue(W.running())
            now[0] += 2
            self.assertTrue(self.wait(lambda: not W.running(), 2.0))
            AGENTS.tool_send({"number": 1, "text": "wznowienie po zakończeniu obserwatora"})
            self.assertTrue(W.running())

    def test_active_agent_keeps_observer_alive(self) -> None:
        now = [1000.0]
        with mock.patch.object(W, "_clock", lambda: now[0]):
            self.started()
            now[0] += 3 * W.IDLE_EXIT_S
            time.sleep(0.3)
            self.assertTrue(W.running())


class ContractTests(unittest.TestCase):
    def test_tools_list_unchanged(self) -> None:
        """`tools/list` załadowanego serwera jest tożsame ze zrzutem `tools_list.txt` (jedno źródło dla wszystkich testów serwera agentów)."""
        listing = json.loads(json.dumps(AGENTS.tools_list()))
        digest = hashlib.sha256(json.dumps(listing, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(digest, TOOLS_LIST_SHA256)

    def test_server_modules_do_not_reference_gateway_files(self) -> None:
        """Serwer agentów nie czyta widoku bramy sesji (`sessions.json`) ani `preview.json`.

        Moduły obserwatora i serwera nie zawierają ścieżki katalogu bramy w ogóle; `background_agents.py` ma ją od początku wyłącznie dla pliku
        limitów kont (`timeout-accounts.json`), a stałą widoku sesji bramy (`GATEWAY_SESSIONS`) trzyma tylko proces publikujący (`agent_registry`)."""
        needle = "/run/danaco-api-gateway"
        for name in ("agent_watch.py", "danaco-agents-mcp.py", "agent_display.py"):
            self.assertNotIn(needle, (MCP / name).read_text(encoding="utf-8"), name)
        background = (MCP / "background_agents.py").read_text(encoding="utf-8")
        self.assertNotIn("sessions.json", background)
        self.assertNotIn("gateway_sessions", background)
        # `danaco-agents-mcp.py` wspomina `preview.json` od początku wyłącznie w komentarzu o nazwach stanów; obserwator nie wspomina go wcale.
        for name, forbidden_names in (("agent_watch.py", ("gateway_sessions", "GATEWAY_SESSIONS", "preview.json", "sessions.json")),
                                      ("danaco-agents-mcp.py", ("gateway_sessions", "GATEWAY_SESSIONS", "sessions.json"))):
            source = (MCP / name).read_text(encoding="utf-8")
            for forbidden in forbidden_names:
                self.assertNotIn(forbidden, source, f"{name}: {forbidden}")


if __name__ == "__main__":
    unittest.main()
