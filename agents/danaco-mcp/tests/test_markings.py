# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Kontrola oznaczeń modelu i środowiska: wyniki narzędzi, metadane, pliki wyników, zapis na polecenie, agenci w tle i pliki kodu.

Brzmienia kanoniczne są stałymi `mcp_core.MARK_FULL`, `MARK_SHORT` i `MARK_MODEL`; test nie zapisuje ich osobno poza kontrolą
literalnego brzmienia w pierwszym teście."""
from __future__ import annotations

import base64
import json
import sys
import unittest
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import activity
import mcp_core as core
import mcp_environment
import results_output
from test_files_write_tools import Base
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


class WrittenFileMarkingTests(Base):
    """Pliki zapisywane na polecenie: komentarz w formatach z komentarzem, `_danaco` w JSON-obiekcie, plik obok w pozostałych."""

    def write(self, name: str, content: str, **extra) -> Path:
        path = self.root / name
        result = self.call("danaco_write", {"file_path": str(path), "content": content, "mode": "create", **extra})
        self.assertFalse(result["isError"], self.text(result))
        return path

    def test_comment_formats_get_one_header_line(self) -> None:
        cases = {
            "a.py": ("#!/usr/bin/env python3\n\"\"\"Doc.\"\"\"\nx = 1\n", 1, f"# {LITERAL_FULL}"),
            "b.sh": ("#!/bin/sh\necho x\n", 1, f"# {LITERAL_FULL}"),
            "c.md": ("---\ntytul: x\n---\n# Tytuł\n", 3, f"<!-- {LITERAL_FULL} -->"),
            "d.html": ("<!DOCTYPE html>\n<p>x</p>\n", 1, f"<!-- {LITERAL_FULL} -->"),
            "e.xml": ("<?xml version=\"1.0\"?>\n<a/>\n", 1, f"<!-- {LITERAL_FULL} -->"),
            "f.js": ("let a = 1;\n", 0, f"// {LITERAL_FULL}"),
            "g.css": ("a { color: red; }\n", 0, f"/* {LITERAL_FULL} */"),
            "h.sql": ("select 1;\n", 0, f"-- {LITERAL_FULL}"),
            "i.php": ("<?php\necho 1;\n", 1, f"// {LITERAL_FULL}"),
            "j.toml": ("a = 1\n", 0, f"# {LITERAL_FULL}"),
        }
        for name, (content, index, expected) in cases.items():
            with self.subTest(name=name):
                lines = self.write(name, content).read_text(encoding="utf-8").split("\n")
                self.assertEqual(lines[index], expected)
                self.assertEqual(sum(LITERAL_FULL in line for line in lines), 1)

    def test_second_write_does_not_duplicate_the_header(self) -> None:
        path = self.write("a.py", "x = 1\n")
        first = path.read_text(encoding="utf-8")
        self.mark_read(str(path))
        result = self.call("danaco_write", {"file_path": str(path), "content": first, "mode": "overwrite"})
        self.assertFalse(result["isError"], self.text(result))
        self.assertEqual(path.read_text(encoding="utf-8"), first)
        self.assertEqual(first.count(LITERAL_FULL), 1)

    def test_json_object_gets_the_danaco_field_and_nothing_else_changes(self) -> None:
        for content in ('{\n  "a": 1,\n  "b": [1, 2]\n}\n', '{"a": 1}', "{}"):
            with self.subTest(content=content):
                path = self.write(f"o{len(content)}.json", content)
                parsed = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(next(iter(parsed)), "_danaco")
                self.assertEqual(parsed["_danaco"], core.DANACO_META)
                self.assertEqual({k: v for k, v in parsed.items() if k != "_danaco"}, json.loads(content))
                self.assertFalse(Path(str(path) + ".danaco.txt").exists())

    def test_json_object_already_marked_is_unchanged(self) -> None:
        content = json.dumps({"_danaco": core.DANACO_META, "a": 1})
        path = self.write("m.json", content)
        self.assertEqual(path.read_text(encoding="utf-8"), content)

    def test_other_formats_get_the_sidecar_file(self) -> None:
        for name, content in (("t.json", "[1, 2]"), ("u.json", "3"), ("w.csv", "a,b\n1,2\n"), ("x.tsv", "a\tb\n")):
            with self.subTest(name=name):
                path = self.write(name, content)
                self.assertEqual(path.read_text(encoding="utf-8"), content)
                self.assertEqual(Path(str(path) + ".danaco.txt").read_text(encoding="utf-8"), LITERAL_FULL + "\n")

    def test_binary_gets_the_sidecar_and_plain_text_stays_unchanged(self) -> None:
        path = self.root / "b.bin"
        result = self.call("danaco_write", {"file_path": str(path), "content": base64.b64encode(b"\x00\x01\x02png").decode(),
                                            "encoding": "base64", "mode": "create"})
        self.assertFalse(result["isError"], self.text(result))
        self.assertEqual(path.read_bytes(), b"\x00\x01\x02png")
        self.assertEqual(Path(str(path) + ".danaco.txt").read_text(encoding="utf-8"), LITERAL_FULL + "\n")
        self.assertEqual(self.write("plain.txt", "zwykły tekst\n").read_text(encoding="utf-8"), "zwykły tekst\n")
        self.assertFalse((self.root / "plain.txt.danaco.txt").exists())

    def test_edit_marks_a_changed_file_once(self) -> None:
        path = self.make("e.py", "x = 1\n")
        for new in ("x = 2", "x = 3"):
            old = "x = 1" if new == "x = 2" else "x = 2"
            result = self.call("danaco_edit", {"file_path": path, "old_string": old, "new_string": new})
            self.assertFalse(result["isError"], self.text(result))
            self.mark_read(path)
        text = Path(path).read_text(encoding="utf-8")
        self.assertEqual(text, f"# {LITERAL_FULL}\nx = 3\n")

    def test_notebook_gets_the_danaco_metadata(self) -> None:
        path = self.notebook_file()
        result = self.call("danaco_notebook_edit", {"file_path": path, "action": "replace", "index": 2, "source": "z = 3"})
        self.assertFalse(result["isError"], self.text(result))
        self.assertEqual(json.loads(Path(path).read_text(encoding="utf-8"))["metadata"]["danaco"], core.DANACO_META)


class CodeFileMarkTests(unittest.TestCase):
    """Każdy plik kodu narzędzi MCP, skryptów hooków trybów pracy i plików guard dotkniętych przez kandydata ma oznaczenie PEŁNE
    w pierwszych trzech wierszach (po shebangu); dowiązania symboliczne są sprawdzane przez plik docelowy."""

    REPOSITORY = Path(mcp_environment.config_root())  # repozytorium konfiguracji (hooki i guardy), poza katalogiem narzędzi
    GUARDS = ("config_guard.py", "disk_guard.py", "guard.py", "secrets_guard.py")

    def code_files(self) -> list[Path]:
        files = [p for p in MCP.rglob("*") if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts
                 and (p.suffix in (".py", ".sh") or p.name == "danaco-mcp-deploy")]
        scripts = self.REPOSITORY / "danaco-server-config" / "hooks" / "work-mode" / "scripts"
        files += [p for p in scripts.glob("*.py") if not p.is_symlink()]
        files += [self.REPOSITORY / "danaco-server-config" / "guards" / name for name in self.GUARDS]
        return sorted(files)

    def test_every_code_file_has_the_full_mark_in_the_first_three_lines(self) -> None:
        files = self.code_files()
        self.assertGreater(len(files), 100)
        missing = [str(p) for p in files
                   if LITERAL_FULL not in "\n".join(p.read_text(encoding="utf-8").splitlines()[:3])]
        self.assertEqual(missing, [])

    def test_the_mark_comes_right_after_the_shebang_and_is_present_once(self) -> None:
        for path in self.code_files():
            with self.subTest(path=path.name):
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines[1 if lines[0].startswith("#!") else 0], f"# {LITERAL_FULL}")
                self.assertEqual(sum(line == f"# {LITERAL_FULL}" for line in lines), 1)


class DocMarkTests(unittest.TestCase):
    """Każdy dokument `.md` narzędzi MCP niesie oznaczenie PEŁNE w polu identyfikacji `Zapisał` (kontrola W-18 zakresu kandydata)."""

    def doc_files(self) -> list[Path]:
        # CHANGELOG.md jest generowany co godzinę przez `danaco-changelog --write` (poza git) i nie podlega znakowi.
        return sorted(p for p in MCP.rglob("*.md") if p.is_file() and p.name != "CHANGELOG.md" and "mutants" not in p.parts and "__pycache__" not in p.parts)

    def test_every_tool_document_carries_the_full_mark(self) -> None:
        files = self.doc_files()
        self.assertGreaterEqual(len(files), 3)
        missing = [str(p.relative_to(MCP)) for p in files if LITERAL_FULL not in p.read_text(encoding="utf-8")]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
