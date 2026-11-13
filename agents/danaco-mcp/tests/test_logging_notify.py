# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Dziennik serwera do klienta (`notifications/message`, metoda `logging/setLevel`): serwery po stdio oraz moduł `mcp_notify`."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(MCP))

import mcp_core as core  # noqa: E402
import mcp_notify  # noqa: E402
import result_snapshot  # noqa: E402

SERVERS = {"files": MCP / "danaco-files-mcp.py", "shell": MCP / "danaco-shell-mcp.py"}
CLOCK = re.compile(r"^\d\d:\d\d:\d\dZ ")
TOKEN = "abcdefghijklmnopqrstuvwxyz123456"
LOG_VARIABLE = "DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL"
DENIED = ".ssh/id_ed25519"  # plik klucza w katalogu .ssh konta próbnego: odmowa polityki ścieżek chronionych


class StdioServer:
    """Serwer MCP w osobnym procesie (jak w README, rozdział „Eksploatacja i utrzymanie”); komunikaty wyjścia trafiają do listy `messages` w kolejności zapisu."""

    def __init__(self, kind: str, tmp: str, extra_env: dict[str, str] | None = None, initialize: bool = True) -> None:
        shutil.copytree(result_snapshot.FIXTURES, Path(tmp) / "fx")
        (Path(tmp) / ".ssh").mkdir()
        (Path(tmp) / ".ssh" / "config").write_text("Host przyklad\n  HostName 192.0.2.1\n", encoding="utf-8")
        (Path(tmp) / DENIED).write_text("klucz próbny\n", encoding="utf-8")
        (Path(tmp) / "fx" / "settings.txt").write_text(f"TOKEN={TOKEN}\n", encoding="utf-8")
        env = result_snapshot.server_environment(tmp, False)
        env.update(extra_env or {})
        self.tmp, self.next_id = tmp, 0
        self.process = subprocess.Popen(["env", "-i", *[f"{key}={value}" for key, value in env.items()], "/usr/bin/python3", "-I", str(SERVERS[kind])],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=tmp)
        self.messages: list[dict] = []
        self.raw: list[str] = []
        self.lock = threading.Lock()
        threading.Thread(target=self._read, daemon=True).start()
        if initialize:
            self.initialize_reply = self.request("initialize", {"protocolVersion": "2025-06-18"})

    def _read(self) -> None:
        for line in self.process.stdout:
            with self.lock:
                self.raw.append(line)
                self.messages.append(json.loads(line))

    def snapshot(self) -> list[dict]:
        with self.lock:
            return list(self.messages)

    def request(self, method: str, params: dict | None = None, timeout: float = 30.0) -> dict:
        self.next_id += 1
        ident = self.next_id
        message: dict = {"jsonrpc": "2.0", "id": ident, "method": method}
        if params is not None:
            message["params"] = params
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for message in self.snapshot():
                if message.get("id") == ident:
                    return message
            time.sleep(0.02)
        raise AssertionError(f"Brak odpowiedzi na {method} (id {ident}).")

    def call(self, name: str, **arguments: object) -> tuple[dict, list[dict]]:
        """Wywołanie narzędzia; zwraca odpowiedź i powiadomienia `notifications/message`, które przyszły przed nią."""
        before = len(self.snapshot())
        reply = self.request("tools/call", {"name": name, "arguments": arguments})
        window = self.snapshot()[before:]
        upto = next(index for index, message in enumerate(window) if message.get("id") == reply["id"])
        return reply, [message for message in window[:upto] if message.get("method") == "notifications/message"]

    def logs(self) -> list[dict]:
        return [message for message in self.snapshot() if message.get("method") == "notifications/message"]

    def wait_log(self, logger: str, timeout: float = 30.0) -> dict:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for message in self.logs():
                if message["params"]["logger"] == logger:
                    return message
            time.sleep(0.05)
        raise AssertionError(f"Brak powiadomienia loggera {logger}.")

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.process.kill()


class StdioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory(prefix="logging-test-")
        self.addCleanup(self.dir.cleanup)
        self.servers: list[StdioServer] = []
        self.addCleanup(lambda: [server.close() for server in self.servers])

    def start(self, kind: str = "files", initialize: bool = True, **env: str) -> StdioServer:
        server = StdioServer(kind, tempfile.mkdtemp(dir=self.dir.name), env, initialize)
        self.servers.append(server)
        return server

    def read(self, server: StdioServer, relative: str) -> tuple[dict, list[dict]]:
        return server.call("danaco_read", file_path=f"{server.tmp}/{relative}")

    # 1. zdolność `logging` w `initialize`
    def test_initialize_declares_logging_by_default_and_matches_snapshot_otherwise(self) -> None:
        for kind in SERVERS:
            golden_text = (result_snapshot.FIXTURES.parent / "initialize" / f"{kind}.json").read_text(encoding="utf-8")
            golden = json.loads(golden_text)
            with self.subTest(server=kind, level="domyślny"):
                reply = self.start(kind, DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0").initialize_reply  # zdolność `resources` jest osobnym zagadnieniem
                self.assertEqual(reply["result"]["capabilities"]["logging"], {})
                del reply["result"]["capabilities"]["logging"]
                self.assertEqual(reply, golden, "Różnica w initialize wyłącznie o klucz logging.")
            with self.subTest(server=kind, level="off"):
                server = self.start(kind, DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0", **{LOG_VARIABLE: "off"})
                self.assertNotIn("logging", server.initialize_reply["result"]["capabilities"])
                self.assertEqual(server.raw[0], golden_text, "Przy off odpowiedź initialize jest bajt w bajt jak dotychczas.")

    def test_initialize_with_each_non_off_level_declares_logging(self) -> None:
        for level in ("error", "warning", "notice", "info"):
            with self.subTest(level=level):
                self.assertEqual(self.start(**{LOG_VARIABLE: level}).initialize_reply["result"]["capabilities"]["logging"], {})

    def test_unreadable_variable_acts_as_default_warning(self) -> None:
        server = self.start(**{LOG_VARIABLE: "bardzo"})
        self.assertEqual(server.initialize_reply["result"]["capabilities"]["logging"], {})
        self.assertEqual(len(self.read(server, DENIED)[1]), 1)

    # 2. odmowa w danaco-files-mcp
    def test_denied_read_sends_warning_before_the_response(self) -> None:
        server = self.start()
        reply, logs = self.read(server, DENIED)
        self.assertTrue(reply["result"]["isError"])
        self.assertEqual(len(logs), 1, logs)
        params = logs[0]["params"]
        self.assertEqual((params["level"], params["logger"]), ("warning", "danaco.activity"))
        self.assertRegex(params["data"], CLOCK)
        self.assertIn("ODMOWA", params["data"])
        self.assertEqual((logs[0]["jsonrpc"], "id" in logs[0]), ("2.0", False))

    def test_error_event_is_an_error_level_notification_with_cause_rows(self) -> None:
        server = self.start()
        reply, logs = self.read(server, "nie-ma-takiego-pliku.txt")
        self.assertTrue(reply["result"]["isError"])
        self.assertEqual([log["params"]["level"] for log in logs], ["error"], logs)
        self.assertIn("BŁĄD", logs[0]["params"]["data"])
        self.assertLessEqual(len(logs[0]["params"]["data"]), 600)

    # 3. poprawny odczyt: poziom domyślny i `logging/setLevel`
    def test_successful_read_is_silent_until_set_level_info(self) -> None:
        server = self.start()
        self.assertEqual(self.read(server, "fx/plik.txt")[1], [])
        self.assertEqual(server.request("logging/setLevel", {"level": "info"})["result"], {})
        reply, logs = self.read(server, "fx/plik.txt")
        self.assertFalse(reply["result"].get("isError"))
        self.assertEqual(len(logs), 1, logs)
        self.assertEqual((logs[0]["params"]["level"], logs[0]["params"]["logger"]), ("info", "danaco.activity"))
        self.assertIn("OK", logs[0]["params"]["data"])
        self.assertEqual(server.request("logging/setLevel", {"level": "error"})["result"], {})
        self.assertEqual(self.read(server, DENIED)[1], [], "Poziom error pomija odmowę (warning).")

    def test_set_level_takes_precedence_over_the_variable(self) -> None:
        server = self.start(**{LOG_VARIABLE: "info"})
        self.assertEqual(len(self.read(server, "fx/plik.txt")[1]), 1)
        server.request("logging/setLevel", {"level": "warning"})
        self.assertEqual(self.read(server, "fx/plik.txt")[1], [])

    def test_unknown_level_is_an_invalid_params_error(self) -> None:
        server = self.start()
        for params in ({"level": "glosno"}, {}, {"level": 3}):
            with self.subTest(params=params):
                reply = server.request("logging/setLevel", params)
                self.assertEqual(reply["error"]["code"], -32602)
        self.assertEqual(len(self.read(server, DENIED)[1]), 1, "Błędne żądanie nie zmienia poziomu.")

    def test_unknown_method_keeps_the_existing_error(self) -> None:
        reply = self.start().request("nieistniejaca/metoda")
        self.assertEqual((reply["error"]["code"], reply["error"]["message"]), (-32601, "Nieobsługiwana metoda: nieistniejaca/metoda"))

    # 4. wyłączony kanał
    def test_off_sends_nothing_and_set_level_is_ignored(self) -> None:
        server = self.start(**{LOG_VARIABLE: "off"})
        self.assertEqual(self.read(server, DENIED)[1], [])
        self.assertEqual(server.request("logging/setLevel", {"level": "debug"})["result"], {})
        self.assertEqual(self.read(server, DENIED)[1], [])
        self.assertEqual(self.read(server, "fx/plik.txt")[1], [])
        self.assertEqual(server.logs(), [])
        self.assertEqual(server.request("logging/setLevel", {"level": "glosno"})["error"]["code"], -32602)

    def test_no_notification_before_initialize(self) -> None:
        server = self.start(initialize=False)
        reply, logs = server.call("danaco_read", file_path=f"{server.tmp}/{DENIED}")
        self.assertTrue(reply["result"]["isError"])
        self.assertEqual(logs, [])

    def test_activity_off_and_core_head_off_create_no_events_and_no_notifications(self) -> None:
        for env in ({"DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_LEVEL": "off"}, {"DANACO_CODE_CLI_TOOLS_CORE_ENABLED": "0"}):
            with self.subTest(env=env):
                server = self.start(**env)
                self.assertEqual(self.read(server, DENIED)[1], [])

    # 5. maskowanie (danaco.guard)
    def test_masked_result_notifies_kinds_without_values(self) -> None:
        server = self.start(**{LOG_VARIABLE: "notice"})
        reply, logs = self.read(server, "fx/settings.txt")
        self.assertNotIn(TOKEN, json.dumps(reply))
        guard = [log for log in logs if log["params"]["logger"] == "danaco.guard"]
        self.assertEqual(len(guard), 1, logs)
        self.assertEqual(guard[0]["params"]["level"], "notice")
        self.assertRegex(guard[0]["params"]["data"], r"^zamaskowano: \S+")
        self.assertNotIn(TOKEN, json.dumps(logs))
        self.assertEqual([log for log in logs if log["params"]["logger"] == "danaco.activity"], [], "Zdarzenie ok to info, poniżej notice.")

    def test_masked_notification_is_below_the_default_level(self) -> None:
        self.assertEqual(self.read(self.start(), "fx/settings.txt")[1], [])

    # 6. zakończenie zadania w tle (danaco.shell)
    def test_background_job_finish_is_one_shell_notification(self) -> None:
        server = self.start("shell")
        reply, logs = server.call("danaco_shell", command="exit 2", background=True)
        self.assertIn("job-1", reply["result"]["content"][0]["text"])
        self.assertEqual(logs, [])
        message = server.wait_log("danaco.shell")
        self.assertEqual(message["params"]["level"], "warning")
        self.assertRegex(message["params"]["data"], r"^job-1 zakończony: kod 2, \d\d:\d\d:\d\d, \d+ wierszy$")
        self.assertEqual([log for log in server.logs() if log["params"]["logger"] == "danaco.activity"], [], "Bez dubletu danaco.activity.")

    def test_background_job_with_label_and_success_is_info(self) -> None:
        server = self.start("shell")
        server.request("logging/setLevel", {"level": "info"})
        server.call("danaco_shell", command="echo a; echo b", background=True, label="budowa")
        message = server.wait_log("danaco.shell")
        self.assertEqual(message["params"]["level"], "info")
        self.assertRegex(message["params"]["data"], r"^job-1 zakończony: kod 0, \d\d:\d\d:\d\d, 2 wierszy · budowa$")

    def test_successful_job_is_silent_at_the_default_level(self) -> None:
        server = self.start("shell")
        server.call("danaco_shell", command="true", background=True)
        server.call("danaco_shell", command="exit 3", background=True)
        self.assertEqual(server.wait_log("danaco.shell")["params"]["data"][:23], "job-2 zakończony: kod 3")
        self.assertEqual([log["params"]["data"][:5] for log in server.logs() if log["params"]["logger"] == "danaco.shell"], ["job-2"])

    def test_digest_off_means_no_job_notification(self) -> None:
        server = self.start("shell", DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIGEST="0")
        server.call("danaco_shell", command="exit 2", background=True)
        server.call("danaco_shell_job", action="status", job_id="job-1", wait_s=10)
        time.sleep(0.5)
        self.assertEqual(server.logs(), [])

    def test_job_notify_setting_filters_by_exit_code(self) -> None:
        for mode, expected in (("none", []), ("error", ["job-2"]), ("exit", ["job-1", "job-2"])):
            with self.subTest(mode=mode):
                server = self.start("shell", DANACO_CODE_CLI_TOOLS_SHELL_JOBS_NOTIFY=mode)
                server.request("logging/setLevel", {"level": "info"})
                server.call("danaco_shell", command="true", background=True)
                server.call("danaco_shell", command="exit 5", background=True)
                for job in ("job-1", "job-2"):
                    server.call("danaco_shell_job", action="status", job_id=job, wait_s=10)
                time.sleep(0.5)
                self.assertEqual(sorted(log["params"]["data"][:5] for log in server.logs() if log["params"]["logger"] == "danaco.shell"), expected)

    def test_notifications_are_not_written_to_the_activity_files(self) -> None:
        server = self.start()
        self.read(server, DENIED)
        written = "".join(path.read_text(encoding="utf-8", errors="replace") for path in Path(server.tmp, "activity").rglob("*") if path.is_file())
        self.assertNotIn("notifications/message", written)


class ModuleTests(unittest.TestCase):
    """`mcp_notify.log` i `Server` w procesie testu, bez procesu potomnego."""

    def setUp(self) -> None:
        self.sent: list[dict] = []
        mcp_notify.attach(self.sent.append, lambda text: text.replace("TAJNE", "***"))
        self.addCleanup(mcp_notify.detach)
        self.addCleanup(mcp_notify._log_state.update, level=None)
        self.env = mock.patch.dict(os.environ, {}, clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        os.environ.pop(LOG_VARIABLE, None)

    def test_levels_are_the_eight_syslog_levels(self) -> None:
        self.assertEqual(mcp_notify.LEVELS, ("debug", "info", "notice", "warning", "error", "critical", "alert", "emergency"))

    def test_effective_level_follows_variable_then_set_level(self) -> None:
        self.assertEqual(mcp_notify.effective_level(), "warning")
        os.environ[LOG_VARIABLE] = "notice"
        self.assertEqual(mcp_notify.effective_level(), "notice")
        mcp_notify.set_level("error")
        self.assertEqual(mcp_notify.effective_level(), "error")
        os.environ[LOG_VARIABLE] = "off"
        self.assertIsNone(mcp_notify.effective_level())

    def test_set_level_ignores_unknown_levels(self) -> None:
        mcp_notify.set_level("glosno")
        self.assertEqual(mcp_notify.effective_level(), "warning")

    def test_log_filters_by_level_order(self) -> None:
        mcp_notify.log("notice", "danaco.test", "pomijany")
        mcp_notify.log("warning", "danaco.test", "wysłany")
        mcp_notify.log("emergency", "danaco.test", "wysłany też")
        self.assertEqual([m["params"]["data"] for m in self.sent], ["wysłany", "wysłany też"])
        self.assertEqual(self.sent[0], {"jsonrpc": "2.0", "method": "notifications/message",
                                        "params": {"level": "warning", "logger": "danaco.test", "data": "wysłany"}})

    def test_log_masks_and_truncates_data_to_600_characters(self) -> None:
        mcp_notify.log("error", "danaco.test", "TAJNE " + "x" * 700)
        data = self.sent[0]["params"]["data"]
        self.assertEqual((len(data), data[:6]), (600, "*** xx"))

    def test_log_appends_detail_rows_up_to_the_view_limit(self) -> None:
        mcp_notify.log("error", "danaco.test", "wiersz", detail=["a", "b", "c", "d", "TAJNE"])
        self.assertEqual(self.sent[-1]["params"]["data"], "wiersz\na\nb\nc")
        os.environ["DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_VIEW_DETAIL_LINES"] = "5"
        mcp_notify.log("error", "danaco.test", "wiersz", detail=["a", "b", "c", "d", "TAJNE"])
        self.assertEqual(self.sent[-1]["params"]["data"], "wiersz\na\nb\nc\nd\n***")

    def test_log_does_nothing_without_client_or_when_off_or_after_detach(self) -> None:
        os.environ[LOG_VARIABLE] = "off"
        mcp_notify.log("emergency", "danaco.test", "x")
        os.environ.pop(LOG_VARIABLE)
        mcp_notify.detach()
        mcp_notify.log("emergency", "danaco.test", "x")
        mcp_notify.log("niepoprawny", "danaco.test", "x")
        self.assertEqual(self.sent, [])

    def test_log_swallows_send_errors(self) -> None:
        def broken(_message: dict) -> None:
            raise BrokenPipeError

        mcp_notify.attach(broken, str)
        mcp_notify.log("error", "danaco.test", "x")

    def test_server_set_level_validates_and_stores_the_level(self) -> None:
        replies: list[dict] = []
        server = core.Server("danaco-test", "0", lambda: {}, "", emit=replies.append)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "logging/setLevel", "params": {"level": "notice"}})
        self.assertEqual((server.log_level, replies[-1]["result"]), ("notice", {}))
        self.assertEqual(mcp_notify.effective_level(), "notice")
        server.handle({"jsonrpc": "2.0", "id": 2, "method": "logging/setLevel", "params": {"level": "x"}})
        self.assertEqual((server.log_level, replies[-1]["error"]["code"]), ("notice", -32602))

    def test_server_initialize_attaches_the_client_channel(self) -> None:
        mcp_notify.detach()
        replies: list[dict] = []
        server = core.Server("danaco-test", "0", lambda: {}, "", emit=replies.append)
        mcp_notify.log("error", "danaco.test", "przed")
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        mcp_notify.log("error", "danaco.test", "po")
        self.assertEqual([m.get("method") or "odpowiedź" for m in replies], ["odpowiedź", "notifications/message"])
        self.assertEqual(replies[1]["params"]["data"], "po")


if __name__ == "__main__":
    unittest.main()
