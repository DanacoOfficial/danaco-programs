"""Kontrola oznaczeń modelu i środowiska: wyniki narzędzi, metadane, pliki wyników, zapis na polecenie, agenci w tle i pliki kodu.

Brzmienia kanoniczne są stałymi `mcp_core.MARK_FULL`, `MARK_SHORT` i `MARK_MODEL`; test nie zapisuje ich osobno poza kontrolą
literalnego brzmienia w pierwszym teście."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import activity
import mcp_core as core
import results_output
from test_mcp_core import BODY, ServerCase

LITERAL_FULL = "Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official"
LITERAL_SHORT = "Danaco Agent [danaco-agent-5-0] · Danaco Code CLI"
LITERAL_MODEL = "Danaco Agent [danaco-agent-5-0]"


class ConstantsTests(unittest.TestCase):
    def test_canonical_wording(self) -> None:
        self.assertEqual((core.MARK_FULL, core.MARK_SHORT, core.MARK_MODEL), (LITERAL_FULL, LITERAL_SHORT, LITERAL_MODEL))
        self.assertEqual(core.DANACO_META, {"model": "danaco-agent-5-0", "agent": "Danaco Agent", "environment": "Danaco Code CLI",
                                            "publisher": "Danaco Official"})

    def test_stamp_text_is_idempotent_and_reversible(self) -> None:
        self.assertEqual(core.stamp_text("x"), LITERAL_SHORT + "\nx")
        self.assertEqual(core.stamp_text("x", "verbose"), LITERAL_FULL + "\nx")
        self.assertEqual(core.stamp_text(core.stamp_text("x")), LITERAL_SHORT + "\nx")
        self.assertEqual(core.strip_mark(core.stamp_text("x", "verbose")), "x")
        self.assertEqual(core.strip_mark("bez oznaczenia"), "bez oznaczenia")


class ResultMarkingTests(ServerCase):
    def first_line(self, result: dict) -> str:
        return str(result["content"][0]["text"]).split("\n")[0]

    def test_every_result_starts_with_the_short_mark(self) -> None:
        cases = [("danaco_read", {"file_path": "/a"}), ("danaco_read", {"file_path": "missing"}), ("danaco_read", {"file_path": "/a", "fields": ["lines"]}),
                 ("danaco_read", {"file_path": "/a", "format": "json"}), ("danaco_read", {"file_path": "/a", "verbosity": "quiet"}),
                 ("danaco_read", {"file_path": "/a", "inne": 1}), ("danaco_echo", {"text": "hej"}), ("danaco_echo", {"inne": 1}), ("danaco_boom", {}),
                 ("danaco_nieznane", {})]
        for name, arguments in cases:
            with self.subTest(name=name, arguments=arguments):
                result = self.result(name, arguments) if name != "danaco_nieznane" else self.call(name, arguments).get("result", {})
                if result:
                    self.assertEqual(self.first_line(result), LITERAL_SHORT)

    def test_verbose_result_starts_with_the_full_mark(self) -> None:
        result = self.result("danaco_read", {"file_path": "/a", "verbosity": "verbose"})
        self.assertEqual(self.first_line(result), LITERAL_FULL)

    def test_truncated_result_keeps_the_mark(self) -> None:
        result = self.result("danaco_read", {"file_path": "big"})
        self.assertEqual(self.first_line(result), LITERAL_SHORT)

    def test_meta_carries_the_danaco_object(self) -> None:
        result = self.result("danaco_read", {"file_path": "/a"})
        self.assertEqual(result["_meta"], {"danaco": core.DANACO_META})
        self.assertEqual(result["structuredContent"]["danaco"], core.DANACO_META)
        self.assertEqual(self.result("danaco_echo", {"text": "x"})["_meta"]["danaco"], core.DANACO_META)

    def test_tools_list_is_not_marked(self) -> None:
        self.out.clear()
        self.server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}, sync=True)
        self.assertNotIn("_meta", self.out[0]["result"])


class ResultFilesTests(ServerCase):
    def session_dir(self) -> Path:
        return self.root / "out" / "sess-test"

    def test_activity_markdown_starts_with_the_full_mark(self) -> None:
        self.result("danaco_read", {"file_path": "/a"})
        rows = (self.session_dir() / "activity.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0], LITERAL_FULL)
        self.assertEqual(sum(1 for row in rows if row == LITERAL_FULL), 1)

    def test_structured_records_carry_the_danaco_object(self) -> None:
        self.result("danaco_read", {"file_path": "/a"})
        records = [json.loads(line) for line in (self.session_dir() / activity.STRUCTURED_FILE).read_text(encoding="utf-8").splitlines()]
        self.assertTrue(records)
        self.assertTrue(all(record["danaco"] == core.DANACO_META for record in records))

    def test_saved_result_file_starts_with_the_full_mark(self) -> None:
        saved = results_output.save_text(BODY, "r/x.txt", "sess-test", "danaco_read")["saved_to"]
        text = Path(saved).read_text(encoding="utf-8")
        self.assertEqual(text.split("\n")[0], LITERAL_FULL)
        self.assertEqual(text.count(LITERAL_FULL), 1)
        again = results_output.save_text(text, "r/y.txt", "sess-test", "danaco_read")["saved_to"]
        self.assertEqual(Path(again).read_text(encoding="utf-8").count(LITERAL_FULL), 1)


if __name__ == "__main__":
    unittest.main()
