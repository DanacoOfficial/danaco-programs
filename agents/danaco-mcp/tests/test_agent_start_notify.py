# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy pola `notify` i odnośników wyniku narzędzia `danaco_agent_start` (serwer `danaco-agents-mcp`).

Bez prawdziwego agenta: katalogi agentów i rejestr powstają w katalogu tymczasowym, runner jest mockiem (jak w `test_agents_watch.py`)."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import tempfile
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
from module_loader import load_module  # noqa: E402

os.environ.pop("DANACO_CODE_CLI_BACKGROUND_AGENTS_ALLOWED_MODELS", None)  # lista modeli w opisie `model` z agents.json, jak w zrzutach
AGENTS = load_module("danaco_agents_mcp_start_notify", MCP / "danaco-agents-mcp.py")
SESSION = "s1"
ACCOUNT = "danaco-official"
TASK = "Zadanie próbne dla pola notify; bez zmian plików, wynik w katalogu agenta."
TOOLS_LIST_SNAPSHOT = TESTS / "snapshots" / "results" / "danaco-agents-mcp" / "tools_list.txt"
LAUNCH_ENABLED = {"DANACO_CODE_CLI_BACKGROUND_AGENTS_LAUNCH_ENABLED": "1"}


class StartNotifyCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(os.path.realpath(self.tmp.name))
        self.root = root
        self.saved = (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
                      A.main_session_dir, A.hook_log, RG.registry_dir)
        A.base_dir = lambda konto=None: str(root / "agents")
        A.system_account = lambda: ACCOUNT
        A.subagent_locks = lambda sesja: ("sleep", "test")
        A.wait_for_model_account = lambda sesja, nr, limit: A.load(sesja, nr)
        A.launch_runner = lambda katalog: os.getpid()
        A.ordering_state_dir = lambda: ""
        A.main_session_dir = lambda sesja: ""
        A.hook_log = lambda sesja, zdarzenie, opis: None
        RG.registry_dir = lambda: str(root / "registry")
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
        self.out: list = []
        self.counter = 0
        self.server = core.Server("danaco-agents-mcp", "test", AGENTS.tool_definitions, "instructions",
                                  names=list(AGENTS.TOOL_NAMES.values()), gate=AGENTS.gate, known_errors=(A.AgentError,), emit=self.out.append)
        W.register_resources(lambda: AGENTS.tool_list({}))
        self.request("initialize", {"protocolVersion": "2025-06-18"})
        self.out.clear()

    def tearDown(self) -> None:
        W.reset()
        mcp_notify.detach()
        mcp_resources.reset()
        self.env.stop()
        (A.base_dir, A.system_account, A.subagent_locks, A.wait_for_model_account, A.launch_runner, A.ordering_state_dir,
         A.main_session_dir, A.hook_log, RG.registry_dir) = self.saved
        self.tmp.cleanup()

    def request(self, method: str, params: dict | None = None) -> dict:
        self.counter += 1
        request_id = 5000 + self.counter
        before = len(self.out)
        self.server.handle({"jsonrpc": "2.0", "id": request_id, "method": method, **({"params": params} if params is not None else {})},
                           sync=True)
        return next(m for m in self.out[before:] if m.get("id") == request_id)

    def call_start(self, **fields) -> dict:
        arguments = {"task": TASK, "directory": str(self.root / "project"), **fields}
        return self.request("tools/call", {"name": "danaco_agent_start", "arguments": arguments})["result"]

    def registry_entry(self, number: int = 1) -> dict:
        agent = A.read_json(os.path.join(A.agent_dir(SESSION, number), "agent.json"))
        with open(RG.entry_path(A.registry_key(agent)), encoding="utf-8") as stream:
            return json.load(stream)


class StartNotifySchemaTests(unittest.TestCase):
    @staticmethod
    def start_schema() -> dict:
        return next(t for t in AGENTS.tools_list() if t["name"] == "danaco_agent_start")["inputSchema"]

    def test_notify_field_is_optional_enum(self) -> None:
        schema = self.start_schema()
        field = schema["properties"]["notify"]
        self.assertEqual(field["type"], "string")
        self.assertEqual(field["enum"], ["none", "finish", "error"])
        self.assertIn("DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY", field["description"])
        self.assertNotIn("notify", schema["required"])
        self.assertIs(schema["additionalProperties"], False)

    def test_tools_list_matches_the_snapshot(self) -> None:
        """`tools/list` z polem `notify` jest tożsame ze zrzutem `tools_list.txt` serwera (jedno źródło dla testów serwera agentów)."""
        listing = copy.deepcopy(AGENTS.tools_list())
        snapshot = json.loads(TOOLS_LIST_SNAPSHOT.read_text(encoding="utf-8"))
        self.assertEqual(json.dumps(listing, ensure_ascii=False, sort_keys=True), json.dumps(snapshot, ensure_ascii=False, sort_keys=True))


