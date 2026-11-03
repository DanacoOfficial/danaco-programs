# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy drobnych ustaleń przeglądu kodu: typy pól wyszukiwania, limit rozwinięć klamer, `stat` dowiązań, wynik wsadu bez sukcesu,
kontrola pliku po otwarciu, lista zapasowa bez `secrets_guard`, numery przypisów i wybór bloków w renderze strony."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import files_ops as ops
import files_search as search
import mcp_guard
import test_files_mcp as base
import test_mcp_guard_policy as policy
import web_http
import web_render


class FieldTypeTests(base.FilesCase):
    def test_non_string_values_are_argument_errors_not_internal_errors(self):
        self.put("a.txt", "needle\n")
        cases = [("danaco_glob", {"pattern": "*", "path": 5}), ("danaco_glob", {"pattern": "*", "path": str(self.work), "name_regex": 7}),
                 ("danaco_glob", {"pattern": "*", "path": str(self.work), "min_size": 5}), ("danaco_grep", {"pattern": "x", "path": 5}),
                 ("danaco_grep", {"pattern": "x", "path": str(self.work), "glob": 3}), ("danaco_grep", {"pattern": "x", "path": str(self.work), "type": 3}),
                 ("danaco_grep", {"pattern": 5, "path": str(self.work)})]
        for name, arguments in cases:
            with self.subTest(tool=name, arguments=arguments):
                result = self.result(name, arguments)
                self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")


class BraceLimitTests(base.FilesCase):
    def test_expansion_is_limited_before_it_grows_exponentially(self):
        self.assertEqual(search.expand_braces("a.{py,js}"), ["a.py", "a.js"])
        self.assertEqual(len(search.expand_braces("{a,b}" * 9)), 512)
        with self.assertRaises(ValueError):
            search.expand_braces("{a,b}" * 16)

    def test_glob_reports_the_limit_as_an_argument_error(self):
        result = self.result("danaco_glob", {"pattern": "{a,b}" * 16, "path": str(self.work)})
        self.assertEqual(result["structuredContent"]["error"]["code"], "invalid_argument")
        self.assertIn("1000 alternatyw", result["content"][0]["text"])


class StatSymlinkTests(base.FilesCase):
    def test_symlink_is_reported_as_a_link_with_its_target(self):
        target = self.put("target.txt", "x\n")
        link = self.work / "link.txt"
        link.symlink_to(target)
        row = self.body("danaco_stat", {"paths": [str(link)], "columns": ["type", "symlink"]}).split("\t")
        self.assertEqual(row[1:], ["l", target])
        plain = self.body("danaco_stat", {"paths": [target], "columns": ["type", "symlink"]}).split("\t")
        self.assertEqual(plain[1], "f")

    def test_link_to_a_protected_target_is_still_refused(self):
        secret = self.put(".sekrety/key.txt", base.SECRET)
        link = self.work / "innocent.txt"
        link.symlink_to(secret)
        result = self.result("danaco_stat", {"paths": [str(link)]})
        self.assertEqual(result["structuredContent"]["error"]["code"], "protected_path")


class BatchResultTests(base.FilesCase):
    def test_batch_without_any_readable_file_is_an_error_result(self):
        result = self.result("danaco_read", {"paths": [str(self.work / "missing-one.txt"), str(self.work / "missing-two.txt")]})
        self.assertTrue(result["isError"])
        self.assertFalse(result["structuredContent"]["ok"])
        mixed = self.result("danaco_read", {"paths": [self.put("a.txt", "x\n"), str(self.work / "missing-one.txt")]})
        self.assertFalse(mixed["isError"])


class OpenedFileVerificationTests(base.FilesCase):
    def test_file_swapped_for_a_protected_target_after_the_check_is_refused(self):
        secret = self.put(".sekrety/key.txt", base.SECRET)
        public = self.put("public.txt", "jawny\n")
        real_open = os.open

        def swap(path, flags, *args, **kwargs):
            return real_open(secret if path == public else path, flags, *args, **kwargs)

        with mock.patch.object(ops.os, "open", swap):
            result = self.result("danaco_read", {"file_path": public})
        self.assertEqual(result["structuredContent"]["error"]["code"], "protected_path")
        self.assertNotIn(base.SECRET, str(result))

    def test_descriptor_is_closed_when_verification_refuses(self):
        path = self.put("a.txt", "x\n")
        before = len(os.listdir("/proc/self/fd"))

        def refuse(_actual: str) -> None:
            raise mcp_guard.PolicyDenied()

        with self.assertRaises(mcp_guard.PolicyDenied):
            ops.open_regular(path, refuse)
        self.assertEqual(len(os.listdir("/proc/self/fd")), before)

    def test_verification_receives_the_real_path_of_the_opened_file(self):
        path = self.put("a.txt", "x\n")
        seen: list[str] = []
        with ops.open_regular(path, seen.append):
            pass
        self.assertEqual(seen, [os.path.realpath(path)])

    def test_final_symlink_component_is_not_followed(self):
        target = self.put("a.txt", "x\n")
        link = self.work / "l"
        link.symlink_to(target)
        with self.assertRaises(OSError):
            ops.open_regular(str(link))


class FallbackListTests(policy.PolicyCase):
    PROTECTED = ("/srv/a/.env", "/srv/a/.env.local", "/srv/a/.env.production", "/srv/a/nexus.env", "/etc/shadow", "/etc/shadow-", "/etc/gshadow",
                 "/root", "/root/notes.txt")
    OPEN = ("/srv/a/.env.example", "/srv/a/.env.sample", "/srv/a/env.txt", "/srv/a/environment", "/rootless/x", "/etc/hostname")

    def test_without_secrets_guard_environment_files_and_system_secrets_are_protected(self):
        with policy.guard_state(None, "test"):
            for path in self.PROTECTED:
                with self.subTest(path=path):
                    self.assertTrue(mcp_guard.is_protected(path))
            for path in self.OPEN:
                with self.subTest(path=path):
                    self.assertFalse(mcp_guard.is_protected(path))

    def test_with_secrets_guard_loaded_the_fallback_names_are_left_to_it(self):
        with policy.guard_state(policy.fake_guard()):
            self.assertFalse(mcp_guard.is_protected("/srv/a/.env"))


class RenderComplexityTests(unittest.TestCase):
    def test_repeated_links_reuse_their_footnote_number(self):
        html = (b"<html><body><p>Zobacz <a href='/a'>A</a>, <a href='/b'>B</a> oraz ponownie <a href='/a'>A2</a> i <ul><li><a href='/c'>C</a>"
                b"</li><li><a href='/b'>B2</a></li></ul></p></body></html>")
        response = web_http.Response(200, "OK", "http://x.test/", {"content-type": "text/html; charset=utf-8"}, [], html)
        text = web_render.render_response(response, web_render.RenderOptions(links="list", main_only=False)).text
        for expected in ("A[1]", "B[2]", "A2[1]", "C[3]", "B2[2]"):
            self.assertIn(expected, text)
        notes = [line for line in text.split("\n") if line.startswith("[")]
        self.assertEqual(notes, ["[1] http://x.test/a", "[2] http://x.test/b", "[3] http://x.test/c"])

    def test_matching_blocks_keep_order_without_duplicates(self):
        blocks = [web_render.Block(0, text) for text in ("a", "needle one", "b", "c", "needle two", "d")]
        kept, hits = web_render.pick_matches(blocks, "needle", 1)[:2]
        self.assertEqual(hits, 2)
        self.assertEqual([block.text for block in kept if block.text != "…"], ["a", "needle one", "b", "c", "needle two", "d"])


if __name__ == "__main__":
    unittest.main()
