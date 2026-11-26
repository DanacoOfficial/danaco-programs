# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy rejestru agentów w tle (`agent_registry.py`) i jego użycia w `background_agents.py`: pułap łączny wszystkich sesji,
guard głębokości, dane podglądu dla aplikacji desktop, skracanie wyniku oraz środowisko serwera `danaco-agents-mcp`.

Uruchomienie: python3 tests/test_agent_registry.py. Rejestr i stan agentów leżą w katalogu tymczasowym; proces w tle nie jest uruchamiany.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import threading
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

import agent_registry as RG  # noqa: E402
import background_agents as A  # noqa: E402

LAUNCH_ENABLED = {"DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED": "1"}
SECRETS = {"CLAUDE_CODE_MESSAGING_TOKEN": "t1", "ANTHROPIC_AUTH_TOKEN": "t2", "PROJECT_SECRET": "t3", "DANACO_API_KEY": "t4"}
NO_VIEW = {"sesja": 0, "serwer": 0, "niepelne": False, "stan_kont": {}, "konfig_kont": {}}


def make_agent(account: str, session: str, number: int, **fields) -> dict:
    data = {"nr": number, "id": f"{account}-{session}-{number}", "sesja": session, "typ": "ogolny", "model": "claude-sonnet-5-5",
            "opis": f"cel {number}", "zadanie": "zadanie", "stan": "pracuje", "start": A.teraz(), "koniec": None,
            "konto_systemowe": account, "pid_runnera": os.getpid(), "tur": 2, "koszt_laczny_usd": 0.5,
            "uzycie": {"input_tokens": 10, "output_tokens": 20}, "konto_modelu": "gateway", "ostatni_krok": "krok"}
    data.update(fields)
    return data


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner,
                      A.ordering_state_dir, A.main_session_dir, A.hook_log, RG.registry_dir)
        A.base_dir = lambda konto=None: os.path.join(self.tmp.name, "agents")
        A.system_account = lambda: "danaco-official"
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.launch_runner = lambda katalog: os.getpid()
        A.ordering_state_dir = lambda: ""
        A.main_session_dir = lambda sesja: ""
        A.hook_log = lambda sesja, zdarzenie, opis: None
        RG.registry_dir = lambda: os.path.join(self.tmp.name, "registry")
        self.cwd = os.path.join(self.tmp.name, "project")
        os.makedirs(self.cwd)
        self.environment = mock.patch.dict(os.environ, LAUNCH_ENABLED, clear=False)
        self.environment.start()
        for name in [k for k in os.environ if (k.startswith("DANACO_CODE_CLI_") and k not in LAUNCH_ENABLED) or k in ("DANACO_SUBAGENT", "DANACO_SUBAGENT_DEPTH", "DANACO_SUBAGENT_AGENTS_ALLOWED", "CLAUDE_CODE_SESSION_ID")
                     or (k.startswith("DANACO_CODE_CLI_") and k not in LAUNCH_ENABLED)]:
            os.environ.pop(name)

    def tearDown(self) -> None:
        self.environment.stop()
        (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
         A.main_session_dir, A.hook_log, RG.registry_dir) = self.saved
        self.tmp.cleanup()

    def register(self, data: dict) -> None:
        RG.ensure_dir()
        key = A.registry_key(data)
        RG.write_json_atomic(RG.entry_path(key), RG.entry_from_agent(key, data))

    def start(self, session: str = "s1", **parameters) -> dict:
        return A.launch(session, "ogolny", "zadanie testowe", katalog_roboczy=self.cwd, czekaj_s=0, **parameters)