class StartNotifyTests(StartNotifyCase):
    def test_explicit_notify_is_stored_in_registry_entry(self) -> None:
        result = self.call_start(notify="error")
        self.assertFalse(result["isError"])
        self.assertEqual(self.registry_entry()["notify"], "error")
        self.assertEqual(A.read_json(os.path.join(A.agent_dir(SESSION, 1), "agent.json"))["notify"], "error")
        self.assertEqual(W.notify_mode(self.registry_entry()), "error")

    def test_notify_from_variable_when_field_missing(self) -> None:
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY": "none"}):
            self.assertFalse(self.call_start()["isError"])
        self.assertEqual(self.registry_entry()["notify"], "none")

    def test_notify_defaults_to_finish_without_variable(self) -> None:
        self.assertFalse(self.call_start()["isError"])
        self.assertEqual(self.registry_entry()["notify"], "finish")

    def test_invalid_variable_falls_back_to_finish(self) -> None:
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY": "x"}):
            self.assertFalse(self.call_start()["isError"])
        self.assertEqual(self.registry_entry()["notify"], "finish")

    def test_entry_without_notify_is_read_like_the_default(self) -> None:
        entry = {"state": "working"}
        self.assertEqual(W.notify_mode(entry), "finish")
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_BACKGROUND_AGENTS_NOTIFY": "none"}):
            self.assertEqual(W.notify_mode(entry), "none")

    def test_entry_from_agent_ignores_foreign_notify_value(self) -> None:
        agent = {"nr": 1, "sesja": SESSION, "typ": "ogolny", "stan": "pracuje", "notify": "bogus"}
        self.assertNotIn("notify", RG.entry_from_agent("k", agent))
        self.assertEqual(RG.entry_from_agent("k", {**agent, "notify": "none"})["notify"], "none")

    def test_invalid_notify_is_argument_error(self) -> None:
        result = self.call_start(notify="x")
        self.assertTrue(result["isError"])
        text = result["content"][0]["text"]
        self.assertIn("Błąd argumentów: Pole notify", text)
        self.assertEqual(len(result["content"]), 1)
        self.assertFalse(os.path.isdir(A.agent_dir(SESSION, 1)))


class StartLinksTests(StartNotifyCase):
    def test_result_has_status_and_directory_links(self) -> None:
        result = self.call_start()
        self.assertFalse(result["isError"])
        self.assertEqual(result["content"][0]["type"], "text")
        links = [block for block in result["content"][1:] if block["type"] == "resource_link"]
        self.assertEqual([block["uri"] for block in links],
                         ["danaco://agent/1/status", Path(A.agent_dir(SESSION, 1)).as_uri()])
        self.assertEqual(links[0]["description"], "stan agenta")
        self.assertEqual(links[1]["description"], "katalog agenta: wynik.txt po zakończeniu")

    def test_text_does_not_mention_notify(self) -> None:
        text = self.call_start(task="Zadanie próbne bez zmian plików; wynik w katalogu agenta.", notify="none")["content"][0]["text"]
        self.assertNotIn("notify", text.lower())
        self.assertNotIn("DANACO_CODE_CLI_BACKGROUND_AGENTS", text)

    def test_limit_error_has_no_blocks(self) -> None:
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_BACKGROUND_AGENTS_RUNNING_LIMIT": "1"}):
            self.assertFalse(self.call_start()["isError"])
            second = self.call_start(task=TASK + " Drugi agent.")
        self.assertTrue(second["isError"])
        self.assertEqual(len(second["content"]), 1)
        self.assertEqual(second["content"][0]["type"], "text")

    def test_model_outside_list_has_no_blocks(self) -> None:
        result = self.call_start(model="nieznany-model")
        self.assertTrue(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text"])


if __name__ == "__main__":
    unittest.main()
