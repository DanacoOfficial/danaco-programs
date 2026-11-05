# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy narzędzia `danaco_agent_stop`: odnośniki `resource_link` do stanu i wyniku częściowego oraz jedno powiadomienie na zmianę stanu.

Bez prawdziwego agenta: rejestr w katalogu tymczasowym (wspólny układ z `test_agents_watch.py`), a zapis stanu `stopped` symuluje
runner (funkcja `stop_runner_writes`). Proces runnera jest mockiem, więc nic nie jest zabijane."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(TESTS)]

import test_agents_watch as T  # noqa: E402

A, W, AGENTS = T.A, T.W, T.AGENTS


class StopViewCase(T.WatchCase):
    def stop_runner_writes(self, notify: str | None = None):
        """Mock `process_alive`: pierwsze sprawdzenie w pętli oczekiwania zapisuje stan `zatrzymany` (jak runner po znaczniku) i zwraca fałsz."""
        done = []
        directory = A.agent_dir(T.SESSION, 1)
        baseline = set(os.listdir(directory))

        def alive(pid) -> bool:
            if not done and set(os.listdir(directory)) - baseline:  # nowy plik w katalogu agenta = znacznik zatrzymania zapisany, runner reaguje
                done.append(True)
                self.set_state(1, "zatrzymany", koniec=A.teraz(), **({"notify": notify} if notify else {}))
            return not done  # proces żyje do chwili, gdy runner zapisze stan końcowy
        return mock.patch.object(A, "process_alive", alive)

    def call_stop(self, arguments: dict) -> dict:
        return self.request("tools/call", {"name": AGENTS.TOOL_NAMES["stop"], "arguments": arguments})["result"]

    def stop_logs(self) -> list[str]:
        return [log["data"] for log in self.logs() if "zatrzymany" in log["data"]]


class StopLinksTests(StopViewCase):
    def test_stop_returns_status_link_after_unchanged_text(self) -> None:
        self.started()
        with self.stop_runner_writes():
            result = self.call_stop({"number": 1})
        self.assertFalse(result["isError"])
        blocks = result["content"]
        self.assertEqual([b["type"] for b in blocks], ["text", "resource_link"])
        self.assertEqual(blocks[1]["uri"], "danaco://agent/1/status")
        self.assertIn(A.agent_description(A.load(T.SESSION, 1), False).splitlines()[0], blocks[0]["text"])
        self.assertIn(A.STATE_LABELS["zatrzymany"], blocks[0]["text"])

    def test_stop_adds_result_link_when_partial_result_exists(self) -> None:
        self.started()
        self.write_result()
        with self.stop_runner_writes():
            result = self.call_stop({"number": 1})
        blocks = result["content"]
        self.assertEqual([b["type"] for b in blocks], ["text", "resource_link", "resource_link"])
        self.assertEqual([b["uri"] for b in blocks[1:]], ["danaco://agent/1/status", "danaco://agent/1/result"])
        self.assertEqual(blocks[2]["mimeType"], "text/plain")

    def test_repeated_stop_returns_same_text_and_links(self) -> None:
        self.started()
        with self.stop_runner_writes():
            first = self.call_stop({"number": 1})
        with mock.patch.object(A, "process_alive", lambda pid: False):  # runner już nie działa; bez sygnału do procesu testu
            second = self.call_stop({"number": 1})
        self.assertEqual(first["content"][0]["text"], second["content"][0]["text"])
        self.assertEqual([b["uri"] for b in second["content"][1:]], ["danaco://agent/1/status"])

    def test_unknown_number_is_not_found_without_blocks(self) -> None:
        result = self.call_stop({"number": 999})
        self.assertTrue(result["isError"])
        self.assertEqual([b["type"] for b in result["content"]], ["text"])
        self.assertIn("#999 nie istnieje", result["content"][0]["text"])


class StopNotificationTests(StopViewCase):
    def test_exactly_one_stopped_log_with_notify_finish(self) -> None:
        W.INTERVAL_S = 0.05
        self.request("resources/subscribe", {"uri": "danaco://agent/1/status"})
        self.started(notify="finish")
        self.assertTrue(self.wait(lambda: self.updates().count("danaco://agent/1/status") >= 1))
        before = self.updates().count("danaco://agent/1/status")
        with self.stop_runner_writes(notify="finish"):
            self.call_stop({"number": 1})
        self.assertTrue(self.wait(lambda: self.stop_logs(), 3.0))
        self.wait(lambda: False, 0.5)
        self.assertEqual(self.stop_logs(), ["agent 1 zatrzymany"])
        self.assertEqual(self.updates().count("danaco://agent/1/status"), before + 1)  # jedna zmiana stanu = jedno powiadomienie

    def test_no_stopped_log_with_notify_error(self) -> None:
        self.started(notify="error")
        with self.stop_runner_writes(notify="error"):
            self.call_stop({"number": 1})
        self.wait(lambda: False, 0.8)
        self.assertEqual(self.stop_logs(), [])


class StopContractTests(unittest.TestCase):
    def test_tools_list_unchanged(self) -> None:
        digest = hashlib.sha256(json.dumps(AGENTS.tools_list(), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(digest, T.TOOLS_LIST_SHA256)


if __name__ == "__main__":
    unittest.main()
