# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy widoku `danaco_agent_result`: powiadomienia postępu w czasie `wait_s` i bloki `resource_link`.

Bez prawdziwego agenta: wpisy rejestru i katalogi agentów powstają w katalogu tymczasowym (jak w `test_agents_watch.py`)."""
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
sys.path[:0] = [str(TESTS.parent), str(TESTS)]

import agent_watch as W  # noqa: E402
import background_agents as A  # noqa: E402
import test_agents_watch as TW  # noqa: E402

PROGRESS_ENV = {"DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_AFTER_MS": "0", "DANACO_CODE_CLI_TOOLS_CORE_PROGRESS_INTERVAL_MS": "100"}


class ResultViewCase(TW.WatchCase):
    def call(self, arguments: dict, token: str | None = None) -> dict:
        params: dict = {"name": "danaco_agent_result", "arguments": arguments}
        if token is not None:
            params["_meta"] = {"progressToken": token}
        return self.request("tools/call", params)

    def progress(self, token: str) -> list[dict]:
        return [m["params"] for m in self.out if m.get("method") == "notifications/progress" and m["params"].get("progressToken") == token]

    def links(self, response: dict) -> list[dict]:
        return [block for block in response["result"]["content"] if block.get("type") == "resource_link"]


class ResultProgressTests(ResultViewCase):
    def test_wait_reports_state_and_last_step_and_stops_with_the_response(self) -> None:
        with mock.patch.dict(os.environ, PROGRESS_ENV):
            self.started(ostatni_krok="czytam pliki")
            self.out.clear()
            response = self.call({"number": 1, "wait_s": 3}, token="tok")
        sent = self.progress("tok")
        self.assertGreaterEqual(len(sent), 1)
        self.assertTrue(all("working" in m["message"] and "czytam pliki" in m["message"] for m in sent))
        self.assertTrue(sent[0]["message"].startswith("agent 1 (ogolny) · working · 00:0"))
        self.assertEqual(sent[0]["total"], 3)
        index = self.out.index(response)
        self.assertEqual([m for m in self.out[index + 1:] if m.get("method") == "notifications/progress"], [])
        self.assertFalse(response["result"]["isError"])

    def test_last_step_is_shortened_to_sixty_characters(self) -> None:
        with mock.patch.dict(os.environ, PROGRESS_ENV):
            self.started(ostatni_krok="k" * 200)
            self.out.clear()
            self.call({"number": 1, "wait_s": 2}, token="tok")
        message = self.progress("tok")[0]["message"]
        self.assertIn("ostatni krok: " + "k" * 59 + "…", message)

    def test_message_reads_registry_no_more_often_than_every_two_seconds(self) -> None:
        self.started(ostatni_krok="pierwszy")
        message = AGENTS_MODULE().result_progress_message(TW.SESSION, 1)
        self.assertIn("pierwszy", message())
        self.set_state(1, "pracuje", ostatni_krok="drugi")
        self.assertIn("pierwszy", message())
        with mock.patch("time.monotonic", return_value=10 ** 9):
            self.assertIn("drugi", message())

    def test_message_falls_back_to_agent_file_without_registry_entry(self) -> None:
        self.started(ostatni_krok="z pliku agenta")
        with mock.patch.object(W, "entry_for", return_value=None):
            text = AGENTS_MODULE().result_progress_message(TW.SESSION, 1)()
        self.assertTrue(text.startswith("agent 1 (ogolny) · working · "))
        self.assertIn("ostatni krok: z pliku agenta", text)

    def test_clock_format(self) -> None:
        clock = AGENTS_MODULE().result_clock
        self.assertEqual([clock("0:07"), clock("12:34"), clock("1:02:03"), clock("-"), clock("")],
                         ["00:00:07", "00:12:34", "01:02:03", "-", "-"])

    def test_zero_wait_sends_no_notifications(self) -> None:
        with mock.patch.dict(os.environ, PROGRESS_ENV):
            self.started(ostatni_krok="czytam pliki")
            self.out.clear()
            self.call({"number": 1}, token="tok")
            self.call({"number": 1, "wait_s": 0}, token="tok")
        self.assertEqual(self.progress("tok"), [])

    def test_wait_without_token_sends_no_notifications(self) -> None:
        with mock.patch.dict(os.environ, PROGRESS_ENV):
            self.started()
            self.out.clear()
            self.call({"number": 1, "wait_s": 2})
        self.assertEqual([m for m in self.out if m.get("method") == "notifications/progress"], [])


class ResultLinksTests(ResultViewCase):
    def test_finished_agent_with_result_file_has_result_and_status_links_and_unchanged_text(self) -> None:
        self.started()
        self.write_result()
        self.set_state(1, "zakonczony", koniec=A.teraz(), tur=2)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
            plain = self.call({"number": 1})
        response = self.call({"number": 1})
        content = response["result"]["content"]
        self.assertEqual(content[0], plain["result"]["content"][0])
        self.assertEqual([b["uri"] for b in self.links(response)], ["danaco://agent/1/result", "danaco://agent/1/status"])
        self.assertEqual(self.links(plain), [])
        self.assertEqual(self.links(response)[0]["description"], "pełny wynik.txt")
        self.assertFalse(response["result"]["isError"])

    def test_result_link_is_present_also_when_result_is_not_truncated(self) -> None:
        self.started()
        self.write_result()
        self.set_state(1, "zakonczony", koniec=A.teraz())
        response = self.call({"number": 1, "full": True})
        self.assertIn("danaco://agent/1/result", [b["uri"] for b in self.links(response)])

    def test_no_result_file_gives_only_status_link(self) -> None:
        self.started()
        response = self.call({"number": 1})
        self.assertEqual([b["uri"] for b in self.links(response)], ["danaco://agent/1/status"])

    def test_error_state_adds_agent_directory_link(self) -> None:
        self.started()
        self.set_state(1, "blad", blad="awaria", koniec=A.teraz())
        response = self.call({"number": 1})
        uris = [b["uri"] for b in self.links(response)]
        self.assertEqual(uris[:1], ["danaco://agent/1/status"])
        self.assertEqual(uris[-1], Path(A.agent_dir(TW.SESSION, 1)).as_uri())
        self.assertEqual(self.links(response)[-1]["description"], "katalog agenta: dzienniki")
        self.assertFalse(response["result"]["isError"])

    def test_unknown_agent_is_an_error_without_blocks_and_notifications(self) -> None:
        with mock.patch.dict(os.environ, PROGRESS_ENV):
            self.out.clear()
            response = self.call({"number": 999, "wait_s": 2}, token="tok")
        self.assertTrue(response["result"]["isError"])
        self.assertEqual(len(response["result"]["content"]), 1)
        self.assertEqual(self.links(response), [])
        self.assertEqual(self.progress("tok"), [])


class SchemaTests(unittest.TestCase):
    def test_tools_list_is_unchanged(self) -> None:
        digest = hashlib.sha256(json.dumps(TW.AGENTS.tools_list(), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(digest, TW.TOOLS_LIST_SHA256)


def AGENTS_MODULE():
    return TW.AGENTS


if __name__ == "__main__":
    unittest.main()