class TotalLimitTests(Base):
    def test_agent_number_1001_is_rejected(self) -> None:
        for index in range(1000):
            self.register(make_agent(f"account{index % 4}", f"session{index // 4}", index % 4 + 1))
        self.assertEqual(RG.running_count(), 1000)
        with self.assertRaisesRegex(A.AgentError, "pułap łączny 1000"):
            self.start("fresh")
        self.assertEqual(RG.running_count(), 1000)
        self.assertFalse(os.path.exists(A.agent_dir("fresh", 1)))

    def test_finished_and_dead_agents_do_not_hold_a_slot(self) -> None:
        for index in range(999):
            self.register(make_agent("account", f"session{index}", 1))
        self.register(make_agent("account", "dead", 1, pid_runnera=2 ** 22 + 11))
        self.register(make_agent("account", "ready", 1, stan="gotowy", koniec=A.teraz()))
        self.assertEqual(RG.running_count(), 999)
        self.assertEqual(self.start("fresh")["nr"], 1)
        self.assertEqual(RG.running_count(), 1000)
        with self.assertRaisesRegex(A.AgentError, "pułap łączny"):
            self.start("next")

    def test_reservation_is_atomic_for_parallel_calls(self) -> None:
        outcomes: list[str] = []

        def reserve(index: int) -> None:
            try:
                RG.reserve(f"account.s{index}.001", make_agent("account", f"s{index}", 1), limit=5)
                outcomes.append("ok")
            except RG.TotalLimitReached:
                outcomes.append("refused")

        threads = [threading.Thread(target=reserve, args=(n,)) for n in range(20)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual((outcomes.count("ok"), outcomes.count("refused")), (5, 15))

    def test_resuming_a_finished_agent_is_subject_to_the_limit(self) -> None:
        data = self.start("s1")
        path = os.path.join(A.agent_dir("s1", data["nr"]), "agent.json")
        A.write_json(path, dict(A.read_json(path), stan="gotowy", koniec=A.teraz(), pid_runnera=2 ** 22 + 3, sesja_zalozona=True,
                                 sesja_cli="x"))
        for index in range(1000):
            self.register(make_agent("account", f"other{index}", 1))
        with self.assertRaisesRegex(A.AgentError, "pułap łączny"):
            A.message("s1", data["nr"], "wznów")

    def test_per_session_limit_stays_separate(self) -> None:
        config = {**A.load_config(), "limit_jednoczesnych": 1}
        with mock.patch.object(A, "load_config", lambda: config):
            self.start("s1")
            with self.assertRaisesRegex(A.AgentError, "Limit 1 jednocześnie"):
                self.start("s1")
            self.start("s2")


class DepthGuardTests(Base):
    def test_agent_process_starts_its_own_agents(self) -> None:
        os.environ["DANACO_SUBAGENT"] = "1"
        agent = self.start("s1")
        self.assertEqual((agent["depth"], agent["max_depth"]), (2, 2))
        environment = A.background_environment(agent)
        self.assertEqual((environment["DANACO_SUBAGENT_DEPTH"], environment["DANACO_SUBAGENT_AGENTS_ALLOWED"]), ("2", "0"))

    def test_agent_of_an_agent_does_not_start_agents(self) -> None:
        os.environ["DANACO_SUBAGENT"] = "1"
        os.environ["DANACO_SUBAGENT_DEPTH"] = "2"
        with self.assertRaisesRegex(A.AgentError, "głębokość: 2"):
            self.start("s1")
        self.assertEqual(RG.running_count(), 0)

    def test_main_agent_passes_depth_one(self) -> None:
        agent = self.start("main-session")
        self.assertEqual(agent["depth"], 1)
        environment = A.background_environment(agent)
        self.assertEqual((environment["DANACO_SUBAGENT_DEPTH"], environment["DANACO_SUBAGENT_AGENTS_ALLOWED"]), ("1", "1"))

    def test_session_registered_as_agent_has_depth_one(self) -> None:
        self.register(make_agent("danaco-official", "s0", 1, id="agent-uuid", sesja_cli="agent-uuid"))
        os.environ["CLAUDE_CODE_SESSION_ID"] = "agent-uuid"
        self.assertEqual(A.agent_depth(), 1)
        self.assertEqual(self.start("agent-uuid")["depth"], 2)

    def test_running_limits_of_main_agent_and_subagent(self) -> None:
        config = {**A.load_config(), "limit_jednoczesnych": 1000, "main_running_limit": 2, "subagent_running_limit": 1}
        with mock.patch.object(A, "load_config", lambda: config):
            self.start("main-session")
            self.start("main-session")
            with self.assertRaisesRegex(A.AgentError, "Limit 2 jednocześnie"):
                self.start("main-session")
            os.environ["DANACO_SUBAGENT"] = "1"
            self.start("agent-session")
            with self.assertRaisesRegex(A.AgentError, "Limit 1 jednocześnie"):
                self.start("agent-session")

    def test_end_of_subagent_turn_reaches_the_parent_agent(self) -> None:
        parent = self.start("main-session")
        os.environ["DANACO_SUBAGENT"] = "1"
        child = self.start(parent["id"])
        self.assertEqual(A.parent_agent(parent["id"]), ("main-session", parent["nr"]))
        self.assertIsNone(A.parent_agent("main-session"))
        A.notify_parent(A.agent_dir(parent["id"], child["nr"]))
        skrzynka = Path(A.agent_dir("main-session", parent["nr"])) / "skrzynka"
        texts = " ".join(path.read_text(encoding="utf-8") for path in sorted(skrzynka.iterdir()))
        self.assertIn(f"[danaco-agent] #{child['nr']}", texts)
        self.assertIn(f"AgentResult {child['nr']}", texts)

    def test_default_limits(self) -> None:
        config = {"limit_jednoczesnych": 1000}
        self.assertEqual((A.running_limit(config, 0), A.running_limit(config, 1), A.max_depth(config)), (100, 10, 2))
        self.assertEqual(A.running_limit({"limit_jednoczesnych": 5}, 0), 5)


class PreviewTests(Base):
    def test_session_tree_with_goal_state_and_usage(self) -> None:
        self.register(make_agent("danaco-official", "main", 1, koszt_laczny_usd=1.25, opis="Pierwszy cel"))
        self.register(make_agent("danaco-official", "main", 2, stan="gotowy", koniec=A.teraz(), opis="Drugi cel", tur=4))
        self.register(make_agent("danaco-nexus-agent", "second", 1, stan="blad", opis="Trzeci cel"))
        preview = RG.build_preview()
        self.assertEqual((preview["schema_version"], preview["total_limit"]), (1, 1000))
        self.assertEqual(preview["totals"], {"running": 1, "agents": 3, "cost_usd": 2.25})
        sessions = {(s["account"], s["session"]): s for s in preview["sessions"]}
        main = sessions[("danaco-official", "main")]
        self.assertEqual(main["role"], "main")
        self.assertEqual([(a["number"], a["goal"], a["state"]) for a in main["agents"]],
                         [(1, "Pierwszy cel", "working"), (2, "Drugi cel", "ready")])
        self.assertEqual(main["agents"][0]["usage"], {"cost_usd": 1.25, "turns": 2, "input_tokens": 10, "output_tokens": 20,
                                                      "cache_read_tokens": 0, "cache_write_tokens": 0})
        self.assertEqual(sessions[("danaco-nexus-agent", "second")]["agents"][0]["state"], "error")

    def test_gateway_view_adds_pool_account_and_usage(self) -> None:
        view = Path(self.tmp.name, "sessions.json")
        view.write_text(json.dumps({"version": 1, "sessions": {
            "main": {"parent_session": "", "role": "main", "profile": "danaco-official", "account": "pool-2", "requests": 7,
                     "input_tokens": 100, "output_tokens": 50},
            "danaco-official-main-1": {"parent_session": "main", "role": "background", "account": "pool-4", "requests": 3,
                                       "errors": 1, "input_tokens": 30, "output_tokens": 20, "cache_read_input_tokens": 5,
                                       "last_seen": "2026-10-25T10:00:00Z", "last_status": 200}}}), encoding="utf-8")
        self.register(make_agent("danaco-official", "main", 1, id="danaco-official-main-1"))
        with mock.patch.object(RG, "GATEWAY_SESSIONS", str(view)):
            preview = RG.build_preview()
        node = preview["sessions"][0]
        self.assertEqual((node["gateway"]["pool_account"], node["gateway"]["requests"], node["profile"]), ("pool-2", 7, "danaco-official"))
        gateway = node["agents"][0]["gateway"]
        self.assertEqual((gateway["pool_account"], gateway["errors"], gateway["cache_read_tokens"], gateway["last_status"]),
                         ("pool-4", 1, 5, 200))
        with mock.patch.object(RG, "GATEWAY_SESSIONS", str(view) + ".missing"):
            self.assertIsNone(RG.build_preview()["sessions"][0]["agents"][0]["gateway"])

    def test_entry_and_preview_file_after_start(self) -> None:
        data = self.start("main")
        self.assertFalse(Path(RG.registry_dir(), "preview.json").exists())
        self.assertTrue(RG.write_preview())
        self.assertEqual(os.stat(Path(RG.registry_dir(), "preview.json")).st_mode & 0o777, 0o640)
        preview = json.loads(Path(RG.registry_dir(), "preview.json").read_text(encoding="utf-8"))
        agent = preview["sessions"][0]["agents"][0]
        self.assertEqual((preview["sessions"][0]["session"], agent["number"], agent["state"]), ("main", data["nr"], "starting"))
        path = RG.entry_path(A.registry_key(data))
        entry = json.loads(Path(path).read_text(encoding="utf-8"))
        self.assertEqual((entry["role"], entry["parent_session"], entry["account"]), ("background", "main", "danaco-official"))
        self.assertNotIn("zadanie", entry)
        self.assertLessEqual(len(entry["goal"]), 120)
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o644)

    def test_publish_creates_missing_registry_directory(self) -> None:
        # Czysta maszyna: katalog rejestru (i jego rodzic) nie istnieje; publish zakłada go z prawami 1777.
        directory = Path(self.tmp.name, "cache", "system", "background-agents")
        RG.registry_dir = lambda: str(directory)
        self.assertTrue(RG.publish(once=True))
        self.assertEqual(os.stat(directory).st_mode & 0o7777, 0o1777)
        self.assertEqual(os.stat(directory / "preview.json").st_mode & 0o777, 0o640)

    def test_publish_reports_failed_write_instead_of_staying_silent(self) -> None:
        # Katalogu nie da się założyć (w ścieżce jest plik): publish zgłasza przyczynę na stderr i zwraca False.
        blocker = Path(self.tmp.name, "blocker")
        blocker.write_text("", encoding="utf-8")
        RG.registry_dir = lambda: str(blocker / "background-agents")
        with mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertFalse(RG.publish(once=True))
        self.assertIn("nie zapisano danych podglądu", stderr.getvalue())
        self.assertIn(str(blocker / "background-agents" / "preview.json"), stderr.getvalue())

    def test_internal_states_have_english_counterparts(self) -> None:
        self.assertEqual(set(RG.STATE_NAMES), {"uruchamianie", "pracuje", "gotowy", "zakonczony", "blad", "zatrzymany"})
        self.assertEqual(set(RG.STATE_NAMES.values()), {"starting", "working", "ready", "finished", "error", "stopped"})


