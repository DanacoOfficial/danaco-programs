# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Czysty wynik (D-12): reguły lintu ramy, wybór pól `fields` z danymi nieskalarnymi, nagłówek verbose przy `save_to`
i korelacja zdarzeń zakończenia zadań w tle."""
from __future__ import annotations

import sys
import time
import unittest
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import activity
import mcp_core as core
import test_mcp_core as core_base
import test_shell_mcp as shell_base


class LintRuleTests(unittest.TestCase):
    def test_frame_defects_are_reported(self):
        cases = {
            "podwójny pusty wiersz": "OK abc12345 59B +2-0\n\n\nx",
            "ślad wyjątku": "ERR internal: x\nTraceback (most recent call last):\n  File \"a.py\", line 1",  # nazwy-ok: literał nagłówka śladu wyjątku Pythona, musi odpowiadać wyjściu interpretera
            "znak BOM": "\ufeffOK 1",
            "nagłówek Markdown": "OK\n# \nx",
            "spacje końcowe": "OK \nx",
            "puste wiersze na początku lub końcu": "\nOK",
        }
        for violation, text in cases.items():
            with self.subTest(violation=violation):
                self.assertIn(violation, core.lint_text(text))

    def test_clean_frames_pass(self):
        for text in ("OK abc12345 59B +2-0", "1\tone\n\n3\tthree", "ERR not_found: Plik nie istnieje.\nhint: Sprawdź ścieżkę."):
            with self.subTest(text=text):
                self.assertEqual(core.lint_text(text), [])

    def test_verbatim_fragments_are_exempt(self):
        text = "1\tTraceback (most recent call last):\n\n\n2\tx"  # nazwy-ok: literał nagłówka śladu wyjątku Pythona, musi odpowiadać wyjściu interpretera
        self.assertEqual(core.lint_text(text, "text", [text]), [])


class FieldsRenderingTests(core_base.ServerCase):
    def setUp(self) -> None:
        super().setUp()
        spec = core.ToolSpec("danaco_read", lambda arg, ctx: core.ToolResult(
            data={"count": 2, "name": "a b", "entries": [{"path": "/x", "size": 1}, {"path": "/y", "size": 0}], "empty": []}, text="treść"),
            "Odczyt", "Czyta.", {"file_path": {"type": "string", "description": "Ścieżka. Domyślnie brak."}}, [], {},
            {"count": {"type": "integer"}, "name": {"type": "string"}, "entries": {"type": "array"}, "empty": {"type": "array"}}, "read")
        self.server = core.Server("s", "1", lambda: {"danaco_read": spec}, "i", area="FILES", emit=self.out.append)

    def test_scalar_and_non_scalar_fields_are_both_returned(self):
        self.assertEqual(self.text("danaco_read", {"fields": ["count", "name"]}), 'count=2 name="a b"')
        self.assertEqual(self.text("danaco_read", {"fields": ["entries"]}), 'entries=[{"path":"/x","size":1},{"path":"/y","size":0}]')
        self.assertEqual(self.text("danaco_read", {"fields": ["count", "entries"]}),
                         'count=2 entries=[{"path":"/x","size":1},{"path":"/y","size":0}]')

    def test_empty_selection_gives_ok(self):
        self.assertEqual(self.text("danaco_read", {"fields": ["empty"]}), "OK")


class VerboseHeaderTests(core_base.ServerCase):
    def test_saved_result_in_verbose_mode_has_the_header_line(self):
        text = self.text("danaco_read", {"file_path": "ok", "save_to": "wynik.txt", "verbosity": "verbose"})
        lines = text.split("\n")
        self.assertRegex(lines[0], r"^@ read \d+ms etag=[0-9a-f]{12} cached=0$")
        self.assertRegex(lines[1], r"^OK \S+wynik\S*\.txt \d+B")

    def test_saved_result_in_normal_mode_stays_without_header(self):
        self.assertTrue(self.text("danaco_read", {"file_path": "ok", "save_to": "wynik.txt"}).startswith("OK "))


class JobFinishEventTests(shell_base.ShellCase):
    def test_finish_event_carries_the_job_as_correlation_id(self):
        job_id = self.background("true")
        end = time.time() + 10
        rows: list[dict] = []
        while time.time() < end and not rows:
            rows = [event for event in activity.iter_events("sess-shell") if event["tool"] == "shell_job" and event.get("ref") == job_id]
            time.sleep(0.1)
        self.assertTrue(rows)
        self.assertEqual(rows[0]["corr"], job_id)


if __name__ == "__main__":
    unittest.main()
