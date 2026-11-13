# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Powiadomienia postępu (`notifications/progress`, PW-01): serwer danaco-shell-mcp po stdio oraz moduł `mcp_notify` w procesie testu."""
from __future__ import annotations

import json
import os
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

SHELL_SERVER = MCP / "danaco-shell-mcp.py"
SLEEP_COMMAND = "sleep 2.5"
QUIET_PERIOD_S = 1.5  # czas oczekiwania po odpowiedzi, w którym na wyjściu nie może pojawić się nic nowego


class StdioServer:
    """Serwer danaco-shell-mcp w osobnym procesie; wszystkie komunikaty wyjścia trafiają z czasem odbioru do listy `messages`."""

    def __init__(self, tmp: str, extra_env: dict[str, str] | None = None) -> None:
        env = result_snapshot.server_environment(tmp, False)
        env.update(extra_env or {})
        self.process = subprocess.Popen(["env", "-i", *[f"{key}={value}" for key, value in env.items()], "/usr/bin/python3", "-I", str(SHELL_SERVER)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=tmp)
        self.messages: list[tuple[float, dict]] = []
        self.lock = threading.Lock()
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()
        self.send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
        self.wait_response(1)

    def _read(self) -> None:
        for line in self.process.stdout:
            with self.lock:
                self.messages.append((time.monotonic(), json.loads(line)))

    def send(self, message: dict) -> float:
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        return time.monotonic()

    def call(self, request_id: int, command: str, token: object = None, **arguments: object) -> float:
        params: dict = {"name": "danaco_shell", "arguments": {"command": command, **arguments}}
        if token is not None:
            params["_meta"] = {"progressToken": token}
        return self.send({"jsonrpc": "2.0", "id": request_id, "method": "tools/call", "params": params})

    def snapshot(self) -> list[tuple[float, dict]]:
        with self.lock:
            return list(self.messages)

    def wait_response(self, request_id: int, timeout: float = 30.0) -> int:
        """Czeka na odpowiedź o danym `id`; zwraca jej indeks w liście komunikatów."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for index, (_stamp, message) in enumerate(self.snapshot()):
                if message.get("id") == request_id:
                    return index
            time.sleep(0.02)
        raise AssertionError(f"Brak odpowiedzi na id {request_id}.")

    def progress_messages(self, upto: int | None = None) -> list[tuple[float, dict]]:
        found = [(stamp, message) for stamp, message in self.snapshot() if message.get("method") == "notifications/progress"]
        return found if upto is None else [(stamp, message) for stamp, message in found if stamp <= self.snapshot()[upto][0]]

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.process.kill()


class StdioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory(prefix="progress-test-")
        self.addCleanup(self.dir.cleanup)
        self.servers: list[StdioServer] = []
        self.addCleanup(lambda: [server.close() for server in self.servers])

    def start(self, **env: str) -> StdioServer:
        server = StdioServer(tempfile.mkdtemp(dir=self.dir.name), env)  # osobny katalog stanu na każdy serwer
        self.servers.append(server)
        return server

    def test_progress_before_response_and_none_after(self) -> None:
        server = self.start()
        server.call(2, SLEEP_COMMAND, token="p1")
        index = server.wait_response(2)
        time.sleep(QUIET_PERIOD_S)
        messages = server.snapshot()
        before = [m for _s, m in messages[:index] if m.get("method") == "notifications/progress"]
        after = [m for _s, m in messages[index + 1:]]
        self.assertGreaterEqual(len(before), 1)
        self.assertEqual({m["params"]["progressToken"] for m in before}, {"p1"})
        self.assertEqual(after, [], "Po odpowiedzi nie może pojawić się żaden komunikat.")
        values = [m["params"]["progress"] for m in before]
        self.assertEqual(values, sorted(set(values)), "Pole progress rośnie.")
        for message in before:
            text = message["params"]["message"]
            self.assertTrue(text)
            self.assertLessEqual(len(text), 120)
            self.assertEqual(message["jsonrpc"], "2.0")
            self.assertNotIn("id", message)

    def test_message_shows_label_time_and_line_count(self) -> None:
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        server.call(2, "echo wiersz; sleep 1.5", token="t", label="Budowa")
        server.wait_response(2)
        texts = [m["params"]["message"] for _s, m in server.progress_messages()]
        self.assertTrue(any(text.startswith("Budowa · 00:00:0") and text.endswith(" wierszy") for text in texts), texts)

    def test_no_meta_means_no_notifications(self) -> None:
        server = self.start()
        server.call(2, SLEEP_COMMAND)
        server.wait_response(2)
        self.assertEqual(server.progress_messages(), [])

    def test_progress_disabled_by_variable(self) -> None:
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS="0")
        server.call(2, SLEEP_COMMAND, token="p1")
        server.wait_response(2)
        self.assertEqual(server.progress_messages(), [])

    def test_interval_and_after_zero(self) -> None:
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="300", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        sent = server.call(2, SLEEP_COMMAND, token="p1")
        server.wait_response(2)
        stamps = [stamp for stamp, _m in server.progress_messages()]
        self.assertGreaterEqual(len(stamps), 3)
        self.assertLess(stamps[0] - sent, 0.5)
        for earlier, later in zip(stamps, stamps[1:]):
            self.assertGreaterEqual(later - earlier, 0.25, "Odstęp między powiadomieniami wynosi co najmniej 0,3 s (z tolerancją odczytu).")

    def test_default_first_notification_after_one_second(self) -> None:
        server = self.start()
        sent = server.call(2, SLEEP_COMMAND, token="p1")
        server.wait_response(2)
        first = server.progress_messages()[0][0] - sent
        self.assertGreaterEqual(first, 0.9)

    def test_numeric_token_works_and_object_token_means_none(self) -> None:
        server = self.start()
        server.call(2, SLEEP_COMMAND, token=7)
        server.wait_response(2)
        self.assertGreaterEqual(len(server.progress_messages()), 1)
        self.assertEqual({m["params"]["progressToken"] for _s, m in server.progress_messages()}, {7})
        before = len(server.progress_messages())
        server.call(3, SLEEP_COMMAND, token={"a": 1})
        index = server.wait_response(3)
        self.assertFalse(server.snapshot()[index][1]["result"]["isError"])
        self.assertEqual(len(server.progress_messages()), before)

    def test_parallel_calls_keep_their_tokens(self) -> None:
        server = self.start()
        server.call(2, SLEEP_COMMAND, token="a", label="Pierwsze")
        server.call(3, SLEEP_COMMAND, token="b", label="Drugie")
        server.wait_response(2)
        server.wait_response(3)
        by_token: dict[str, set[str]] = {}
        for _stamp, message in server.progress_messages():
            by_token.setdefault(message["params"]["progressToken"], set()).add(message["params"]["message"].split(" · ")[0])
        self.assertEqual(by_token, {"a": {"Pierwsze"}, "b": {"Drugie"}})

    def test_result_text_unchanged_by_progress(self) -> None:
        with_token, without_token = self.start(), self.start()
        with_token.call(2, "printf 'a\\nb\\n'; sleep 1.2", token="p1")
        without_token.call(2, "printf 'a\\nb\\n'; sleep 1.2")
        texts = []
        for server in (with_token, without_token):
            index = server.wait_response(2)
            texts.append(server.snapshot()[index][1]["result"]["content"][0]["text"])
        self.assertEqual(texts[0], texts[1])


class FakeCall:
    """Kontekst w procesie testu: zbiera wysłane komunikaty bez serwera."""

    def __init__(self, token: object = "t", **env: str) -> None:
        self.sent: list[dict] = []
        self.env = env
        self.token = token

    def __enter__(self) -> mcp_notify.CallContext:
        patcher = mock.patch.dict(os.environ, self.env)
        patcher.start()
        self.patcher = patcher
        return mcp_notify.open_call(self.token, self.sent.append, request_id=5)

    def __exit__(self, *_exc: object) -> None:
        mcp_notify.close_call()
        self.patcher.stop()


class ModuleTests(unittest.TestCase):
    def test_no_context_or_token_does_nothing(self) -> None:
        mcp_notify.progress(1, 2, "x")
        with FakeCall(token=None, DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0") as ctx:
            mcp_notify.progress(1, 2, "x")
            self.assertEqual(ctx.progress_count, 0)

    def test_after_interval_and_final_message(self) -> None:
        with FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="60000") as ctx:
            mcp_notify.progress(1, 10, "pierwsze")
            mcp_notify.progress(2, 10, "pominięte przez odstęp")
            mcp_notify.progress(10, 10, "końcowe")
            self.assertEqual(ctx.progress_count, 2)

    def test_after_ms_delays_first_notification(self) -> None:
        with FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="60000") as ctx:
            mcp_notify.progress(1, None, "za wcześnie")
            self.assertEqual(ctx.progress_count, 0)

    def test_message_is_masked_and_truncated(self) -> None:
        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        with sent:
            mcp_notify.progress(1, None, "x" * 500)
            self.assertEqual(len(sent.sent[0]["params"]["message"]), 120)
        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        with sent:
            mcp_notify.progress(1, None, "Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123456789")
            self.assertNotIn("abcdefghijklmnopqrstuvwxyz0123456789", sent.sent[0]["params"]["message"])

    def test_notification_shape(self) -> None:
        sent = FakeCall(token=3, DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        with sent:
            mcp_notify.progress(1.5, 9, "opis")
            mcp_notify.progress(2.5)
        self.assertEqual(sent.sent[0], {"jsonrpc": "2.0", "method": "notifications/progress",
                                        "params": {"progressToken": 3, "progress": 1.5, "total": 9, "message": "opis"}})

    def test_closed_call_sends_nothing(self) -> None:
        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        with sent as ctx:
            mcp_notify.response_started(5)
            mcp_notify.progress(1, None, "po odpowiedzi")
            self.assertTrue(ctx.closed)
            self.assertEqual(sent.sent, [])

    def test_other_request_id_does_not_close_call(self) -> None:
        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0")
        with sent as ctx:
            mcp_notify.response_started(99)
            self.assertFalse(ctx.closed)

    def test_ticker_sends_and_stops(self) -> None:
        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="100")
        with sent:
            with mcp_notify.ticker(lambda: "tik", total=100):
                time.sleep(0.45)
            count = len(sent.sent)
            time.sleep(0.3)
            self.assertEqual(len(sent.sent), count, "Po wyjściu z bloku ticker nic nie wysyła.")
        self.assertGreaterEqual(count, 2)
        self.assertTrue(all(m["params"]["total"] == 100 and m["params"]["message"] == "tik" for m in sent.sent))

    def test_ticker_survives_failing_message_function(self) -> None:
        def broken() -> str:
            raise RuntimeError("błąd opisu")

        sent = FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="0", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="100")
        with sent:
            with mcp_notify.ticker(broken):
                time.sleep(0.25)
        self.assertGreaterEqual(len(sent.sent), 1)

    def test_ticker_without_token_runs_block_without_thread(self) -> None:
        before = threading.active_count()
        with FakeCall(token=None):
            with mcp_notify.ticker(lambda: "x"):
                self.assertEqual(threading.active_count(), before)

    def test_interval_below_minimum_is_raised_and_audited(self) -> None:
        with mock.patch.object(mcp_notify.mcp_guard, "audit") as audit:
            with FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="5") as ctx:
                self.assertEqual(ctx.interval_s, 0.1)
        audit.assert_called_once()
        self.assertNotIn("value", audit.call_args.args[0])

    def test_unreadable_values_fall_back_to_defaults(self) -> None:
        with FakeCall(DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS="abc", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS="xyz", DANACO_CODE_CLI_TOOLS_CORE_PROGRESS="maybe") as ctx:
            self.assertEqual((ctx.enabled, ctx.after_s, ctx.interval_s), (True, 1.0, 1.0))

    def test_invalid_token_types_mean_no_token(self) -> None:
        for token in (True, {"a": 1}, [1], None):
            with FakeCall(token=token) as ctx:
                self.assertIsNone(ctx.token)
        with FakeCall(token=0) as ctx:
            self.assertEqual(ctx.token, 0)


class ServerIntegrationTests(unittest.TestCase):
    """`Server._run_call` w procesie testu: token z `_meta`, kontekst zamykany po odpowiedzi, powiadomienia tą samą ścieżką co odpowiedzi."""

    def make_server(self, handler) -> tuple[core.Server, list[dict]]:
        out: list[dict] = []
        tools = {"danaco_x": (handler, "X", "Opis.", core.schema({}), {}, None)}
        return core.Server("s", "1", lambda: tools, "i", area="SHELL", emit=out.append), out

    def call(self, server: core.Server, token: object, **meta: object) -> None:
        params: dict = {"name": "danaco_x", "arguments": {}}
        if token is not None:
            params["_meta"] = {"progressToken": token}
        server.handle({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": params}, sync=True)

    def test_notification_goes_through_the_response_path_and_context_is_closed(self) -> None:
        def handler(_arg: dict) -> str:
            mcp_notify.progress(1, None, "w toku")
            return "gotowe"

        server, out = self.make_server(handler)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS": "0"}):
            self.call(server, "tok")
        self.assertEqual([m.get("method", "response") for m in out], ["notifications/progress", "response"])
        self.assertEqual(out[0]["params"]["progressToken"], "tok")
        self.assertIsNone(mcp_notify.current())

    def test_context_is_closed_after_exception_in_tool(self) -> None:
        def handler(_arg: dict) -> str:
            raise RuntimeError("awaria")

        server, out = self.make_server(handler)
        self.call(server, "tok")
        self.assertIsNone(mcp_notify.current())
        self.assertTrue(out[-1]["result"]["isError"])

    def test_initialize_does_not_declare_progress(self) -> None:
        server, out = self.make_server(lambda _arg: "x")
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL": "off", "DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "0"}):  # domyślnie dochodzą zdolności `logging` i `resources`
            server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, sync=True)
        self.assertEqual(out[0]["result"]["capabilities"], {"tools": {"listChanged": False}})

    def test_initialize_with_resources_adds_only_the_resources_capability(self) -> None:
        server, out = self.make_server(lambda _arg: "x")
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL": "off"}):  # zdolność `logging` jest osobnym zagadnieniem
            server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, sync=True)
        self.assertEqual(out[0]["result"]["capabilities"], {"tools": {"listChanged": False},
                                                            "resources": {"subscribe": True, "listChanged": True}})


if __name__ == "__main__":
    unittest.main()
