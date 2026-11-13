# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy pulpitu sesji `session.json` (`session_summary.py`): liczniki z dziennika, zadania, zadania w tle, agenci, budowa z plików
przy kilku serwerach jednej sesji, maskowanie, przełączniki i ograniczanie liczby zapisów.

Serwery działają w procesie testu na rdzeniu `mcp_core` (odpowiedzi trafiają do listy); drugi serwer jednej sesji działa jako
podproces stdio, więc dowodzi budowy obrazu z plików, a nie z pamięci procesu."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent_registry
import files_read_tools as file_tools
import mcp_core as core
import results_output
import session_summary
import shell_jobs
import tasks_store
from module_loader import load_module

TASKS = load_module("danaco_tasks_mcp_summary", MCP / "danaco-tasks-mcp.py")
SHELL = load_module("danaco_shell_mcp_summary", MCP / "danaco-shell-mcp.py", register=True)

SESSION = "sess-summary"
CONTROL_PREFIXES = ("DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_MAIN_AGENT_", "DANACO_CODE_CLI_MAIN_AGENT_")
KEEP = ("DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR", "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE", "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR", "DANACO_CODE_CLI_TOOLS_TASKS_DIR",
        "DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIR", "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT", "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL", "DANACO_CODE_CLI_TOOLS_FILES_STATE_DIR",
        "DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED")