class ResultTests(Base):
    def test_report_is_truncated_and_full_text_is_in_a_file(self) -> None:
        body = "\n".join(f"wiersz {i} " + "x" * 40 for i in range(1000))
        directory = A.agent_dir("s1", 1)
        os.makedirs(os.path.join(directory, "skrzynka"))
        A.write_json(os.path.join(directory, "agent.json"),
                      make_agent("danaco-official", "s1", 1, stan="gotowy", koniec=A.teraz(), wynik=body))
        with mock.patch.object(A, "view_context", lambda sesja: NO_VIEW):
            short = A.agent_description(A.load("s1", 1))
            full = A.agent_description(A.load("s1", 1), pelny=True)
        path = os.path.join(directory, "wynik.txt")
        self.assertIn("skrócony do 40 wierszy / 4000 znaków", short)
        self.assertLessEqual(len(short), 4000 + 1500)
        self.assertLessEqual(len(full), A.FULL_RESULT_LIMIT + 1500)
        self.assertIn(path, short)
        self.assertIn(f"całość w pliku: {path}", full)
        self.assertEqual(Path(path).read_text(encoding="utf-8"), body)


class ServerEnvironmentTests(unittest.TestCase):
    def test_agents_server_environment_has_no_tokens(self) -> None:
        env = {**os.environ, **SECRETS, "DANACO_CODE_CLI_TEST": "1"}
        for name in ("DANACO_SUBAGENT", "CLAUDE_CODE_SESSION_ID"):
            env.pop(name, None)
        process = subprocess.Popen([sys.executable, str(MCP / "danaco-agents-mcp.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   text=True, env=env)
        process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n")
        process.stdin.flush()
        tools = json.loads(process.stdout.readline())["result"]["tools"]
        entries = Path(f"/proc/{process.pid}/environ").read_bytes().decode().split("\0")
        names = {entry.split("=", 1)[0] for entry in entries if entry}
        process.stdin.close()
        process.wait(timeout=30)
        self.assertEqual({t["name"] for t in tools}, {"danaco_agent_start", "danaco_agent_result", "danaco_agent_send", "danaco_agent_stop", "danaco_agent_list"})
        for name in SECRETS:
            self.assertNotIn(name, names)
        self.assertIn("DANACO_CODE_CLI_TEST", names)


if __name__ == "__main__":
    unittest.main()
