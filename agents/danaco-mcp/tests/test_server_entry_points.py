# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Punkty wejścia serwera plików i filtr środowiska procesu: rejestracja narzędzi z dwóch modułów, `main`, `tools_list` oraz
ponowne uruchomienie z samymi zmiennymi dozwolonymi."""
from __future__ import annotations

import os
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mcp_environment
from module_loader import load_module

files_server = load_module("danaco_files_entry_points", MCP / "danaco-files-mcp.py")


class FilesServerEntryTests(unittest.TestCase):
    def setUp(self) -> None:
        files_server._LOADED = None
        self.addCleanup(setattr, files_server, "_LOADED", None)

    def test_same_tool_registered_by_two_modules_is_an_error(self):
        module = types.SimpleNamespace(tool_specs=lambda: {"danaco_read": object()})
        with mock.patch.object(files_server.importlib, "import_module", return_value=module), self.assertRaises(RuntimeError) as caught:
            files_server.load_tools()
        self.assertIn("danaco_read", str(caught.exception))

    def test_tools_are_loaded_once_and_listed(self):
        first = files_server.load_tools()
        self.assertIs(files_server.load_tools(), first)
        self.assertEqual({tool["name"] for tool in files_server.tools_list()}, set(first))

    def test_main_serves_the_server(self):
        with mock.patch.object(files_server.SERVER, "serve") as serve:
            files_server.main()
        serve.assert_called_once_with()


class RestartWithAllowedEnvironmentTests(unittest.TestCase):
    def test_nothing_happens_when_the_marker_is_set_or_the_environment_is_already_clean(self):
        with mock.patch.dict(os.environ, {mcp_environment.MARKER: "1", "SOME_SECRET_TOKEN": "x"}), mock.patch.object(mcp_environment.os, "execve") as execve:
            mcp_environment.restart_with_allowed_environment()
        execve.assert_not_called()
        with mock.patch.dict(os.environ, {"PATH": "/usr/bin"}, clear=True), mock.patch.object(mcp_environment.os, "execve") as execve:
            mcp_environment.restart_with_allowed_environment()
        execve.assert_not_called()

    def test_foreign_variables_trigger_one_restart_with_the_clean_environment(self):
        with mock.patch.dict(os.environ, {"PATH": "/usr/bin", "DANACO_CODE_CLI_TOOLS_CORE_META": "min", "SOME_SECRET_TOKEN": "x", "OTHER": "y"}, clear=True), \
                mock.patch.object(mcp_environment.os, "execve") as execve:
            mcp_environment.restart_with_allowed_environment(["/usr/bin/python3", "server.py"])
        program, arguments, clean = execve.call_args.args
        self.assertEqual((program, arguments), ("/usr/bin/python3", ["/usr/bin/python3", "server.py"]))
        self.assertEqual(clean, {"PATH": "/usr/bin", "DANACO_CODE_CLI_TOOLS_CORE_META": "min", mcp_environment.MARKER: "1"})

    def test_credential_names_are_recognised_by_whole_segments_inside_the_variable_family(self):
        self.assertTrue(mcp_environment.is_credential_name("GITHUB_TOKEN"))
        self.assertTrue(mcp_environment.is_credential_name("DANACO_CODE_CLI_TOOLS_CORE_API_KEY"))
        self.assertFalse(mcp_environment.is_credential_name("DANACO_CODE_CLI_TOOLS_CORE_BUDGET_TOKENS"))
        self.assertFalse(mcp_environment.is_credential_name("MAX_MCP_OUTPUT_TOKENS"))
        self.assertTrue(mcp_environment.is_credential_name("SSH_AUTH_SOCK"))

    def test_command_environment_passes_only_system_names_and_extras(self):
        source = {"PATH": "/usr/bin", "HOME": "/h", "SSH_AUTH_SOCK": "/s", "DANACO_CODE_CLI_TOOLS_CORE_META": "min", "LC_ALL": "C", "GITHUB_TOKEN": "x"}
        result = mcp_environment.command_environment(source, TMPDIR="/t")
        self.assertEqual(result, {"PATH": "/usr/bin", "HOME": "/h", "LC_ALL": "C", "TMPDIR": "/t"})


if __name__ == "__main__":
    unittest.main()
