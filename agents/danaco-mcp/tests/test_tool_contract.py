# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Test kontraktu narzędzi MCP: reguły opisu i schematu dla każdego modułu serwera z module_servers.MODULE_SERVERS (tools/list z procesu serwera; wpis servers.tsv sprawdza osobny test) oraz
dla narzędzi nowego typu na wszystkich poziomach schematu; test akceptacyjny „brak nalotu” (tekst wyniku bez ozdobników, powtórzeń wejścia i metadanych).

Serwery istniejące (LEGACY_SERVERS) są zwolnione z reguł dodanych później (limit 80 znaków dla pól własnych, brak pól
nie-skalarnych); pola wspólne dokładane przez rdzeń podlegają limitowi 80 znaków we wszystkich serwerach.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import cache
import mcp_core as core
import module_servers
import test_mcp_core as fixtures
import tools_list_snapshot as snapshot

LEGACY_SERVERS = {"danaco-programs-mcp", "danaco-agents-mcp"}
# Serwery maszyn wirtualnych (krotki bez pól wspólnych jak serwery istniejące); nazwy narzędzi (`info`, `exec`, …) są wpisane w uprawnieniach
# `tools.json` kont jako `mcp__danaco-vm-<pula>__<narzędzie>`, więc nie mają przedrostka `danaco_`, a rozróżnia je przedrostek serwera.
VM_SERVERS = {"danaco-vm-windows", "danaco-vm-android", "danaco-vm-linux", "danaco-vm-design-studio"}
TUPLE_SERVERS = LEGACY_SERVERS | VM_SERVERS
SENTENCE = re.compile(r"^[A-ZĄĆĘŁŃÓŚŹŻ].*[.)]$")


def registered_servers() -> list[tuple[str, Path]]:
    """Moduły serwerów tego katalogu (`module_servers.MODULE_SERVERS`): od 8.11.2026 `servers.tsv` rejestruje jeden serwer `Danaco`,
    a kontrakt z tych testów dotyczy nadal kodu modułów; rejestr `servers.tsv` sprawdza `test_servers_tsv_registers_the_danaco_server`."""
    return [(name, MCP / file) for name, file in module_servers.MODULE_SERVERS]


def list_tools(path: Path, structured: bool = False) -> list[dict]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "exchange").mkdir()
        env = dict(os.environ, HOME=str(root), TMPDIR=str(root), DANACO_PROGRAMS_MODE="local",
                   DANACO_CATALOG=str(snapshot.build_catalog(root)), DANACO_EXCHANGE_DIR=str(root / "exchange"))
        for name in [n for n in env if n.startswith(("DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_TOOLS_"))]:
            env.pop(name)
        env.pop("DANACO_ASSIGNMENT", None)
        if structured:
            env["DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT"] = "1"
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        out = subprocess.run([sys.executable, str(path)], input="\n".join(json.dumps(m) for m in lines) + "\n", text=True,
                             capture_output=True, env=env, timeout=60, check=True).stdout
    return next(json.loads(line) for line in out.splitlines() if json.loads(line)["id"] == 2)["result"]["tools"]


class ContractMixin(unittest.TestCase):
    """Reguły kontraktu jednego narzędzia; `legacy` zwalnia z reguł nowszych."""

    def check_tool(self, server: str, tool: dict, legacy: bool) -> None:
        name = tool["name"]
        self.assertRegex(f"mcp__{server}__{name}", r"^[a-zA-Z0-9_-]{1,64}$")
        self.assertTrue(name.startswith("danaco_") or server in VM_SERVERS, name)
        description = tool["description"]
        self.assertLessEqual(len(description), 2000, name)
        self.assertLessEqual(len(description.split("\n", 1)[0]), 160, name)
        self.assertIn("# Instrukcje", description, name)
        self.assertRegex(description, r"NIE|NIGDY", name)
        self.assertTrue(tool["title"], name)
        self.assertIn("readOnlyHint", tool["annotations"], name)
        schema = tool["inputSchema"]
        self.assertEqual(schema["type"], "object")
        self.assertIs(schema["additionalProperties"], False, name)
        for field, definition in schema["properties"].items():
            where = f"{name}.{field}"
            self.assertTrue(definition.get("description"), where)
            self.assertRegex(definition["description"], SENTENCE, where)
            if not legacy:
                self.assertIn(definition.get("type"), ("string", "integer", "number", "boolean", "array", "object"), where)
                if field not in schema.get("required", []):
                    self.assertIn("Domyślnie", definition["description"], where)
            else:
                self.assertNotEqual(definition.get("type"), "object", where)
            if field in core.COMMON_FIELDS or field == "result_format":
                self.assertLessEqual(len(definition["description"]), 80, where)
        for field in schema.get("required", []):
            self.assertIn(field, schema["properties"], f"{name}: wymagane pole {field} bez definicji")
        output = tool.get("outputSchema")
        if output:
            self.assertEqual(output["type"], "object", name)
            if not legacy:
                self.assertEqual(output["required"], ["ok"], name)
                self.assertTrue({"ok", "meta", "digest", "saved_to", "unchanged", "etag", "next_cursor", "error"} <= set(output["properties"]))
        if not legacy:
            self.assertEqual(len(re.findall(r"^# Instrukcje", description, re.MULTILINE)), 1, name)


