# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy narzędzia `danaco_agent_list` (serwer `danaco-agents-mcp`): enum `state`, pole `wait_s`, odnośniki do stanu agentów.

Bez prawdziwego agenta: wpisy rejestru i katalogi agentów powstają w katalogu tymczasowym (harness `WatchCase` z `test_agents_watch.py`), a zmianę
stanu agenta symuluje zapis wpisu (`set_state`) z osobnego wątku."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(TESTS))

import test_agents_watch as base  # noqa: E402

A = base.A
AGENTS = base.AGENTS
TOOL = "danaco_agent_list"
STATE_VALUES = ["all", "working", "finished", "failed", "stopped", "error", "starting", "ready"]


class ListCase(base.WatchCase):
    def call(self, arguments: dict | None = None, token: str | None = None) -> dict:
        params: dict = {"name": TOOL, "arguments": arguments or {}}
        if token is not None:
            params["_meta"] = {"progressToken": token}
        return self.request("tools/call", params)["result"]

    def text_of(self, result: dict) -> str:
        return base.core.strip_mark(result["content"][0]["text"])

    def progress(self) -> list[dict]:
        return [m["params"] for m in self.out if m.get("method") == "notifications/progress"]


class SchemaTests(ListCase):
    def tool(self) -> dict:
        return next(t for t in AGENTS.tools_list() if t["name"] == TOOL)

    def test_state_enum_has_eight_values_and_wait_s_is_bounded(self) -> None:
        properties = self.tool()["inputSchema"]["properties"]
        self.assertEqual(properties["state"]["enum"], STATE_VALUES)
        self.assertEqual({k: properties["wait_s"][k] for k in ("type", "minimum", "maximum", "default")},
                         {"type": "integer", "minimum": 0, "maximum": 3, "default": 0})
        self.assertTrue(properties["wait_s"]["description"].endswith("Domyślnie 0."))
        self.assertFalse(self.tool()["inputSchema"]["additionalProperties"])

    def test_tools_list_matches_the_snapshot(self) -> None:
        """`tools/list` z polem `wait_s` jest tożsame ze zrzutem `tools_list.txt` serwera (jedno źródło dla testów serwera agentów)."""
        listing = copy.deepcopy(AGENTS.tools_list())
        digest = hashlib.sha256(json.dumps(listing, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(digest, base.TOOLS_LIST_SHA256)


class StateFilterTests(ListCase):
    def test_error_and_failed_give_the_same_list(self) -> None:
        self.start_agent()
        self.set_state(1, "blad")
        failed, error = self.text_of(self.call({"state": "failed"})), self.text_of(self.call({"state": "error"}))
        self.assertIn("#1 error", failed)
        self.assertEqual(failed.replace("filtr failed", "filtr error"), error)
        self.assertIn("filtr failed", failed)
        self.assertIn("filtr error", error)
        self.assertIn("brak", self.text_of(self.call({"state": "working"})))

    def test_starting_and_ready_filters(self) -> None:
        self.start_agent()
        self.assertIn("#1 starting", self.text_of(self.call({"state": "starting"})))
        self.set_state(1, "gotowy")
        self.assertIn("#1 ready", self.text_of(self.call({"state": "ready"})))
        self.assertIn("#1 ready", self.text_of(self.call({"state": "finished"})))


class WaitTests(ListCase):
    def test_state_change_returns_list_after_change_with_progress(self) -> None:
        self.start_agent()
        self.set_state(1, "pracuje")
        timer = threading.Timer(1.0, self.set_state, args=(1, "zakonczony"))
        with mock.patch.dict(base.os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS": "0", "DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS": "100"}):
            timer.start()
            begin = time.monotonic()
            result = self.call({"wait_s": 5}, token="wait-1")
            elapsed = time.monotonic() - begin
        timer.join()
        self.assertLess(elapsed, 3.0)
        self.assertFalse(result["isError"])
        self.assertIn("#1 finished", self.text_of(result))
        notes = self.progress()
        self.assertGreaterEqual(len(notes), 1)
        self.assertEqual({n["progressToken"] for n in notes}, {"wait-1"})
        self.assertTrue(all(n["message"].startswith("czekam na zmianę stanu · 1 pracuje · 0:00:") for n in notes))
        self.assertEqual({n["total"] for n in notes if "total" in n}, {3})  # wait_s 5 skracane do 3 (reguła 3 s)

    def test_change_text_has_no_extra_line(self) -> None:
        self.start_agent()
        self.set_state(1, "pracuje")
        timer = threading.Timer(0.5, self.set_state, args=(1, "zakonczony"))
        timer.start()
        waited = self.text_of(self.call({"wait_s": 5}))
        timer.join()
        with mock.patch.object(A, "duration", lambda data: "0:00"):
            self.assertEqual(self.text_of(self.call({"wait_s": 0})).split("\n")[0], waited.split("\n")[0])
        self.assertEqual(len(waited.split("\n")), 2)
        self.assertTrue(waited.startswith("Agenci tej sesji (1, filtr all)"))

    def test_no_change_returns_after_limit_with_text_of_zero_wait(self) -> None:
        self.start_agent()
        self.set_state(1, "pracuje")
        with mock.patch.object(A, "duration", lambda data: "0:00"):
            begin = time.monotonic()
            waited = self.call({"wait_s": 2})
            elapsed = time.monotonic() - begin
            immediate = self.call({"wait_s": 0})
        self.assertGreaterEqual(elapsed, 1.9)
        self.assertLess(elapsed, 3.5)
        self.assertEqual(self.text_of(waited), self.text_of(immediate))

    def test_no_agents_returns_immediately(self) -> None:
        begin = time.monotonic()
        waited = self.call({"wait_s": 5})
        self.assertLess(time.monotonic() - begin, 0.5)
        self.assertEqual(self.text_of(waited), self.text_of(self.call({})))
        self.assertTrue(self.text_of(waited).startswith("Agenci tej sesji: brak."))

    def test_new_agent_counts_as_change(self) -> None:
        self.start_agent()
        self.set_state(1, "pracuje")
        timer = threading.Timer(0.5, self.start_agent)
        timer.start()
        begin = time.monotonic()
        text = self.text_of(self.call({"wait_s": 5}))
        timer.join()
        self.assertLess(time.monotonic() - begin, 3.0)
        self.assertIn("#2 ", text)

    def test_wait_above_limit_is_argument_error(self) -> None:
        result = self.call({"wait_s": 601})
        self.assertTrue(result["isError"])
        self.assertTrue(self.text_of(result).startswith("Błąd argumentów"))
        self.assertTrue(self.text_of(self.call({"wait_s": -1})).startswith("Błąd argumentów"))


class LinkTests(ListCase):
    def test_links_to_list_and_status_of_each_agent(self) -> None:
        self.start_agent()
        self.start_agent()
        result = self.call()
        links = [b for b in result["content"] if b["type"] == "resource_link"]
        self.assertEqual([b["uri"] for b in links], ["danaco://agents", "danaco://agent/1/status", "danaco://agent/2/status"])
        self.assertEqual(result["content"][0]["type"], "text")
        self.assertEqual([b["type"] for b in result["content"]], ["text", "resource_link", "resource_link", "resource_link"])

    def test_links_follow_state_filter(self) -> None:
        self.start_agent()
        self.start_agent()
        self.set_state(2, "zatrzymany")
        links = [b["uri"] for b in self.call({"state": "stopped"})["content"] if b["type"] == "resource_link"]
        self.assertEqual(links, ["danaco://agents", "danaco://agent/2/status"])

    def test_result_links_disabled_gives_no_blocks(self) -> None:
        self.start_agent()
        with mock.patch.dict(base.os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
            result = self.call()
        self.assertEqual([b["type"] for b in result["content"]], ["text"])

    def test_error_result_has_no_links(self) -> None:
        self.start_agent()
        self.assertEqual([b["type"] for b in self.call({"state": "nieznany"})["content"]], ["text"])


if __name__ == "__main__":
    unittest.main()