class SummaryCase(unittest.TestCase):
    """Osobne katalogi tymczasowe; trzy serwery (pliki, zadania, powłoka) wysyłają odpowiedzi do listy."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.tmp.name))
        (self.root / "protected").mkdir()
        (self.root / "work").mkdir()
        self.env = mock.patch.dict(os.environ, {
            "TMPDIR": str(self.root), "CLAUDE_CODE_SESSION_ID": SESSION, "CLAUDE_CONFIG_DIR": str(self.root / "config"),
            "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR": str(self.root / "results"),
            "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE": str(self.root / "audit.jsonl"), "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR": str(self.root / "cache"),
            "DANACO_CODE_CLI_TOOLS_TASKS_DIR": str(self.root / "tasks"), "DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIR": str(self.root / "jobs"),
            "DANACO_CODE_CLI_TOOLS_FILES_STATE_DIR": str(self.root / "state"), "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full",
            "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "1", "DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED": str(self.root / "protected")})
        self.env.start()
        for name in [n for n in os.environ if n.startswith(CONTROL_PREFIXES) and n not in KEEP]:
            os.environ.pop(name)
        os.environ.pop("DANACO_SESSION", None)
        os.environ.pop("MAX_MCP_OUTPUT_TOKENS", None)
        session_summary._SLOTS.clear()
        session_summary._SCANS.clear()
        SHELL._MANAGERS.clear()
        self.out: list = []
        self.files = core.Server("danaco-files-mcp", "test", file_tools.tool_specs, "instructions", area="FILES", emit=self.out.append)
        self.tasks = core.Server("danaco-tasks-mcp", "test", TASKS.tool_definitions, TASKS.INSTRUCTIONS, area="TASKS", emit=self.out.append)
        self.shell = core.Server("danaco-shell-mcp", "test", lambda: SHELL.TOOLS, SHELL.INSTRUCTIONS, names=list(SHELL.TOOLS), area="SHELL",
                                 emit=self.out.append)

    def tearDown(self) -> None:
        for manager in list(SHELL._MANAGERS.values()):
            for job in manager.list_jobs():
                if not job.finished:
                    manager.stop(job, "KILL", 0.2)
        SHELL._MANAGERS.clear()
        session_summary.flush()
        self.env.stop()
        self.tmp.cleanup()

    # -- narzędzia pomocnicze
    def invoke(self, server: core.Server, name: str, arguments: dict) -> dict:
        self.out.clear()
        server.handle({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": name, "arguments": arguments}}, sync=True)
        self.assertEqual(len(self.out), 1)
        return self.out[0]["result"]

    def read(self, path: str | Path) -> dict:
        return self.invoke(self.files, "danaco_read", {"file_path": str(path)})

    def put(self, name: str, text: str) -> Path:
        path = self.root / "work" / name
        path.write_text(text, encoding="utf-8")
        return path

    def create_task(self, subject: str, **fields) -> str:
        return self.invoke(self.tasks, "danaco_task_create", {"subject": subject, **fields})["structuredContent"]["created"][0]

    @property
    def directory(self) -> Path:
        return Path(results_output.session_dir(SESSION))

    def summary(self) -> dict:
        return json.loads((self.directory / "session.json").read_text(encoding="utf-8"))

    def await_summary(self, condition, seconds: float = 8.0) -> dict:
        """Pulpit po spełnieniu warunku (zapisy w oknie 500 ms łączą się w jeden, więc stan końcowy pojawia się z opóźnieniem)."""
        end, last = time.time() + seconds, None
        while time.time() < end:
            try:
                last = self.summary()
            except (OSError, ValueError):
                last = None
            if last is not None and condition(last):
                return last
            time.sleep(0.05)
        self.fail(f"Pulpit nie osiągnął oczekiwanego stanu: {json.dumps(last, ensure_ascii=False)[:1500]}")


class CountersTests(SummaryCase):
    def test_fresh_session_after_one_read(self):
        self.read(self.put("a.txt", "treść\n"))
        data = self.summary()  # pierwszy zapis jest natychmiastowy
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["session"], SESSION)
        self.assertEqual(data["server"], "danaco-files-mcp")
        self.assertEqual(data["counters"]["calls"], 1)
        self.assertEqual(data["counters"]["ok"], 1)
        self.assertFalse(data["counters"]["partial"])
        self.assertEqual(data["tasks"]["total"], 0)
        self.assertEqual(data["jobs"], [])
        self.assertEqual(data["agents"], [])
        self.assertEqual(data["running"], [])
        self.assertEqual(len(data["last_events"]), 1)
        self.assertEqual(data["results_dir"], str(self.directory))
        self.assertEqual(oct((self.directory / "session.json").stat().st_mode & 0o777), "0o660")
        self.assertTrue(all(len(text) <= 200 for text in data["last_events"]))

    def test_denied_and_overflow_are_counted(self):
        secret = self.root / "protected" / "secret.txt"
        secret.write_text("x\n", encoding="utf-8")
        big = self.put("big.txt","".join(f"wiersz {i} xxxxxxxxxxxxxxxxxxxxxxxxxxxx\n" for i in range(400)))
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS": "500"}):
            self.read(secret)
            self.read(big)
        data = self.await_summary(lambda d: d["counters"]["calls"] == 2)
        self.assertEqual(data["counters"]["denied"], 1)
        self.assertEqual(data["counters"]["truncated"], 1)
        self.assertIn("wyniki ucięte: 1", data["warnings"])

    def test_incremental_scan_recounts_after_file_shrinks_or_is_replaced(self):
        self.read(self.put("a.txt", "a\n"))
        self.read(self.put("b.txt", "b\n"))
        self.await_summary(lambda d: d["counters"]["calls"] == 2)
        scan = session_summary._SCANS[str(self.directory)]
        offset = scan["offset"]
        self.assertGreater(offset, 0)
        log = self.directory / "activity.jsonl"
        first_line = log.read_bytes().split(b"\n")[0] + b"\n"
        log.write_bytes(first_line)  # plik zmalał
        data = session_summary.build(str(self.directory))
        self.assertEqual(data["counters"]["calls"], 1)
        log.unlink()
        self.assertEqual(session_summary.build(str(self.directory))["counters"]["calls"], 0)

    def test_running_calls_without_end_event_are_listed(self):
        rows = [{"v": 1, "seq": 1, "ts": "2026-11-05T10:00:00Z", "tool": "shell", "status": "running", "phase": "start", "target": "sleep 9",
                 "corr": "c1"},
                {"v": 1, "seq": 2, "ts": "2026-11-05T10:00:01Z", "tool": "web_fetch", "status": "running", "phase": "start", "target": "http://x",
                 "corr": "c2"},
                {"v": 1, "seq": 3, "ts": "2026-11-05T10:00:02Z", "tool": "web_fetch", "status": "ok", "phase": "end", "target": "http://x",
                 "corr": "c2"}]
        self.directory.mkdir(parents=True)
        (self.directory / "activity.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows) + '{"niepełny', encoding="utf-8")
        data = session_summary.build(str(self.directory))
        self.assertEqual(data["running"], [{"tool": "shell", "target": "sleep 9", "since": "2026-11-05T10:00:00Z", "progress_pct": None}])
        self.assertEqual(data["counters"]["calls"], 1)  # niepełny ostatni wiersz nie jest liczony


class SourcesTests(SummaryCase):
    def test_tasks_counters(self):
        self.create_task("pierwsze", due="2000-01-01")
        self.create_task("drugie", blockedBy=["1"])
        self.create_task("trzecie", status="blocked")
        data = self.await_summary(lambda d: d["tasks"]["total"] == 3)
        self.assertEqual(data["tasks"]["open"], 3)
        self.assertEqual(data["tasks"]["blocked"], 1)
        self.assertEqual(data["tasks"]["overdue"], 1)
        self.assertEqual(data["tasks"]["ready"], 1)
        self.assertEqual(data["tasks"]["pending"], 2)
        self.assertIn("zadania po terminie: 1", data["warnings"])

    def test_background_job_state(self):
        result = self.invoke(self.shell, "danaco_shell", {"command": "sleep 1", "background": True, "label": "pauza"})
        self.assertFalse(result["isError"])
        running = self.await_summary(lambda d: d["jobs"] and d["jobs"][0]["state"] == "running")
        self.assertEqual(running["jobs"][0]["label"], "pauza")
        self.assertIsNone(running["jobs"][0]["exit_code"])
        done = self.await_summary(lambda d: d["jobs"] and d["jobs"][0]["state"] == "done", seconds=20)
        self.assertEqual(done["jobs"][0]["exit_code"], 0)

    def test_agents_of_this_session_only_without_task_text(self):
        registry = self.root / "registry"
        registry.mkdir()
        entry = {"key": "k1", "session": SESSION, "number": 2, "state": "working", "type": "agent", "model": "m", "goal": "TAJNE ZADANIE",
                 "started_at": "2026-11-05T10:00:00Z", "last_step": "x" * 300, "usage": {"cost_usd": 0.5, "turns": 3}}
        other = dict(entry, key="k2", session="inna-sesja", number=1)
        for item in (entry, other):
            (registry / f"{item['key']}.json").write_text(json.dumps(item), encoding="utf-8")
        with mock.patch.object(agent_registry, "registry_dir", return_value=str(registry)):
            data = session_summary.build(str(self.directory), session=SESSION)
        self.assertEqual(len(data["agents"]), 1)
        agent = data["agents"][0]
        self.assertEqual((agent["number"], agent["state"], agent["cost_usd"], agent["turns"]), (2, "working", 0.5, 3))
        self.assertLessEqual(len(agent["last_step"]), 120)
        self.assertNotIn("TAJNE", json.dumps(data))

    def test_missing_sources_give_zeros_and_empty_lists(self):
        data = session_summary.build(str(self.directory))
        self.assertEqual(data["tasks"], dict.fromkeys(session_summary.TASK_KEYS, 0))
        self.assertEqual((data["jobs"], data["running"], data["last_events"]), ([], [], []))
        self.assertEqual(data["results"]["files"], 0)

    def test_readers_work_without_core(self):
        path = self.root / "tasks" / "s.json"
        store = tasks_store.TaskStore(str(path))
        store.create([{"subject": "a", "due": "2000-01-01T00:00"}, {"subject": "b", "status": "completed"}])
        self.assertEqual(tasks_store.read_state(str(path))["done"], 1)
        self.assertEqual(tasks_store.read_state(str(path))["overdue"], 1)
        self.assertEqual(tasks_store.read_state(str(self.root / "missing.json"))["total"], 0)
        self.assertEqual(shell_jobs.read_state(str(self.root / "missing"), "s"), [])

    def test_task_store_reports_changes_to_notify_hook(self):
        reasons: list[str] = []
        store = tasks_store.TaskStore(str(self.root / "tasks" / "n.json"), notify=reasons.append)
        store.create([{"subject": "a"}])
        store.update(["1"], {"status": "completed"})
        self.assertEqual(reasons, ["tasks", "tasks"])

    def test_notify_failure_does_not_break_the_change(self):
        def broken(_reason: str) -> None:
            raise RuntimeError("awaria pulpitu")
        store = tasks_store.TaskStore(str(self.root / "tasks" / "b.json"), notify=broken)
        self.assertEqual(store.create([{"subject": "a"}])["created"], ["1"])


class MultiProcessTests(SummaryCase):
    """Drugi serwer jednej sesji jako osobny proces: pulpit składa się z plików obu serwerów."""

    def spawn_tasks_server(self, subject: str) -> None:
        env = {k: v for k, v in os.environ.items() if not k.startswith(CONTROL_PREFIXES) or k in KEEP}
        env.update(HOME=str(self.root))
        call = {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "danaco_task_create", "arguments": {"subject": subject}}}
        subprocess.run([sys.executable, str(MCP / "danaco-tasks-mcp.py")], input=json.dumps(call) + "\n", text=True, capture_output=True,
                       env=env, timeout=60, check=True)

    def test_files_server_then_tasks_server(self):
        self.read(self.put("a.txt", "a\n"))
        self.spawn_tasks_server("z drugiego procesu")
        data = self.summary()  # zapis końcowy podprocesu jest ostatnim zapisem
        self.assertEqual(data["counters"]["calls"], 2)
        self.assertEqual(data["tasks"]["total"], 1)
        self.assertEqual(data["server"], "danaco-tasks-mcp")

    def test_tasks_server_then_files_server(self):
        self.spawn_tasks_server("z drugiego procesu")
        self.read(self.put("a.txt", "a\n"))  # proces testu nie zna zadania z pamięci: odczyt z pliku stanu
        data = self.await_summary(lambda d: d["counters"]["calls"] == 2)
        self.assertEqual(data["tasks"]["total"], 1)
        self.assertEqual(data["server"], "danaco-files-mcp")


class MaskingAndSwitchTests(SummaryCase):
    def test_credentials_in_target_are_masked_in_last_events(self):
        secret = "abcdefghijklmnopqrstuvwxyz123456"
        path = self.put(f"TOKEN={secret}.txt", "x\n")
        self.read(path)
        text = (self.directory / "session.json").read_text(encoding="utf-8")
        self.assertNotIn(secret, text)
        self.assertIn("ZAMASKOWANO", self.summary()["last_events"][0])

    def test_switch_off_creates_no_file(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SESSION_SUMMARY": "0"}):
            self.read(self.put("a.txt", "a\n"))
            self.create_task("zadanie")
            session_summary.flush()
        self.assertTrue((self.directory / "activity.jsonl").exists())
        self.assertFalse((self.directory / "session.json").exists())
        self.assertFalse((self.directory / "session.json.lock").exists())

    def test_core_head_off_creates_no_file(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_ENABLED": "0"}):
            self.read(self.put("a.txt", "a\n"))
        self.assertFalse((self.directory / "session.json").exists())

    def test_all_strings_are_short_and_masked(self):
        data = session_summary._clean({"a": "x" * 500, "b": ["Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123456789"], "n": 3})
        self.assertLessEqual(len(data["a"]), 200)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz0123456789", json.dumps(data))
        self.assertEqual(data["n"], 3)


class ThrottleTests(SummaryCase):
    def test_burst_of_events_is_merged_and_last_state_is_written(self):
        target = self.put("a.txt", "a\n")
        renames: list[str] = []
        real_replace = os.replace

        def counting(source, destination, *args, **kwargs):
            if str(destination).endswith("session.json"):
                renames.append(str(destination))
            return real_replace(source, destination, *args, **kwargs)

        started = time.time()
        with mock.patch("os.replace", side_effect=counting):
            for _ in range(200):
                self.invoke(self.files, "danaco_read", {"file_path": str(target)})
            elapsed = time.time() - started
            data = self.await_summary(lambda d: d["counters"]["calls"] == 200)
        self.assertEqual(data["counters"]["calls"], 200)
        self.assertGreaterEqual(len(renames), 1)
        self.assertLessEqual(len(renames), int(elapsed / session_summary.WINDOW_S) + 4)
        self.assertLess(len(renames), 100)

    def test_first_refresh_is_immediate_and_later_ones_wait_for_the_window(self):
        self.read(self.put("a.txt", "a\n"))
        self.assertEqual(self.summary()["counters"]["calls"], 1)
        self.read(self.put("b.txt", "b\n"))
        self.assertEqual(self.summary()["counters"]["calls"], 1)  # w oknie: zapis dopiero po jego upływie
        self.await_summary(lambda d: d["counters"]["calls"] == 2)

    def test_flush_writes_pending_state_immediately(self):
        self.read(self.put("a.txt", "a\n"))
        self.read(self.put("b.txt", "b\n"))
        session_summary.flush()
        self.assertEqual(self.summary()["counters"]["calls"], 2)


if __name__ == "__main__":
    unittest.main()
