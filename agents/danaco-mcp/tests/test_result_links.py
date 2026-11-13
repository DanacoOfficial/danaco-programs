# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy bloków `resource_link` w wyniku narzędzia (PW-03): odnośniki rdzenia (nadwyżka, `save_to`), `ToolResult.links`, serwery krotkowe,
zmienne `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS` i `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX`, kolejność bloków oraz zasada adresów `danaco://`.

Adresy `danaco://` są emitowane tylko do zasobów zarejestrowanych w procesie (`mcp_resources.is_registered`); moduł zasobów (PW-04)
nie jest częścią tego testu, więc rejestr zastępuje moduł próbny wstawiony do `sys.modules`.
"""
from __future__ import annotations

import os
import re
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import cache
import mcp_core as core
import test_files_mcp as files_tests
import test_mcp_core as fixtures

BIG = "\n".join(f"wiersz {i:04d} " + "x" * 30 for i in range(1, 3001))
OVERFLOW_PATH = re.compile(r"plik=(\S+?)\]")


def served(*prefixes: str):
    """Moduł rejestru zasobów obsługujący adresy z podanymi przedrostkami (zamiast `mcp_resources` z PW-04)."""
    return mock.patch.dict(sys.modules, {"mcp_resources": types.SimpleNamespace(is_registered=lambda uri: uri.startswith(prefixes))})


def links_of(result: dict) -> list[dict]:
    return [block for block in result["content"] if block["type"] == "resource_link"]


def without_paths(text: str) -> str:
    return OVERFLOW_PATH.sub("plik=X]", text)


class LinkCase(files_tests.FilesCase):
    """Serwer plików na rdzeniu z małym sufitem wyniku; pliki próbne w katalogu roboczym."""

    def setUp(self) -> None:
        super().setUp()
        patch = mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS": "500"})
        patch.start()
        self.addCleanup(patch.stop)
        self.big = self.put("big.txt", BIG)


class OverflowLinkTests(LinkCase):
    def test_read_overflow_ends_with_resource_link_after_text(self):
        with served("danaco://overflow/"):
            result = self.result("danaco_read", {"file_path": self.big})
        text = core.strip_mark(result["content"][0]["text"])
        self.assertEqual(result["content"][0]["type"], "text")
        # `danaco_read` ucina wynik sam (wiersz `…[+N L, offset=…]`), a pełną treść zapisuje w pliku podanym w danych (`overflow_file`)
        self.assertRegex(text.split("\n")[-1], r"^…\[\+\d+L, (?:offset=\d+|plik=.+)\]$")
        last = result["content"][-1]
        self.assertEqual(last["type"], "resource_link")
        self.assertTrue(last["uri"].startswith("danaco://overflow/"), last["uri"])
        self.assertEqual(last["name"], Path(result["structuredContent"]["overflow_file"]).name)
        self.assertEqual(last["mimeType"], "text/plain")
        self.assertRegex(last["description"], r"^nadwyżka wyniku \(\d+ wierszy\)$")
        self.assertEqual(list(last), ["type", "uri", "name", "mimeType", "description"])
        self.assertNotIn("links", result["structuredContent"])
        self.assertNotIn("links", str(result["structuredContent"]))

    def test_core_cut_line_with_file_gets_matching_link(self):
        """Ucięcie w rdzeniu (`finalize_text`): wiersz `…[+N L, plik=…]` w tekście i odnośnik do tego samego pliku."""
        server = core.Server("danaco-test-mcp", "9.9", lambda: fixtures.sample_tools(), "Instrukcje próbne.", area="FILES",
                                         emit=self.out.append)
        self.server = server
        with served("danaco://overflow/"):
            result = self.result("danaco_read", {"file_path": "big"})
        text = core.strip_mark(result["content"][0]["text"])
        self.assertRegex(text.split("\n")[-1], r"^…\[\+\d+L, plik=.+\]$")
        last = result["content"][-1]
        self.assertEqual(last["type"], "resource_link")
        self.assertEqual(last["name"], Path(OVERFLOW_PATH.search(text).group(1)).name)
        self.assertEqual(last["uri"], "danaco://overflow/" + last["name"])
        self.assertEqual(last["description"], "nadwyżka wyniku (3001 wierszy)")  # plik zawiera też wiersz oznaczenia

    def test_without_registered_resources_links_are_file_uris(self):
        with mock.patch.dict(sys.modules, {"mcp_resources": types.SimpleNamespace(is_registered=lambda uri: False)}):
            registry_off = links_of(self.result("danaco_read", {"file_path": self.big}))
        absent = links_of(self.result("danaco_read", {"file_path": self.big}))
        for blocks in (registry_off, absent):
            self.assertTrue(blocks)
            self.assertTrue(all(block["uri"].startswith("file:///") for block in blocks))
            self.assertEqual(blocks[-1]["uri"], Path(blocks[-1]["uri"][len("file://"):]).as_uri())

    def test_links_disabled_leave_text_and_blocks_unchanged(self):
        with served("danaco://overflow/"):
            enabled = self.result("danaco_read", {"file_path": self.big})
            with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
                disabled = self.result("danaco_read", {"file_path": self.big})
        self.assertTrue(links_of(enabled))
        self.assertEqual(links_of(disabled), [])
        self.assertEqual([b["type"] for b in disabled["content"]], ["text"])
        self.assertEqual(without_paths(enabled["content"][0]["text"]), without_paths(disabled["content"][0]["text"]))
        self.assertEqual(enabled["content"][0]["text"].count("\n"), disabled["content"][0]["text"].count("\n"))

    def test_error_response_has_no_links(self):
        result = self.result("danaco_read", {"file_path": str(self.work / "missing.txt")})
        self.assertTrue(result["isError"])
        self.assertEqual(links_of(result), [])

    def test_unreadable_values_of_variables_fall_back_to_defaults(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "?", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX": "dużo"}):
            self.assertTrue(links_of(self.result("danaco_read", {"file_path": self.big})))


class SaveToLinkTests(LinkCase):
    def test_relative_save_to_is_session_resource(self):
        self.put("a.txt", "x")
        with served("danaco://session/"):
            result = self.ok("danaco_glob", {"pattern": "*.txt", "path": str(self.work), "save_to": "list.txt"})
        saved = self.root / "out" / files_tests.SESSION / "files" / "list.txt"
        link = links_of(result)[-1]
        self.assertEqual(link["uri"], "danaco://session/files/list.txt")
        self.assertEqual(link["name"], "list.txt")
        self.assertRegex(link["description"], r"^zapis save_to \(\d+ B\)$")
        self.assertTrue(saved.is_file())
        self.assertEqual(result["content"][0]["type"], "text")
        self.assertNotIn("links", result["structuredContent"])

    def test_relative_save_to_without_registry_is_file_uri(self):
        self.put("a.txt", "x")
        result = self.ok("danaco_glob", {"pattern": "*.txt", "path": str(self.work), "save_to": "list.txt"})
        self.assertEqual(links_of(result)[-1]["uri"], (self.root / "out" / files_tests.SESSION / "files" / "list.txt").as_uri())

    def test_absolute_save_to_in_roots_is_file_uri(self):
        self.put("a.txt", "x")
        target = self.root / "abs"
        with served("danaco://session/", "danaco://overflow/"), mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_SAVE_TO_ROOTS": str(target)}):
            result = self.ok("danaco_glob", {"pattern": "*.txt", "path": str(self.work), "save_to": str(target / "list.txt")})
        self.assertEqual(links_of(result)[-1]["uri"], (target / "list.txt").as_uri())

    def test_collision_suffix_is_part_of_the_link(self):
        self.put("a.txt", "x")
        with served("danaco://session/"):
            self.ok("danaco_glob", {"pattern": "*.txt", "path": str(self.work), "save_to": "dup.txt"})
            result = self.ok("danaco_glob", {"pattern": "*.txt", "path": str(self.work), "save_to": "dup.txt"})
        self.assertEqual(links_of(result)[-1]["uri"], "danaco://session/files/dup-2.txt")

    def test_max_one_keeps_core_overflow_link_first(self):
        arguments = {"file_path": self.big, "save_to": "large.txt"}
        with served("danaco://session/", "danaco://overflow/"):
            both = links_of(self.ok("danaco_read", arguments))
            with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX": "1"}):
                one = links_of(self.ok("danaco_read", {**arguments, "save_to": "large2.txt"}))
        self.assertGreaterEqual(len(both), 2)
        self.assertTrue(both[0]["uri"].startswith("danaco://overflow/"))
        self.assertTrue(both[-1]["uri"].startswith("danaco://session/files/large"))
        self.assertEqual(len(one), 1)
        self.assertTrue(one[0]["uri"].startswith("danaco://overflow/"))


class BlockOrderTests(files_tests.FilesCase):
    def test_image_block_precedes_links(self):
        path = self.put("obraz.png", files_tests.png_bytes())
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_FILES_READ_IMAGE_MODE": "block"}), served("danaco://session/"):
            result = self.ok("danaco_read", {"file_path": path, "save_to": ""})
            plain = self.ok("danaco_read", {"file_path": path})
        self.assertEqual([b["type"] for b in plain["content"]], ["text", "image", "resource_link"])  # odnośnik do pliku źródłowego obrazu
        self.assertEqual([b["type"] for b in result["content"]][:2], ["text", "image"])


def tool_set(links: list[dict] | None = None, count: int = 0):
    """Narzędzia próbne: `ToolSpec` z odnośnikami własnymi oraz narzędzia krotkowe (tekst, tekst z danymi)."""

    def spec_handler(arg, ctx):
        result = core.ToolResult(data={"n": 1}, text="treść", blocks=[{"type": "image", "data": "AA==", "mimeType": "image/png"}],
                                 etag=cache.etag("treść") if arg.get("etag") else "")
        for item in links or []:
            result.add_link(item["uri"], item.get("description", ""))
        for number in range(count):
            result.add_link(f"/tmp/result-{number}.json", f"plik {number}")
        if arg.get("fail"):
            raise core.ToolError("not_found", "brak")
        return result

    def pair(arg):
        return "tekst krotki", {"ok": True, "links": [core.link_item("/tmp/krotka.csv", "wyjście zadania")]}

    def plain(arg):
        core.add_call_link("/tmp/zwykly.txt", "plik zwykły")
        return "tekst zwykły"

    def boom(arg):
        core.add_call_link("/tmp/boom.txt", "plik")
        return "błąd narzędzia", {"ok": False, "links": [core.link_item("/tmp/boom.txt", "plik")]}

    def big(arg):
        return core.deliver("\n".join(f"wiersz {i}" for i in range(2000)), "krotka")

    schema = core.schema({"etag": {"type": "boolean", "description": "Etag. Domyślnie nie."}, "fail": {"type": "boolean", "description": "Błąd. Domyślnie nie."}})
    return {
        "danaco_links": core.ToolSpec("danaco_links", spec_handler, "Odnośniki", "Zwraca odnośniki.", schema["properties"], [], {}, {}, "read",
                                    common=["verbosity", "unchanged_since"]),
        "danaco_pair": (pair, "Para", "Para.", core.schema({}), {}, None),
        "danaco_plain": (plain, "Zwykły", "Zwykły.", core.schema({}), {}, None),
        "danaco_boom": (boom, "Błąd", "Błąd.", core.schema({}), {}, None),
        "danaco_big": (big, "Duży", "Duży.", core.schema({}), {}, None),
    }


class LinkServerCase(fixtures.ServerCase):
    links: list[dict] | None = None
    count = 0

    def setUp(self) -> None:
        super().setUp()
        self.server = core.Server("danaco-test-mcp", "9.9", lambda: tool_set(self.links, self.count), "Instrukcje próbne.", area="FILES",
                                  emit=self.out.append)


class ToolLinkTests(LinkServerCase):
    links = [{"uri": "/tmp/jeden.txt", "description": "pierwszy"}, {"uri": "/tmp/jeden.txt", "description": "duplikat"},
             {"uri": "file:///tmp/dwa.json", "description": "drugi " + "d" * 120}]

    def test_tool_links_follow_text_and_image_blocks_without_duplicates(self):
        result = self.result("danaco_links")
        self.assertEqual([b["type"] for b in result["content"]], ["text", "image", "resource_link", "resource_link"])
        first, second = links_of(result)
        self.assertEqual((first["uri"], first["name"], first["mimeType"], first["description"]), ("file:///tmp/jeden.txt", "jeden.txt", "text/plain", "pierwszy"))
        self.assertEqual((second["uri"], second["mimeType"]), ("file:///tmp/dwa.json", "application/json"))
        self.assertEqual(len(second["description"]), core.LINK_DESCRIPTION_MAX)
        self.assertNotIn("links", result["structuredContent"])

    def test_unchanged_response_has_no_links(self):
        first = self.result("danaco_links", {"etag": True})
        tag = first["structuredContent"]["etag"]
        again = self.result("danaco_links", {"etag": True, "unchanged_since": tag, "fail": False})
        self.assertTrue(again["structuredContent"].get("unchanged"))
        self.assertEqual(links_of(again), [])

    def test_failed_call_has_no_links(self):
        self.assertEqual(links_of(self.result("danaco_links", {"fail": True})), [])

    def test_name_and_description_pass_through_mask(self):
        secret = "ghp_" + "a" * 36
        self.links = [{"uri": f"/tmp/{secret}.txt", "description": f"token {secret}"}]
        block = links_of(self.result("danaco_links"))[0]
        self.assertNotIn(secret, block["name"] + block["description"] + block["uri"] * 0)
        self.assertIn("ZAMASKOWANO", block["name"])

    def test_unregistered_danaco_uri_becomes_file_or_is_dropped_with_audit(self):
        self.links = [{"uri": "danaco://task/1"}]
        self.assertEqual(links_of(self.result("danaco_links")), [])
        audit = (self.root / "audit.jsonl").read_text(encoding="utf-8")
        self.assertIn('"event":"resource_link_unregistered"', audit)
        self.assertNotIn("danaco://task/1", audit)
        with served("danaco://task/"):
            self.assertEqual(links_of(self.result("danaco_links"))[0]["uri"], "danaco://task/1")

    def test_relative_and_foreign_scheme_values_are_ignored(self):
        self.links = [{"uri": "wzgledna/sciezka.txt"}, {"uri": "http://example.org/x"}]
        self.assertEqual(links_of(self.result("danaco_links")), [])

    def test_activity_log_does_not_contain_links(self):
        self.result("danaco_links")
        logs = "".join(path.read_text(encoding="utf-8") for path in (self.root / "out").rglob("*.jsonl"))
        self.assertNotIn("resource_link", logs)
        self.assertNotIn("jeden.txt", logs)


class LimitTests(LinkServerCase):
    count = 30

    def test_default_limit_is_twenty(self):
        self.assertEqual(len(links_of(self.result("danaco_links"))), 20)

    def test_limit_variable_and_minimum(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX": "3"}):
            self.assertEqual([b["name"] for b in links_of(self.result("danaco_links"))], ["result-0.json", "result-1.json", "result-2.json"])
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX": "0"}):
            self.assertEqual(len(links_of(self.result("danaco_links"))), 1)


class PairServerTests(LinkServerCase):
    def test_pair_result_links_stay_out_of_structured_data(self):
        result = self.result("danaco_pair")
        self.assertEqual([b["type"] for b in result["content"]], ["text", "resource_link"])
        self.assertEqual(links_of(result)[0]["uri"], "file:///tmp/krotka.csv")
        self.assertEqual(result["structuredContent"], {"ok": True})

    def test_plain_text_result_uses_call_links(self):
        result = self.result("danaco_plain")
        self.assertEqual([b["type"] for b in result["content"]], ["text", "resource_link"])
        self.assertEqual(links_of(result)[0]["description"], "plik zwykły")

    def test_failed_pair_has_no_links_and_none_leak_to_next_call(self):
        self.server.is_error = lambda data: not data.get("ok")
        self.assertEqual(links_of(self.result("danaco_boom")), [])
        self.assertEqual(links_of(self.result("danaco_pair")), links_of(self.result("danaco_pair")))
        self.assertEqual(len(links_of(self.result("danaco_pair"))), 1)

    def test_deliver_overflow_adds_link_to_pair_servers(self):
        with served("danaco://overflow/"):
            result = self.result("danaco_big")
        self.assertEqual(result["content"][0]["type"], "text")
        block = links_of(result)[-1]
        self.assertTrue(block["uri"].startswith("danaco://overflow/krotka-"))
        self.assertRegex(block["description"], r"^nadwyżka wyniku \(2000 wierszy\)$")

    def test_links_disabled_for_pair_servers(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
            self.assertEqual([b["type"] for b in self.result("danaco_pair")["content"]], ["text"])
            self.assertEqual([b["type"] for b in self.result("danaco_big")["content"]], ["text"])


if __name__ == "__main__":
    unittest.main()