class RegisteredServersContract(ContractMixin, unittest.TestCase):
    def test_servers_tsv_registers_the_danaco_server(self):
        """`servers.tsv` ma jeden wpis, serwer `Danaco`; jego `tools/list` udostępnia grupy narzędzi modułów z tego katalogu."""
        self.assertEqual(module_servers.registry_rows(), [list(module_servers.REGISTERED_SERVER)])
        self.assertTrue((MCP / module_servers.REGISTERED_SERVER[1]).is_file())
        names = module_servers.registered_tool_names()
        self.assertEqual(len(names), len(set(names)))
        self.assertLessEqual({"DanacoFiles", "DanacoShell", "DanacoTasks", "DanacoAgents", "DanacoWeb"}, set(names))
        for name in names:
            self.assertRegex(f"mcp__{module_servers.REGISTERED_SERVER[0]}__{name}", r"^[a-zA-Z0-9_-]{1,64}$")

    def test_every_registered_server_follows_contract(self):
        servers = registered_servers()
        self.assertTrue({n for n, _ in servers} >= LEGACY_SERVERS)
        for server, path in servers:
            tools = list_tools(path)
            self.assertTrue(tools, server)
            names = [t["name"] for t in tools]
            self.assertEqual(len(names), len(set(names)), server)
            for tool in tools:
                with self.subTest(server=server, tool=tool["name"]):
                    self.check_tool(server, tool, server in TUPLE_SERVERS)

    def test_output_schema_only_when_structured_output_is_enabled(self):
        for server, path in registered_servers():
            self.assertTrue(all("outputSchema" not in t for t in list_tools(path)), server)
            enabled = list_tools(path, structured=True)
            for tool in enabled:
                with self.subTest(server=server, tool=tool["name"]):
                    self.check_tool(server, tool, server in TUPLE_SERVERS)
            if server in LEGACY_SERVERS:
                self.assertTrue(any("outputSchema" in t for t in enabled), server)

    def test_legacy_servers_expose_no_common_fields(self):
        """Serwery istniejące i serwery maszyn wirtualnych nie dostają pól wspólnych (tools/list bez zmian)."""
        for server, path in registered_servers():
            if server not in TUPLE_SERVERS:
                continue
            for tool in list_tools(path):
                with self.subTest(server=server, tool=tool["name"]):
                    self.assertFalse(set(tool["inputSchema"]["properties"]) & {"verbosity", "fields", "meta", "budget_tokens", "cursor",
                                                                              "save_to", "unchanged_since", "note"})


class SpecContract(ContractMixin, fixtures.ServerCase):
    def test_new_style_tools_follow_contract_on_every_level(self):
        for level in ("basic", "standard", "full"):
            with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": level}):
                for tool in self.server.tools_list():
                    if tool["name"] in ("danaco_echo", "danaco_boom", "danaco_arg"):
                        continue
                    with self.subTest(level=level, tool=tool["name"]):
                        self.check_tool("danaco-test-mcp", tool, False)


