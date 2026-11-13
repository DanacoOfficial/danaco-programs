# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy serwera danaco-tasks-mcp: kontrakt narzędzi, zgodność pól z wbudowanymi Task*, czysty wynik, tablica tasks.md,
mirror w formacie Code CLI, filtry, widoki, stronicowanie, równoległość i proces serwera po stdio."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mcp_core as core
import results_output
import tasks_store as ts
from module_loader import load_module

ASSIGNEE = ts.ASSIGNEE
SERVER_MODULE = load_module("danaco_tasks_mcp", MCP / "danaco-tasks-mcp.py")

SESSION = "sess-tasks"
CONTROL_PREFIXES = ("DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_MAIN_AGENT_")


class ServerCase(unittest.TestCase):
    """Serwer w osobnych katalogach tymczasowych; odpowiedzi trafiają do listy `out`."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.tmp.name))
        self.env = mock.patch.dict(os.environ, {
            "TMPDIR": str(self.root), "CLAUDE_CODE_SESSION_ID": SESSION, "CLAUDE_CONFIG_DIR": str(self.root / "config"),
            "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR": str(self.root / "results"), "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE": str(self.root / "audit.jsonl"),
            "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR": str(self.root / "cache"), "DANACO_CODE_CLI_TOOLS_TASKS_DIR": str(self.root / "tasks"),
            "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full", "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "1"})
        self.env.start()
        for name in [n for n in os.environ if n.startswith(CONTROL_PREFIXES) and n not in (
                "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR", "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE", "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR", "DANACO_CODE_CLI_TOOLS_TASKS_DIR",
                "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL", "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT")]:
            os.environ.pop(name)
        os.environ.pop("DANACO_SESSION", None)
        self.out: list = []
        self.server = self.new_server()

    def tearDown(self) -> None:
        self.env.stop()
        self.tmp.cleanup()

    def new_server(self) -> core.Server:
        return core.Server("danaco-tasks-mcp", "9.9", SERVER_MODULE.tool_definitions, SERVER_MODULE.INSTRUCTIONS, area="TASKS",
                           emit=self.out.append)

    def call(self, name: str, arguments=None, id_=7) -> dict:
        self.out.clear()
        self.server.handle({"jsonrpc": "2.0", "id": id_, "method": "tools/call", "params": {"name": name, "arguments": arguments or {}}},
                           sync=True)
        self.assertEqual(len(self.out), 1)
        return self.out[0]["result"]

    def text(self, name: str, arguments=None) -> str:
        return core.strip_mark(self.call(name, arguments)["content"][0]["text"])

    def data(self, name: str, arguments=None) -> dict:
        return self.call(name, arguments)["structuredContent"]

    def create(self, subject: str, **fields) -> str:
        return self.data("danaco_task_create", {"subject": subject, **fields})["created"][0]

    def session_file(self, name: str) -> Path:
        return Path(results_output.session_dir(SESSION)) / name

    def mirror_file(self, name: str) -> Path:
        return self.root / "config" / "tasks" / SESSION / name


class ContractTests(ServerCase):
    def tools(self) -> dict:
        return {tool["name"]: tool for tool in self.server.tools_list()}

    def test_tool_set_and_report_switch(self):
        self.assertEqual(sorted(self.tools()), ["danaco_report", "danaco_status", "danaco_task_create", "danaco_task_get",
                                                "danaco_task_list", "danaco_task_update"])
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_REPORT_ENABLED": "0"}):
            self.assertNotIn("danaco_report", self.tools())
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_ENABLED": "0"}):
            self.assertNotIn("danaco_report", self.tools())

    def test_input_names_match_builtin_task_tools(self):
        """Zachowanie pól wejścia wbudowanych TaskCreate/TaskGet/TaskUpdate w schematach."""
        tools = self.tools()
        create = set(tools["danaco_task_create"]["inputSchema"]["properties"])
        update = set(tools["danaco_task_update"]["inputSchema"]["properties"])
        self.assertTrue({"subject", "description", "activeForm", "metadata"} <= create)
        self.assertTrue({"taskId", "status", "subject", "description", "activeForm", ASSIGNEE, "metadata", "addBlockedBy"} <= update)
        self.assertEqual(tools["danaco_task_get"]["inputSchema"]["required"], ["taskId"])
        self.assertEqual(tools["danaco_task_update"]["inputSchema"]["required"], ["taskId"])
        self.assertEqual(tools["danaco_task_list"]["inputSchema"].get("required", []), [])

    def test_status_enums_cover_all_states(self):
        update = self.tools()["danaco_task_update"]["inputSchema"]["properties"]["status"]["enum"]
        create = self.tools()["danaco_task_create"]["inputSchema"]["properties"]["status"]["enum"]
        self.assertEqual(create, ["pending", "in_progress", "completed", "blocked", "cancelled"])
        self.assertEqual(update, create + ["deleted"])

    def test_unknown_field_is_rejected(self):
        result = self.call("danaco_task_create", {"subject": "a", "nieznane": 1})
        self.assertTrue(result["isError"])
        self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")

    def test_schema_levels_hide_extended_fields(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "basic"}):
            props = self.tools()["danaco_task_list"]["inputSchema"]["properties"]
        self.assertNotIn("view", props)
        self.assertIn("status", props)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "standard"}):
            self.assertIn("view", self.tools()["danaco_task_list"]["inputSchema"]["properties"])
            self.assertIn("search", self.tools()["danaco_task_list"]["inputSchema"]["properties"])
            self.assertNotIn("description_max_chars", self.tools()["danaco_task_get"]["inputSchema"]["properties"])
            self.create("a")
            result = self.call("danaco_task_get", {"taskId": "1", "description_max_chars": 5})
            self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")


class CreateTests(ServerCase):
    def test_single_task_confirmation_and_builtin_result_shape(self):
        result = self.call("danaco_task_create", {"subject": "Napisz testy", "description": "pełny opis", "activeForm": "Piszę testy"})
        self.assertEqual(core.strip_mark(result["content"][0]["text"]), "OK 1")
        data = result["structuredContent"]
        self.assertEqual(data["task"], {"id": "1", "subject": "Napisz testy"})
        self.assertEqual(data["created"], ["1"])
        self.assertNotIn("description", data)

    def test_quiet_and_compact_confirmations_are_identical(self):
        self.assertEqual(self.text("danaco_task_create", {"subject": "a", "verbosity": "quiet"}), "OK 1")
        self.assertEqual(self.text("danaco_task_create", {"subject": "b", "format": "compact"}), "OK 2")

    def test_batch_with_refs_dependencies_and_large_batch_summary(self):
        text = self.text("danaco_task_create", {"tasks": [{"ref": "a", "subject": "A"}, {"ref": "b", "subject": "B", "blockedBy": ["a"]},
                                                         {"subject": "C", "blockedBy": ["b"], "priority": "high"}]})
        self.assertEqual(text, "OK 1,2,3")
        self.assertEqual(self.data("danaco_task_get", {"taskId": "2"})["blockedBy"], ["1"])
        many = self.text("danaco_task_create", {"tasks": [{"subject": f"zadanie {i}"} for i in range(12)]})
        self.assertEqual(many, "OK 12")

    def test_batch_is_atomic_and_rejects_cycles(self):
        result = self.call("danaco_task_create", {"tasks": [{"ref": "x", "subject": "X", "blockedBy": ["y"]},
                                                           {"ref": "y", "subject": "Y", "blockedBy": ["x"]}]})
        self.assertTrue(result["isError"])
        self.assertIn("cykl", result["structuredContent"]["error"]["message"])
        self.assertEqual(self.text("danaco_task_list"), "0")

    def test_single_and_batch_fields_are_mutually_exclusive(self):
        result = self.call("danaco_task_create", {"subject": "a", "tasks": [{"subject": "b"}]})
        self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")
        self.assertEqual(self.call("danaco_task_create", {})["structuredContent"]["error"]["code"], "invalid_argument")

    def test_dedupe_marks_duplicate(self):
        self.create("Ten sam temat")
        text = self.text("danaco_task_create", {"subject": "ten sam  temat", "dedupe": True})
        self.assertEqual(text, "OK 1 dup=1")
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_DEDUPE": "1"}):
            self.assertEqual(self.text("danaco_task_create", {"subject": "TEN SAM TEMAT"}), "OK 1 dup=1")

    def test_task_limit_variable(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_MAX": "2"}):
            self.create("a")
            self.create("b")
            result = self.call("danaco_task_create", {"subject": "c"})
        self.assertEqual(result["structuredContent"]["error"]["code"], "limit")


class GetTests(ServerCase):
    def test_card_text_and_builtin_shape(self):
        self.create("Temat", description="Opis zadania", tags=["db"], **{ASSIGNEE: "agent 4"})
        self.create("Zależne", blockedBy=["1"])
        result = self.call("danaco_task_get", {"taskId": "2", "with_blockers": True})
        lines = core.strip_mark(result["content"][0]["text"]).split("\n")
        self.assertEqual(lines[0], "2\tpending\tnormal\tZależne")
        self.assertIn("blockedBy=1", lines[1])
        self.assertIn("blocker 1 pending Temat", lines)
        self.assertEqual(result["structuredContent"]["task"], {"id": "2", "subject": "Zależne", "description": "", "status": "pending",
                                                              "blocks": [], "blockedBy": ["1"]})

    def test_history_modes(self):
        self.create("a")
        self.call("danaco_task_update", {"taskId": "1", "priority": "high", "comment": "pilne"})
        self.call("danaco_task_update", {"taskId": "1", "status": "in_progress"})
        def entries(args: dict) -> int:
            return sum(1 for line in self.text("danaco_task_get", {"taskId": "1", **args}).split("\n") if re.match(r"r\d+ ", line))

        self.assertEqual(entries({"history": "full"}), 3)
        self.assertEqual(entries({}), 1)
        self.assertEqual(entries({"history": "none"}), 0)
        since = self.text("danaco_task_get", {"taskId": "1", "history": "none", "since_rev": 2})
        self.assertIn("r3 ", since)
        self.assertNotIn("r2 ", since)

    def test_unchanged_since(self):
        self.create("a")
        first = self.call("danaco_task_get", {"taskId": "1"})
        etag = first["structuredContent"]["etag"]
        self.assertEqual(self.text("danaco_task_get", {"taskId": "1", "unchanged_since": etag}), f"= {etag}")
        self.call("danaco_task_update", {"taskId": "1", "status": "in_progress"})
        again = self.call("danaco_task_get", {"taskId": "1", "unchanged_since": etag})
        self.assertNotIn("unchanged", again["structuredContent"])

    def test_fields_flatten_lists_in_text(self):
        self.create("a")
        self.create("b", blockedBy=["1"])
        result = self.call("danaco_task_get", {"taskId": "2", "fields": ["status", "blockedBy"]})
        self.assertEqual(core.strip_mark(result["content"][0]["text"]), "status=pending blockedBy=1")
        self.assertEqual({k: v for k, v in result["structuredContent"].items() if k not in ("meta", "activity", "digest", "danaco")},
                         {"ok": True, "status": "pending", "blockedBy": "1"})

    def test_multiple_ids_and_errors(self):
        self.create("a")
        self.create("b")
        text = self.text("danaco_task_get", {"taskId": "1", "ids": ["2"], "history": "none"})
        self.assertEqual([line.split("\t")[0] for line in text.split("\n") if "\t" in line], ["1", "2"])
        self.assertTrue(self.text("danaco_task_get", {"taskId": "9"}).startswith("ERR not_found: "))
        self.assertTrue(self.text("danaco_task_get", {}).startswith("ERR invalid_argument: "))

    def test_single_and_multiple_results_use_the_same_assignee_key(self):
        self.create("a", **{ASSIGNEE: "x"})
        self.create("b")
        single = self.data("danaco_task_get", {"taskId": "1"})
        self.assertEqual(single[ASSIGNEE], "x")
        self.assertNotIn("grev", single)
        multiple = self.data("danaco_task_get", {"taskId": "1", "ids": ["2"]})
        self.assertEqual(multiple["tasks"][0][ASSIGNEE], "x")
        self.assertNotIn("grev", multiple["tasks"][0])

    def test_description_is_trimmed_on_request(self):
        self.create("a", description="x" * 100)
        text = self.text("danaco_task_get", {"taskId": "1", "description_max_chars": 10})
        self.assertIn("x" * 10 + "…", text.split("\n"))


class ListTests(ServerCase):
    def setUp(self) -> None:
        super().setUp()
        self.create("pierwsze", priority="low", tags=["a"])
        self.create("drugie", priority="urgent", blockedBy=["1"], **{ASSIGNEE: "agent 2"})
        self.create("trzecie", status="in_progress", tags=["a", "b"])
        self.call("danaco_task_update", {"taskId": "1", "status": "completed"})

    def ids(self, **args) -> list[str]:
        text = self.text("danaco_task_list", args)
        return [] if text == "0" else [line.split("\t")[0] for line in text.split("\n")]

    def test_text_filters_reject_other_types_as_argument_errors(self):
        for field in ("tag", "search"):
            with self.subTest(field=field):
                result = self.call("danaco_task_list", {field: 5})
                self.assertTrue(result["isError"])
                self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")
        self.assertEqual(self.ids(tag="b"), ["3"])
        self.assertEqual(self.ids(search="trzecie"), ["3"])

    def test_default_rows_and_empty(self):
        text = self.text("danaco_task_list")
        self.assertEqual(text.split("\n")[1], f'2\tpending\turgent\tdrugie\t{ASSIGNEE}="agent 2"')
        self.assertEqual(self.ids(status="cancelled"), [])
        self.assertEqual(self.text("danaco_task_list", {"status": "cancelled"}), "0")

    def test_filters(self):
        self.assertEqual(self.ids(status="open"), ["2", "3"])
        self.assertEqual(self.ids(tag="a"), ["1", "3"])
        self.assertEqual(self.ids(**{ASSIGNEE: "agent 2"}), ["2"])
        self.assertEqual(self.ids(ready=True), ["2"])
        self.assertEqual(self.ids(search="TRZ"), ["3"])
        self.assertEqual(self.ids(sort="priority"), ["2", "3", "1"])
        self.assertEqual(self.ids(sort="id", order="desc"), ["3", "2", "1"])

    def test_views(self):
        summary = self.text("danaco_task_list", {"view": "summary"}).split("\n")
        self.assertEqual(summary, ["total=3 pending=1 in_progress=1 completed=1 progress=33%", "ready=2"])
        board = self.text("danaco_task_list", {"view": "board"}).split("\n")
        self.assertEqual([line for line in board if not line.startswith("  ")], ["in_progress 1", "pending 1", "completed 1"])
        self.create("dziecko", parent_id="3")
        tree = self.text("danaco_task_list", {"view": "tree"}).split("\n")
        self.assertEqual([line.split("\t")[0] for line in tree], ["1", "2", "3", "  4"])
        grouped = self.text("danaco_task_list", {"group_by": "status"}).split("\n")
        self.assertEqual(grouped[0], "in_progress")
        data = self.data("danaco_task_list", {"view": "summary"})
        self.assertEqual((data["total"], data["progress"], data["ready"]), (4, 25, ["2", "4"]))
        self.assertNotIn("tasks", data)

    def test_markdown_and_json_formats(self):
        markdown = self.text("danaco_task_list", {"format": "markdown"})
        self.assertTrue(markdown.startswith("| id | status"))
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_LIST_FORMAT": "markdown"}):
            self.assertTrue(self.text("danaco_task_list").startswith("| id | status"))
        payload = json.loads(self.text("danaco_task_list", {"format": "json"}))
        self.assertEqual([t["id"] for t in payload["tasks"]], ["1", "2", "3"])
        self.assertNotIn("meta", payload)

    def test_old_completed_hidden_with_hint(self):
        path = Path(os.environ["DANACO_CODE_CLI_TOOLS_TASKS_DIR"]) / f"{SESSION}.json"
        state = json.loads(path.read_text(encoding="utf-8"))
        state["tasks"]["1"]["closed_at"] = "2020-01-01T00:00:00Z"
        path.write_text(json.dumps(state), encoding="utf-8")
        result = self.call("danaco_task_list")
        lines = core.strip_mark(result["content"][0]["text"]).split("\n")
        self.assertEqual([line.split("\t")[0] for line in lines[:2]], ["2", "3"])
        self.assertTrue(lines[2].startswith("hint: 1 ukończone zadanie starsze niż 7 dni ukryto"))
        self.assertEqual(result["structuredContent"]["hidden_done"], 1)
        self.assertEqual(self.ids(include_done=True), ["1", "2", "3"])
        self.assertEqual(self.ids(status="completed"), ["1"])

    def test_pagination_with_limit_offset_and_cursor(self):
        for index in range(7):
            self.create(f"dodatkowe {index}")
        first = self.call("danaco_task_list", {"limit": 4})
        self.assertEqual(len(core.strip_mark(first["content"][0]["text"]).split("\n")), 4)
        cursor = first["structuredContent"]["next_cursor"]
        second = self.call("danaco_task_list", {"limit": 4, "cursor": cursor})
        ids = [line.split("\t")[0] for line in core.strip_mark(second["content"][0]["text"]).split("\n")]
        self.assertEqual(ids, ["5", "6", "7", "8"])
        last = self.call("danaco_task_list", {"limit": 4, "cursor": second["structuredContent"]["next_cursor"]})
        self.assertEqual([line.split("\t")[0] for line in core.strip_mark(last["content"][0]["text"]).split("\n")], ["9", "10"])
        self.assertNotIn("next_cursor", last["structuredContent"])
        self.assertEqual(self.ids(limit=3, offset=8), ["9", "10"])
        self.assertTrue(self.text("danaco_task_list", {"cursor": "bogus.0"}).startswith("ERR cursor_expired: "))

    def test_changed_since_and_unchanged_since(self):
        rev = self.data("danaco_task_list")["rev"]
        self.call("danaco_task_update", {"taskId": "3", "priority": "high"})
        self.assertEqual(self.ids(changed_since=rev), ["3"])
        etag = self.data("danaco_task_list")["etag"]
        self.assertEqual(self.text("danaco_task_list", {"unchanged_since": etag}), f"= {etag}")

    def test_overdue_and_save_to(self):
        self.call("danaco_task_update", {"taskId": "3", "due": "2020-01-01"})
        self.assertEqual(self.ids(overdue=True), ["3"])
        saved = self.call("danaco_task_list", {"save_to": "lista.txt"})
        self.assertTrue(core.strip_mark(saved["content"][0]["text"]).startswith("OK "))
        self.assertTrue(Path(saved["structuredContent"]["saved_to"]).read_text(encoding="utf-8").partition("\n")[2].startswith("1\tcompleted"))


class UpdateTests(ServerCase):
    def test_confirmation_and_builtin_result_shape(self):
        self.create("a")
        result = self.call("danaco_task_update", {"taskId": "1", "status": "in_progress", ASSIGNEE: "agent 3"})
        self.assertEqual(core.strip_mark(result["content"][0]["text"]), "OK 1 r2")
        data = result["structuredContent"]
        self.assertEqual((data["success"], data["taskId"], data["updatedFields"]), (True, "1", sorted([ASSIGNEE, "status"])))
        self.assertEqual(data["statusChange"], {"from": "pending", "to": "in_progress"})

    def test_unblocked_line_and_variable(self):
        self.create("a")
        self.create("b", blockedBy=["1"])
        text = self.text("danaco_task_update", {"taskId": "1", "status": "completed", "done_summary": "gotowe"})
        self.assertEqual(text, "OK 1 r2\nunblocked: 2")
        self.create("c")
        self.create("d", blockedBy=["3"])
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_AUTO_UNBLOCK": "0"}):
            self.assertEqual(self.text("danaco_task_update", {"taskId": "3", "status": "completed"}), "OK 3 r2")

    def test_bulk_delete_and_deleted_confirmation(self):
        for name in "abc":
            self.create(name)
        self.assertEqual(self.text("danaco_task_update", {"taskId": "1", "ids": ["2"], "status": "completed"}), "OK 2")
        self.assertEqual(self.text("danaco_task_update", {"taskId": "3", "status": "deleted"}), "OK 3 deleted")
        self.assertEqual(self.text("danaco_task_get", {"taskId": "3"}).split(":")[0], "ERR not_found")

    def test_cycle_stale_and_bad_status_are_compact_errors(self):
        self.create("a")
        self.create("b", blockedBy=["1"])
        cycle = self.text("danaco_task_update", {"taskId": "1", "addBlockedBy": ["2"]})
        self.assertTrue(cycle.startswith("ERR invalid_argument: Zależności tworzą cykl"))
        self.call("danaco_task_update", {"taskId": "1", "priority": "high"})
        self.assertTrue(self.text("danaco_task_update", {"taskId": "1", "priority": "low", "expect_rev": 1}).startswith("ERR stale: "))
        self.assertTrue(self.text("danaco_task_update", {"taskId": "1", "status": "done"}).startswith("ERR invalid_argument: "))

    def test_add_and_remove_blocks_tags_metadata(self):
        for name in "abc":
            self.create(name)
        self.call("danaco_task_update", {"taskId": "1", "addBlocks": ["2", "3"], "add_tags": ["x"], "metadata": {"k": 1}})
        self.assertEqual(self.data("danaco_task_get", {"taskId": "1"})["blocks"], ["2", "3"])
        self.call("danaco_task_update", {"taskId": "1", "removeBlocks": ["3"], "remove_tags": ["x"], "metadata": {"k": None}})
        card = self.data("danaco_task_get", {"taskId": "1"})
        self.assertEqual((card["blocks"], card["tags"]), (["2"], []))
        self.assertNotIn("metadata", card)

    def test_no_change_and_missing_task_id(self):
        self.create("a")
        self.assertEqual(self.text("danaco_task_update", {"taskId": "1", "priority": "normal"}), "OK 1 r1")
        self.assertTrue(self.text("danaco_task_update", {"status": "completed"}).startswith("ERR invalid_argument: "))


class ClearOutputTests(ServerCase):
    def test_every_scenario_passes_lint_in_all_modes(self):
        self.create("Pierwsze zadanie", description="opis", **{ASSIGNEE: "agent 1"})
        self.create("Drugie", blockedBy=["1"], tags=["t"])
        scenarios = [("danaco_task_create", {"subject": "x"}), ("danaco_task_get", {"taskId": "2", "history": "full", "with_blockers": True}),
                     ("danaco_task_list", {}), ("danaco_task_list", {"view": "board"}), ("danaco_task_list", {"view": "tree"}),
                     ("danaco_task_list", {"view": "summary"}), ("danaco_task_list", {"status": "cancelled"}),
                     ("danaco_task_update", {"taskId": "1", "status": "completed"}), ("danaco_task_get", {"taskId": "99"}),
                     ("danaco_task_update", {"taskId": "2", "addBlockedBy": ["2"]})]
        for tool, arguments in scenarios:
            for fmt in ("text", "compact"):
                for verbosity in ("normal", "quiet"):
                    args = dict(arguments, verbosity=verbosity)
                    if tool in ("danaco_task_list", "danaco_task_get"):
                        args["format"] = fmt
                    text = self.text(tool, args)
                    with self.subTest(tool=tool, arguments=args):
                        self.assertEqual(core.lint_text(text, fmt), [])

    def test_text_never_repeats_description_input_or_metadata_fields(self):
        result = self.call("danaco_task_create", {"subject": "Temat zadania", "description": "Bardzo długi opis zadania"})
        self.assertNotIn("Bardzo długi opis", core.strip_mark(result["content"][0]["text"]))
        self.assertFalse({"description", "content"} & set(result["structuredContent"]))
        self.assertIn("meta", result["structuredContent"])
        self.assertNotIn("elapsed_ms", core.strip_mark(result["content"][0]["text"]))

    def test_structured_content_matches_output_schema(self):
        self.create("a")
        specs = SERVER_MODULE.tool_definitions()
        for name, arguments in (("danaco_task_get", {"taskId": "1"}), ("danaco_task_list", {}), ("danaco_task_update", {"taskId": "1", "status": "completed"}),
                                ("danaco_task_create", {"subject": "b"})):
            with self.subTest(tool=name):
                self.assertEqual(core.check_against_schema(self.data(name, arguments), specs[name].output_schema()), [])


class BoardFileTests(ServerCase):
    def test_board_file_counter_and_sections_follow_every_change(self):
        self.create("Pierwsze", priority="high")
        self.create("Drugie", blockedBy=["1"])
        board = self.session_file("tasks.md").read_text(encoding="utf-8").split("\n")
        self.assertEqual(board[0], f"# Zadania sesji {SESSION}")
        self.assertIn("Licznik: **otwarte 2 · w toku 0 · zrobione 0** · zablokowane 0 · anulowane 0 · postęp 0%", board)
        self.call("danaco_task_update", {"taskId": "1", "status": "completed", "done_summary": "zrobione"})
        board = self.session_file("tasks.md").read_text(encoding="utf-8")
        self.assertIn("**otwarte 1 · w toku 0 · zrobione 1**", board)
        self.assertIn("- [x] **1** Pierwsze — priorytet high · zrobione", board)

    def test_board_sync_can_be_disabled(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_BOARD_SYNC": "0"}):
            self.create("a")
        self.assertFalse(self.session_file("tasks.md").exists())

    def test_activity_stream_has_one_row_per_task_call(self):
        self.create("Temat")
        self.call("danaco_task_update", {"taskId": "1", "status": "completed", "done_summary": "koniec"})
        rows = self.session_file("activity.md").read_text(encoding="utf-8").strip().split("\n")[1:]
        self.assertEqual(len(rows), 2)
        self.assertIn("task_create", rows[0])
        self.assertIn("1 Temat — Utworzono zadanie", rows[0])
        self.assertIn("task_update", rows[1])
        self.assertIn("Zakończone: koniec", rows[1])
        self.assertEqual(self.out[0]["result"]["structuredContent"]["activity"]["tool"], "task_update")


class MirrorTests(ServerCase):
    def test_tasks_are_mirrored_in_code_cli_layout(self):
        self.create("Temat", description="opis", activeForm="Robię")
        self.create("Drugie", blockedBy=["1"])
        self.call("danaco_task_update", {"taskId": "1", "status": "in_progress", ASSIGNEE: "agent 7"})
        self.assertEqual(json.loads(self.mirror_file("1.json").read_text(encoding="utf-8")),
                         {"id": "1", "subject": "Temat", "description": "opis", "activeForm": "Robię", "status": "in_progress",
                          "blocks": ["2"], "blockedBy": [], ASSIGNEE: "agent 7"})
        self.assertEqual(self.mirror_file(".highwatermark").read_text(encoding="utf-8"), "2")

    def test_mirror_can_be_disabled_or_redirected(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_NATIVE_SYNC": "0"}):
            self.create("a")
        self.assertFalse(self.mirror_file("1.json").exists())
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_NATIVE_DIR": str(self.root / "elsewhere")}):
            self.create("b")
        self.assertTrue((self.root / "elsewhere" / SESSION / "2.json").exists())

    def test_no_mirror_without_session_identifier_or_config_directory(self):
        os.environ.pop("CLAUDE_CODE_SESSION_ID")
        self.create("a")
        self.assertFalse((self.root / "config").exists())
        os.environ["CLAUDE_CODE_SESSION_ID"] = SESSION
        os.environ.pop("CLAUDE_CONFIG_DIR")
        self.create("b")
        self.assertFalse((self.root / "config").exists())

    def test_foreign_file_gives_warning_line(self):
        self.create("moje")
        self.mirror_file("1.json").write_text('{"id":"1","subject":"cudze"}', encoding="utf-8")
        text = self.text("danaco_task_update", {"taskId": "1", "priority": "high"})
        self.assertEqual(text.split("\n")[0], "OK 1 r2")
        self.assertTrue(text.split("\n")[1].startswith("warn: zadanie 1: plik w magazynie Code CLI ma cudzą treść"))
        self.assertEqual(self.text("danaco_task_create", {"subject": "kolejne"}), "OK 2")

    def test_new_numbers_skip_ids_used_by_code_cli(self):
        self.mirror_file("1.json").parent.mkdir(parents=True)
        self.mirror_file("1.json").write_text('{"id":"1","subject":"cudze"}', encoding="utf-8")
        self.assertEqual(self.text("danaco_task_create", {"subject": "moje"}), "OK 2")


class DefaultOutputTests(ServerCase):
    """Domyślny tryb rdzenia: odpowiedź bez structuredContent, pełne dane w pliku structured.jsonl sesji."""

    def setUp(self) -> None:
        super().setUp()
        os.environ.pop("DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT")

    def records(self) -> list[dict]:
        path = self.session_file("structured.jsonl")
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def test_response_has_only_clean_text_and_no_output_schema(self):
        result = self.call("danaco_task_create", {"subject": "Temat"})
        self.assertNotIn("structuredContent", result)
        self.assertEqual(core.strip_mark(result["content"][0]["text"]), "OK 1")
        self.assertTrue(all("outputSchema" not in tool for tool in self.server.tools_list()))
        self.assertEqual(core.lint_text(self.text("danaco_task_list")), [])

    def test_records_keep_the_result_shape_of_builtin_task_tools(self):
        self.call("danaco_task_create", {"subject": "Temat"})
        self.call("danaco_task_update", {"taskId": "1", "status": "in_progress"})
        created, updated = self.records()
        self.assertEqual((created["tool"], created["data"]["task"]), ("danaco_task_create", {"id": "1", "subject": "Temat"}))
        data = updated["data"]
        self.assertEqual((data["success"], data["taskId"], data["updatedFields"], data["statusChange"]),
                         (True, "1", ["status"], {"from": "pending", "to": "in_progress"}))

    def test_mirror_and_board_work_without_structured_content(self):
        self.call("danaco_task_create", {"subject": "Temat", "description": "opis"})
        self.assertEqual(json.loads(self.mirror_file("1.json").read_text(encoding="utf-8"))["status"], "pending")
        self.assertIn("**1** Temat", self.session_file("tasks.md").read_text(encoding="utf-8"))


class StateTests(ServerCase):
    def test_sessions_are_isolated(self):
        self.create("w pierwszej sesji")
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "inna-sesja"}):
            self.assertEqual(self.text("danaco_task_list"), "0")
            self.assertEqual(self.create("w drugiej"), "1")
        self.assertEqual(len(self.text("danaco_task_list").split("\n")), 1)

    def test_default_state_directory_uses_session_directory_then_tmpdir(self):
        os.environ.pop("DANACO_CODE_CLI_TOOLS_TASKS_DIR")
        with mock.patch.dict(os.environ, {"DANACO_SESSION": str(self.root / "session-dir")}):
            self.assertEqual(SERVER_MODULE.tasks_dir(), str(self.root / "session-dir" / "tasks"))
        self.assertEqual(SERVER_MODULE.tasks_dir(), str(self.root / "danaco-tools" / "tasks"))

    def test_concurrent_tool_calls_keep_state_consistent(self):
        def worker(index: int) -> None:
            for step in range(8):
                self.server.call_tool(f"{index}-{step}", "danaco_task_create", {"subject": f"w{index} s{step}"})

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        responses = [message["result"] for message in self.out]
        self.assertEqual(len(responses), 48)
        self.assertFalse(any(r["isError"] for r in responses))
        ids = sorted(int(r["structuredContent"]["created"][0]) for r in responses)
        self.assertEqual(ids, list(range(1, 49)))
        state = json.loads((Path(os.environ["DANACO_CODE_CLI_TOOLS_TASKS_DIR"]) / f"{SESSION}.json").read_text(encoding="utf-8"))
        self.assertEqual(len(state["tasks"]), 48)
        board = self.session_file("tasks.md").read_text(encoding="utf-8")
        self.assertIn("otwarte 48", board)
        self.assertEqual(len(list(self.mirror_file("1.json").parent.glob("*.json"))), 48)


class GuardTests(ServerCase):
    def test_area_switch_and_account_filter(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_TASKS_ENABLED": "0"}):
            self.assertTrue(self.text("danaco_task_list").startswith("ERR disabled: "))
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_MAIN_AGENT_TASKS_TOOLS_FILTER_ENABLED": "1",
                                          "DANACO_CODE_CLI_MAIN_AGENT_TASKS_TOOLS_ALLOWED": "danaco_task_get,danaco_task_list"}):
            self.assertEqual(self.text("danaco_task_list"), "0")
            self.assertTrue(self.text("danaco_task_create", {"subject": "a"}).startswith("ERR disabled: "))

    def test_metadata_and_tags_are_validated(self):
        self.assertEqual(self.data("danaco_task_create", {"subject": "a", "tags": ["a b"]})["error"]["code"], "invalid_argument")
        self.assertEqual(self.data("danaco_task_create", {"subject": "a", "metadata": ["lista"]})["error"]["code"], "invalid_argument")


class ProcessTests(unittest.TestCase):
    def test_server_process_speaks_json_rpc_over_stdio(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.realpath(tmp)
            env = {k: v for k, v in os.environ.items() if not k.startswith(CONTROL_PREFIXES)}
            env.update(TMPDIR=root, CLAUDE_CODE_SESSION_ID="proc-sess", DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR=f"{root}/results",
                       DANACO_CODE_CLI_TOOLS_TASKS_DIR=f"{root}/tasks", DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR=f"{root}/cache", HOME=root)
            env.pop("CLAUDE_CONFIG_DIR", None)
            def run(*calls) -> dict:
                output = subprocess.run([sys.executable, str(MCP / "danaco-tasks-mcp.py")], input="\n".join(map(json.dumps, calls)) + "\n",
                                        text=True, capture_output=True, env=env, timeout=60, check=True).stdout
                return {json.loads(line)["id"]: json.loads(line) for line in output.splitlines()}

            def call(id_: int, name: str, arguments: dict) -> dict:
                return {"jsonrpc": "2.0", "id": id_, "method": "tools/call", "params": {"name": name, "arguments": arguments}}

            first = run({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, call(3, "danaco_task_create", {"subject": "z procesu"}),
                        call(5, "danaco_nieznane", {}))
            second = run(call(4, "danaco_task_list", {}))
            self.assertEqual(first[1]["result"]["serverInfo"]["name"], "danaco-tasks-mcp")
            self.assertEqual(len(first[2]["result"]["tools"]), 6)
            self.assertEqual(core.strip_mark(first[3]["result"]["content"][0]["text"]), "OK 1")
            self.assertEqual(first[5]["error"]["code"], -32602)
            self.assertEqual(core.strip_mark(second[4]["result"]["content"][0]["text"]), "1\tpending\tnormal\tz procesu")
            self.assertTrue(Path(root, "results", "proc-sess", "tasks.md").exists())


if __name__ == "__main__":
    unittest.main()