class CleanOutputAcceptance(fixtures.ServerCase):
    """Czysty wynik dla scenariuszy: sukces, ucięcie, błąd, odmowa, unchanged, save_to, potwierdzenie, powłoka; tryby text/compact/quiet."""

    MODES = (("text", "normal"), ("compact", "normal"), ("text", "quiet"), ("compact", "quiet"))

    def scenarios(self):
        etag = cache.etag(fixtures.BODY)
        return [
            ("success", "danaco_read", {"file_path": "/a/b"}),
            ("truncated", "danaco_read", {"file_path": "big"}),
            ("error", "danaco_read", {"file_path": "missing"}),
            ("denied", "danaco_read", {"file_path": "protected"}),
            ("unchanged", "danaco_read", {"file_path": "/a/b", "unchanged_since": etag}),
            ("saved", "danaco_read", {"file_path": "/a/b", "save_to": "wynik.txt"}),
            ("confirmation", "danaco_write", {"file_path": "/a/b", "content": "treść zapisu pliku"}),
            ("shell", "danaco_shell", {"command": "polecenie-uzytkownika --flaga"}),
        ]

    def each(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full"}):
            for label, tool, arguments in self.scenarios():
                for fmt, verbosity in self.MODES:
                    args = dict(arguments, verbosity=verbosity)
                    args["result_format" if tool == "danaco_shell" else "format"] = fmt
                    if tool == "danaco_write":
                        args.pop("format")
                    yield label, tool, args, fmt, self.result(tool, args)

    def test_text_only_output_meets_clean_result_contract(self):
        """Bez structuredContent (domyślnie) tekst jest jedynym kanałem do modelu: czysty, bez echa wejścia i bez metadanych."""
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "0"}):
            for label, tool, args, fmt, result in self.each():
                with self.subTest(scenario=label, tool=tool, mode=fmt, verbosity=args["verbosity"]):
                    self.assertEqual(set(result), {"content", "isError", "_meta"})
                    text = core.strip_mark(result["content"][0]["text"])
                    self.assertEqual(core.lint_text(text, fmt), [])
                    self.assertFalse(text.startswith("@ "))
                    for key in ("content", "command"):
                        if isinstance(args.get(key), str) and len(args[key]) >= 8:
                            self.assertNotIn(args[key], text)
            verbose = self.result("danaco_read", {"file_path": "/a", "verbosity": "verbose"})
            self.assertTrue(core.strip_mark(verbose["content"][0]["text"]).startswith("@ read "))

    def test_lint_text_has_no_violations(self):
        for label, tool, args, fmt, result in self.each():
            with self.subTest(scenario=label, tool=tool, mode=fmt, verbosity=args["verbosity"]):
                self.assertEqual(core.lint_text(core.strip_mark(result["content"][0]["text"]), fmt), [])

    def test_no_echo_of_input_in_text(self):
        for label, tool, args, fmt, result in self.each():
            text = core.strip_mark(result["content"][0]["text"])
            for key in ("content", "command"):
                value = args.get(key)
                if isinstance(value, str) and len(value) >= 8:
                    with self.subTest(scenario=label, field=key):
                        self.assertNotIn(value, text)
            with self.subTest(scenario=label, field="structured"):
                self.assertFalse({"content", "command", "old_string", "new_string", "stdin", "url", "query"} & set(result["structuredContent"]))

    def test_metadata_only_in_structured_content(self):
        for label, tool, args, fmt, result in self.each():
            with self.subTest(scenario=label, mode=fmt, verbosity=args["verbosity"]):
                text, data = core.strip_mark(result["content"][0]["text"]), result["structuredContent"]
                self.assertIn("meta", data)
                for name in ("elapsed_ms", "request_id", "bytes_out", "est_tokens", "saved_tokens_est", "limits_hit"):
                    self.assertNotIn(name, text)
                spec = fixtures.sample_tools()[tool]
                self.assertEqual(core.check_against_schema(data, spec.output_schema()), [])

    def test_json_text_equals_structured_content_without_meta(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full"}):
            for label, tool, arguments in self.scenarios():
                if tool == "danaco_write":
                    continue
                args = dict(arguments, **{"result_format" if tool == "danaco_shell" else "format": "json"})
                result = self.result(tool, args)
                if label in ("error", "denied", "unchanged"):  # linie ERR i = obowiązują w każdym trybie
                    self.assertRegex(core.strip_mark(result["content"][0]["text"]), r"^(ERR [a-z_]+: |= [0-9a-f]{12})", label)
                    continue
                expected = {k: v for k, v in result["structuredContent"].items() if k not in ("meta", "activity", "danaco")}
                with self.subTest(scenario=label):
                    self.assertEqual(json.loads(core.strip_mark(result["content"][0]["text"])), expected)

    def test_render_is_a_pure_function_of_data(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full"}):
            first = core.strip_mark(self.result("danaco_read", {"file_path": "/a/b", "format": "compact"})["content"][0]["text"])
            second = core.strip_mark(self.result("danaco_read", {"file_path": "/a/b", "format": "compact"})["content"][0]["text"])
        self.assertEqual(first, second)
        result = core.ToolResult(text="a\nb")
        env = {"ok": True, "lines": 2}
        self.assertEqual(core.render_text(result, env, "text", "normal", "render", None), core.render_text(result, env, "text", "normal", "render", None))

    def test_confirmations_and_errors_match_grammar(self):
        confirmation = re.compile(r"^OK( \S+)+$")
        for verbosity in ("quiet", "normal"):
            text = self.text("danaco_write", {"file_path": "/a", "content": "x", "verbosity": verbosity})
            with self.subTest(verbosity=verbosity):
                self.assertRegex(text, confirmation)
                self.assertNotIn("\n", text)
                self.assertLessEqual(len(text), 80)
        for path in ("missing", "protected", "boom"):
            text = self.text("danaco_read", {"file_path": path})
            with self.subTest(error=path):
                lines = text.split("\n")
                self.assertRegex(lines[0], r"^ERR [a-z_]+: ")
                self.assertLessEqual(len(lines[0]), 400 + 12)
                self.assertTrue(len(lines) == 1 or (len(lines) == 2 and lines[1].startswith("hint: ") and len(lines[1]) <= 206))

    def test_verbose_header_only_in_verbose(self):
        verbose = self.text("danaco_read", {"file_path": "/a", "verbosity": "verbose"}).split("\n")
        self.assertRegex(verbose[0], r"^@ read \d+ms etag=[0-9a-f]{12} cached=[01]$")
        self.assertEqual("\n".join(verbose[1:]), fixtures.BODY)
        self.assertEqual(core.lint_text("\n".join(verbose)), [])
        for verbosity in ("normal", "quiet"):
            self.assertFalse(self.text("danaco_read", {"file_path": "/a", "verbosity": verbosity}).startswith("@ "))

    def test_fields_limit_text_and_structured_content(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": "full"}):
            result = self.result("danaco_read", {"file_path": "/a", "fields": ["size", "lines"]})
        data = {k: v for k, v in result["structuredContent"].items() if k not in ("meta", "activity", "danaco")}
        self.assertEqual(data, {"ok": True, "size": 28, "lines": 2})
        self.assertEqual(core.strip_mark(result["content"][0]["text"]), "size=28 lines=2")

    def test_lint_detects_violations(self):
        samples = {"\n\nx": "puste wiersze", "x\n": "puste wiersze", "\x1b[31mczerwony\x1b[0m": "ANSI", "====": "ozdobna", "# Nagłówek": "Markdown",
                   "Sukces: zapisano": "wypełniacz", "x  ": "spacje", "pole=None": "pusta wartość", "elapsed_ms=5": "metadane",
                   "✅ ✅": "piktograficzne"}
        for text, fragment in samples.items():
            with self.subTest(text=text):
                self.assertTrue(any(fragment.split()[0] in problem for problem in core.lint_text(text)), core.lint_text(text))
        self.assertEqual(core.lint_text("# Nagłówek", "markdown"), [])
        self.assertEqual(core.lint_text("0"), [])


class SanitizeAndRenderTests(unittest.TestCase):
    def test_sanitize_normalizes_edges_and_control_characters(self):
        self.assertEqual(core.sanitize("﻿\n\na\x00b\x1b[1mc\x1b[0m\r\nd\n\n"), "abc\nd")

    def test_kv_values_quoting_and_pairs(self):
        self.assertEqual(core.kv_value("abc"), "abc")
        self.assertEqual(core.kv_value('a b'), '"a b"')
        self.assertEqual(core.kv_value('x="y"'), '"x=\\"y\\""')
        self.assertEqual(core.kv_value(True), "1")
        self.assertEqual(core.render_pairs({"a": 1, "b": 0, "c": "", "d": None, "e": "x y", "f": False, "g": [1]}), 'a=1 b=0 e="x y" f=0')
        self.assertEqual(core.render_rows([{"a": 1, "b": "x"}, {"a": 2, "b": "y"}], ["a", "b"]), "1\tx\n2\ty")

    def test_json_rendering_is_compact_and_skips_empty(self):
        self.assertEqual(core.render_json({"ok": True, "n": 0, "s": "", "l": [], "d": {"a": None, "b": 1}, "z": "zażółć"}),
                         '{"ok":true,"n":0,"d":{"b":1},"z":"zażółć"}')


if __name__ == "__main__":
    unittest.main()
