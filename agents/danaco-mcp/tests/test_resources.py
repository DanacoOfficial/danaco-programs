# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zasoby MCP (PW-04): moduł `mcp_resources` w procesie testu oraz serwery z `servers.tsv` po stdio (zdolność `resources`, `resources/*`,
zasób nadwyżki, zasoby sesji, subskrypcje, obserwator mtime, zmienne `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES` i `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES`)."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(MCP))

import mcp_core as core  # noqa: E402
import mcp_resources  # noqa: E402
import module_servers  # noqa: E402
import result_snapshot  # noqa: E402
import test_mcp_core as fixtures  # noqa: E402

SESSION = "sess-resources"
FIXTURE_ENV = next(result_snapshot.FIXTURES.glob("*.env"))                        # istniejący plik z poświadczeniem (fixtures z kroku A)
FIXTURE_TREE = next(path for path in result_snapshot.FIXTURES.iterdir() if path.is_dir())  # istniejące drzewo plików fixtures
FILES, SHELL = "danaco-files-mcp.py", "danaco-shell-mcp.py"
CAPABILITY = {"subscribe": True, "listChanged": True}
BIG = "\n".join(f"wiersz {i:04d} " + "x" * 30 for i in range(1, 3001))


def server_files() -> list[str]:
    """Moduły serwerów tego katalogu; od 8.11.2026 `servers.tsv` rejestruje jeden serwer `Danaco` (`tools/list` z `listChanged: true`),
    więc testowane są moduły (`module_servers.MODULE_SERVERS`), a wpis `servers.tsv` sprawdza `test_tool_contract`."""
    return module_servers.module_files()


class Stdio:
    """Serwer MCP w osobnym procesie (jak w README, rozdział „Eksploatacja i utrzymanie”); odpowiedzi wg `id`, powiadomienia na liście `notes` z czasem odbioru."""

    environments: dict[str, dict[str, str]] = {}   # `server_environment` tworzy katalog wzorcowy bez `exist_ok`: raz na katalog tymczasowy

    def __init__(self, file: str, tmp: str, extra: dict[str, str] | None = None) -> None:
        if tmp not in self.environments:
            self.environments[tmp] = result_snapshot.server_environment(tmp, False)
        env = dict(self.environments[tmp])
        env.update({"CLAUDE_CODE_SESSION_ID": SESSION, **(extra or {})})
        self.tmp = tmp
        self.process = subprocess.Popen(["env", "-i", *[f"{key}={value}" for key, value in env.items()], "/usr/bin/python3", "-I", str(MCP / file)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", cwd=tmp)
        self.replies: dict[int, dict] = {}
        self.notes: list[tuple[float, dict]] = []
        self.lock = threading.Lock()
        self.next_id = 0
        threading.Thread(target=self._read, daemon=True).start()
        self.init = self.request("initialize", {"protocolVersion": "2025-06-18"})

    def _read(self) -> None:
        for line in self.process.stdout:
            message = json.loads(line)
            with self.lock:
                if "id" in message:
                    self.replies[message["id"]] = message
                else:
                    self.notes.append((time.monotonic(), message))

    def request(self, method: str, params: dict | None = None, timeout: float = 30.0) -> dict:
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method, **({"params": params} if params is not None else {})}
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.lock:
                if self.next_id in self.replies:
                    return self.replies[self.next_id]
            time.sleep(0.01)
        raise AssertionError(f"Brak odpowiedzi na {method}.")

    def call(self, name: str, arguments: dict) -> dict:
        return self.request("tools/call", {"name": name, "arguments": arguments})["result"]

    def updates(self, uri: str | None = None) -> list[dict]:
        with self.lock:
            found = [message for _stamp, message in self.notes if message.get("method") == "notifications/resources/updated"]
        return [m for m in found if uri is None or m["params"]["uri"] == uri]

    def wait_update(self, uri: str, timeout: float, after: int = 0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if len(self.updates(uri)) > after:
                return True
            time.sleep(0.05)
        return False

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.process.kill()


class StdioCase(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory(prefix="resources-test-")
        self.addCleanup(self.dir.cleanup)
        self.tmp = os.path.realpath(self.dir.name)
        self.opened: list[Stdio] = []
        self.addCleanup(lambda: [server.close() for server in self.opened])

    def start(self, file: str = FILES, **extra: str) -> Stdio:
        server = Stdio(file, self.tmp, extra)
        self.opened.append(server)
        return server

    @property
    def overflow_dir(self) -> Path:
        return Path(self.tmp) / core.DEFAULT_OVERFLOW_DIR

    @property
    def session_dir(self) -> Path:
        return Path(self.tmp) / "activity" / SESSION

    def put_overflow(self, name: str, text: str) -> Path:
        self.overflow_dir.mkdir(parents=True, exist_ok=True)
        path = self.overflow_dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def forced_overflow(self, server: Stdio) -> tuple[dict, Path]:
        """Wywołanie `danaco_read` dużego pliku przy sufitcie 500 znaków; wynik i plik nadwyżki wskazany w ostatnim odnośniku."""
        big = Path(self.tmp) / "large.txt"
        big.write_text(BIG, encoding="utf-8")
        result = server.call("danaco_read", {"file_path": str(big)})
        links = [block for block in result["content"] if block["type"] == "resource_link"]
        return result, self.overflow_dir / links[-1]["name"] if links else Path()


class CapabilityTests(StdioCase):
    def test_every_server_declares_resources_lists_overflow_template_and_serves_status(self):
        """Testy 1 i 12: zdolność `resources`, wykazy i odczyt `danaco://session/status` w każdym module serwera (`server_files`)."""
        for file in server_files():
            with self.subTest(server=file):
                server = self.start(file)
                self.assertEqual(server.init["result"]["capabilities"]["resources"], CAPABILITY)
                self.assertEqual(server.init["result"]["capabilities"]["tools"], {"listChanged": False})
                listing = server.request("resources/list")["result"]["resources"]
                self.assertIsInstance(listing, list)
                self.assertIn("danaco://session/status", [item["uri"] for item in listing])
                templates = server.request("resources/templates/list")["result"]["resourceTemplates"]
                self.assertIn("danaco://overflow/{nazwa}", [item["uriTemplate"] for item in templates])
                self.assertTrue(all({"uriTemplate", "name", "description", "mimeType"} <= set(item) for item in templates))
                status = server.request("resources/read", {"uri": "danaco://session/status"})["result"]["contents"][0]
                self.assertEqual(status["uri"], "danaco://session/status")
                self.assertEqual(status["mimeType"], "text/markdown")
                self.assertIn("### Zadania", status["text"])  # render Markdown z `status_tool.render_markdown`


class OverflowResourceTests(StdioCase):
    def test_forced_overflow_is_listed_and_read_back_in_full(self):
        """Test 2: nadwyżka wymuszona sufitem 500 znaków jest w `resources/list` i wraca bez zmian z `resources/read`."""
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS="500")
        result, path = self.forced_overflow(server)
        self.assertTrue(path.is_file(), result["content"])
        uri = "danaco://overflow/" + path.name
        last = result["content"][-1]
        self.assertEqual((last["type"], last["uri"]), ("resource_link", uri))
        listed = [item for item in server.request("resources/list")["result"]["resources"] if item["uri"] == uri]
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0]["mimeType"], "text/plain")
        content = server.request("resources/read", {"uri": uri})["result"]["contents"][0]
        self.assertEqual(content["text"], path.read_text(encoding="utf-8"))
        self.assertEqual(content["mimeType"], "text/plain")

    def test_traversal_is_invalid_params_and_missing_is_not_found(self):
        """Test 3: `..` w nazwie → -32602; nieistniejąca nazwa → -32002 z `not_found`."""
        server = self.start()
        traversal = server.request("resources/read", {"uri": "danaco://overflow/../etc/passwd"})["error"]
        self.assertEqual(traversal["code"], -32602)
        missing = server.request("resources/read", {"uri": "danaco://overflow/brak"})["error"]
        self.assertEqual(missing["code"], -32002)
        self.assertIn("not_found", missing["message"])
        encoded = server.request("resources/read", {"uri": "danaco://overflow/%2e%2e%2fsekret"})["error"]
        self.assertEqual(encoded["code"], -32602)
        self.assertEqual(server.request("resources/read", {"uri": "danaco://nieznany/x"})["error"]["code"], -32002)

    def test_large_file_is_cut_to_whole_lines_with_remainder_line(self):
        """Test 4: plik 2 MiB przy MAX_BYTES=4096 → tekst do 4096 B (pełne wiersze) + wiersz `…[+N bajtów, plik=…]`."""
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES="4096")
        path = self.put_overflow("large-20261105-000000-abc.txt", "".join(f"wiersz {i:07d} " + "y" * 20 + "\n" for i in range(1, 70000)))
        self.assertGreater(path.stat().st_size, 2 * 1024 * 1024 - 200000)
        text = server.request("resources/read", {"uri": "danaco://overflow/" + path.name})["result"]["contents"][0]["text"]
        body, _, marker = text.rpartition("\n")
        self.assertLessEqual(len(body.encode("utf-8")) + 1, 4096)
        found = re.fullmatch(r"…\[\+(\d+) bajtów, plik=(.+)\]", marker)
        self.assertIsNotNone(found, marker)
        self.assertEqual(int(found.group(1)) + len(body.encode("utf-8")) + 1, path.stat().st_size)
        self.assertEqual(found.group(2), str(path))
        self.assertTrue(body.endswith("y" * 20))

    def test_credentials_are_masked_in_text(self):
        """Test 5: plik fixtures z poświadczeniem `TOKEN=…` przelany do nadwyżki wraca z `[ZAMASKOWANO…]`, bez wartości poświadczenia."""
        server = self.start()
        path = self.put_overflow("masked-20261105-000000-abc.txt", FIXTURE_ENV.read_text(encoding="utf-8"))
        text = server.request("resources/read", {"uri": "danaco://overflow/" + path.name})["result"]["contents"][0]["text"]
        self.assertIn("[ZAMASKOWANO", text)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz123456", text)

    def test_protected_path_is_refused_with_code_32002(self):
        server = self.start(DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED=str(self.overflow_dir))
        path = self.put_overflow("chroniony-20261105-000000-abc.txt", "treść")
        error = server.request("resources/read", {"uri": "danaco://overflow/" + path.name})["error"]
        self.assertEqual(error["code"], -32002)
        self.assertIn("ERR protected_path", error["message"])
        self.assertNotIn(str(path), error["message"])

    def test_binary_content_is_returned_as_blob(self):
        server = self.start()
        files = self.session_dir / "files"
        files.mkdir(parents=True)
        (files / "image.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x01\x02")
        content = server.request("resources/read", {"uri": "danaco://session/files/image.png"})["result"]["contents"][0]
        self.assertEqual(content["mimeType"], "image/png")
        self.assertEqual(content["blob"], "iVBORw0KGgoAAQI=")
        self.assertNotIn("text", content)


class DisabledTests(StdioCase):
    def test_resources_off_removes_capability_methods_and_danaco_links(self):
        """Test 6: `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=0` → `initialize` bez `resources`, metody nieznane, odnośniki `file://`."""
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0", DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS="500", DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL="off")
        self.assertEqual(server.init["result"]["capabilities"], {"tools": {"listChanged": False}})
        for method in ("resources/list", "resources/templates/list", "resources/read", "resources/subscribe", "resources/unsubscribe"):
            reply = server.request(method, {"uri": "danaco://session/status"})
            self.assertEqual(reply["error"]["code"], -32601, method)
        result, _ = self.forced_overflow(server)
        links = [block for block in result["content"] if block["type"] == "resource_link"]
        self.assertTrue(links)
        self.assertTrue(all(block["uri"].startswith("file:///") for block in links), links)

    def test_default_capabilities_and_links_with_resources_on(self):
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_RESULT_MAX_CHARS="500")
        self.assertEqual(server.init["result"]["capabilities"]["resources"], CAPABILITY)
        result, _ = self.forced_overflow(server)
        self.assertTrue(result["content"][-1]["uri"].startswith("danaco://overflow/"))


class SessionResourceTests(StdioCase):
    def test_save_to_link_is_readable_on_the_same_server_and_traversal_is_refused(self):
        """Test 10: odnośnik `danaco://session/files/x.txt` z `save_to` czytany na tym samym serwerze; `..` → -32602."""
        server = self.start()
        tree = FIXTURE_TREE
        result = server.call("danaco_glob", {"pattern": "**/*.txt", "path": str(tree), "save_to": "x.txt"})
        uris = [block["uri"] for block in result["content"] if block["type"] == "resource_link"]
        self.assertEqual(uris, ["danaco://session/files/x.txt"])
        saved = (self.session_dir / "files" / "x.txt").read_text(encoding="utf-8")
        content = server.request("resources/read", {"uri": uris[0]})["result"]["contents"][0]
        self.assertEqual(content["text"], saved)
        listed = [item["uri"] for item in server.request("resources/list")["result"]["resources"]]
        self.assertIn("danaco://session/files/x.txt", listed)
        self.assertEqual(server.request("resources/read", {"uri": "danaco://session/files/../activity.md"})["error"]["code"], -32602)
        self.assertEqual(server.request("resources/read", {"uri": "danaco://session/files/brak.txt"})["error"]["code"], -32002)

    def test_symlink_leaving_files_directory_is_refused(self):
        server = self.start()
        files = self.session_dir / "files"
        files.mkdir(parents=True)
        outside = Path(self.tmp) / "outside.txt"
        outside.write_text("poza katalogiem", encoding="utf-8")
        (files / "ln.txt").symlink_to(outside)
        error = server.request("resources/read", {"uri": "danaco://session/files/ln.txt"})["error"]
        self.assertEqual(error["code"], -32602)

    def test_session_files_are_listed_only_when_present_and_status_always(self):
        server = self.start()
        before = {item["uri"] for item in server.request("resources/list")["result"]["resources"]}
        self.assertIn("danaco://session/status", before)
        self.assertNotIn("danaco://session/tasks.md", before)
        server.call("danaco_glob", {"pattern": "*.txt", "path": str(FIXTURE_TREE)})
        after = {item["uri"] for item in server.request("resources/list")["result"]["resources"]}
        self.assertTrue({"danaco://session/activity.md", "danaco://session/activity.jsonl", "danaco://session/session.json"} <= after)
        content = server.request("resources/read", {"uri": "danaco://session/session.json"})["result"]["contents"][0]
        self.assertEqual(content["mimeType"], "application/json")
        self.assertEqual(json.loads(content["text"])["schema_version"], 1)
        self.assertEqual(server.request("resources/read", {"uri": "danaco://session/tasks.md"})["error"]["code"], -32002)

    def test_read_writes_resource_event_to_activity_log(self):
        """Test 8: po `resources/read` w activity.jsonl jest zdarzenie `tool: resource`, `kind: read`, `target: <uri>`."""
        server = self.start()
        path = self.put_overflow("zdarzenie-20261105-000000-abc.txt", "treść\n")
        uri = "danaco://overflow/" + path.name
        server.request("resources/read", {"uri": uri})
        events = [json.loads(line) for line in (self.session_dir / "activity.jsonl").read_text(encoding="utf-8").splitlines()]
        found = [event for event in events if event.get("tool") == "resource"]
        self.assertEqual([(e["kind"], e["target"], e["status"]) for e in found], [("read", uri, "ok")])
        self.assertIn("text/plain", found[0]["digest"])
        server.request("resources/read", {"uri": "danaco://overflow/brak"})
        denied = [json.loads(line) for line in (self.session_dir / "activity.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([e["status"] for e in denied if e.get("tool") == "resource"], ["ok", "error"])

    def test_mutations_level_skips_the_read_event(self):
        server = self.start(DANACO_CODE_CLI_TOOLS_CORE_ACTIVITY_LEVEL="mutations")
        path = self.put_overflow("pominiety-20261105-000000-abc.txt", "treść\n")
        server.request("resources/read", {"uri": "danaco://overflow/" + path.name})
        log = self.session_dir / "activity.jsonl"
        self.assertFalse(log.exists() and '"tool":"resource"' in log.read_text(encoding="utf-8"))


class SubscriptionStdioTests(StdioCase):
    def test_subscribe_unknown_uri_returns_empty_result(self):
        """Test 7 (część stdio): subskrypcja nieistniejącego adresu nie jest błędem."""
        server = self.start()
        self.assertEqual(server.request("resources/subscribe", {"uri": "danaco://nieistnieje/x"})["result"], {})
        self.assertEqual(server.request("resources/unsubscribe", {"uri": "danaco://nieistnieje/x"})["result"], {})
        self.assertEqual(server.request("resources/subscribe", {})["error"]["code"], -32602)

    def test_change_made_by_another_process_is_reported_within_three_seconds_and_read_is_quiet(self):
        """Test 11: zdarzenie serwera shell (inny proces, ta sama sesja) → `updated` na serwerze files w ≤3 s; odczyt activity.md bez drugiego `updated`."""
        files = self.start(FILES)
        shell = self.start(SHELL)
        uri = "danaco://session/activity.md"
        files.call("danaco_glob", {"pattern": "*.txt", "path": str(FIXTURE_TREE)})  # activity.md istnieje przed subskrypcją
        self.assertEqual(files.request("resources/subscribe", {"uri": uri})["result"], {})
        started = time.monotonic()
        shell.call("danaco_shell", {"command": "echo zdarzenie"})
        self.assertTrue(files.wait_update(uri, 3.0), "brak powiadomienia updated w 3 s")
        self.assertLess(time.monotonic() - started, 3.5)
        self.assertEqual(files.updates(uri)[0]["params"], {"uri": uri})
        time.sleep(1.0)
        count = len(files.updates(uri))
        content = files.request("resources/read", {"uri": uri})["result"]["contents"][0]
        self.assertIn("echo zdarzenie", content["text"])
        time.sleep(3.2)
        self.assertEqual(len(files.updates(uri)), count, "odczyt activity.md wywołał kolejne updated")

    def test_no_observer_without_session_subscription(self):
        """Test 11 (flaga): bez subskrypcji `danaco://session/*` zmiany innego procesu nie dają powiadomień."""
        files = self.start(FILES)
        shell = self.start(SHELL)
        files.call("danaco_glob", {"pattern": "*.txt", "path": str(FIXTURE_TREE)})
        shell.call("danaco_shell", {"command": "echo cicho"})
        time.sleep(2.6)
        self.assertEqual(files.updates(), [])


class ModuleCase(unittest.TestCase):
    """`mcp_resources` w procesie testu: serwer próbny rdzenia z `emit`, katalogi tymczasowe, czysty rejestr."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name))
        patch = mock.patch.dict(os.environ, {
            "TMPDIR": str(self.root), "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR": str(self.root / "out"), "CLAUDE_CODE_SESSION_ID": SESSION,
            "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE": str(self.root / "audit.jsonl"), "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR": str(self.root / "cache")})
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop("DANACO_CODE_CLI_TOOLS_CORE_RESOURCES", None)
        os.environ.pop("DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES", None)
        mcp_resources.reset()
        self.addCleanup(mcp_resources.reset)
        self.out: list[dict] = []
        self.server = core.Server("danaco-test-mcp", "9.9", lambda: fixtures.sample_tools(), "Instrukcje próbne.", area="FILES",
                                  emit=self.out.append)
        self.next_id = 0

    def rpc(self, method: str, params: dict | None = None) -> dict:
        self.next_id += 1
        before = len(self.out)
        self.server.handle({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params or {}}, sync=True)
        return next(message for message in self.out[before:] if message.get("id") == self.next_id)

    def provider(self, uri: str = "test://stały", **kwargs) -> mcp_resources.Provider:
        defaults = dict(name="próbny", description="Zasób próbny.", mime="text/plain", list_fn=lambda: [], read_fn=lambda u, p: ("treść", "text/plain"),
                        subscribable=True)
        return mcp_resources.Provider(uri, **{**defaults, **kwargs})

    def notes(self) -> list[dict]:
        return [message for message in self.out if "id" not in message]


class ProviderTests(ModuleCase):
    def test_constant_and_template_matching(self):
        constant, template = self.provider("test://stały"), self.provider("test://szablon/{nazwa}")
        self.assertEqual(constant.match("test://stały"), {})
        self.assertIsNone(constant.match("test://stały/x"))
        self.assertEqual(template.match("test://szablon/a%20b"), {"nazwa": "a b"})
        self.assertIsNone(template.match("test://szablon/a/b"))
        self.assertIsNone(template.match("test://szablon/"))
        self.assertEqual(self.provider("test://t/{ścieżka}", greedy=True).match("test://t/a/b.txt"), {"ścieżka": "a/b.txt"})
        two = self.provider("test://{a}/x/{b}")
        self.assertEqual(two.match("test://1/x/2"), {"a": "1", "b": "2"})

    def test_is_registered_follows_registry_and_switch(self):
        """Wymóg PW-03: `is_registered(uri)` — fałsz bez rejestracji i przy `DANACO_CODE_CLI_TOOLS_CORE_RESOURCES=0`, prawda dla stałych i szablonów."""
        self.assertFalse(mcp_resources.is_registered("test://stały"))
        mcp_resources.register(self.provider("test://stały"))
        mcp_resources.register(self.provider("test://szablon/{nazwa}"))
        self.assertTrue(mcp_resources.is_registered("test://stały"))
        self.assertTrue(mcp_resources.is_registered("test://szablon/cokolwiek"))
        self.assertFalse(mcp_resources.is_registered("test://inny"))
        self.assertFalse(mcp_resources.is_registered(""))
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "0"}):
            self.assertFalse(mcp_resources.is_registered("test://stały"))
            self.assertTrue(mcp_resources.enabled() is False)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "?"}):
            self.assertTrue(mcp_resources.is_registered("test://stały"))

    def test_core_link_uses_registry_only_after_core_registration(self):
        """Odnośniki rdzenia: `file://` bez rejestracji, `danaco://overflow/…` po `register_core` (jak w `serve`)."""
        item = {"path": str(self.root / "w.txt"), "kind": "overflow"}
        self.assertTrue(core._core_link_uri(item).startswith("file://"))
        mcp_resources.register_core()
        self.assertEqual(core._core_link_uri(item), "danaco://overflow/w.txt")
        self.assertEqual(core._core_link_uri({"path": str(self.root / "a.txt"), "kind": "session", "rel": "sub/a b.txt"}),
                         "danaco://session/files/sub/a%20b.txt")

    def test_register_replaces_same_uri(self):
        mcp_resources.register(self.provider("test://stały", name="pierwszy"))
        mcp_resources.register(self.provider("test://stały", name="drugi"))
        self.assertEqual(len(mcp_resources.providers()), 1)
        self.assertEqual(mcp_resources.providers()[0].name, "drugi")

    def test_list_and_templates_and_cap_of_500(self):
        many = [{"uri": f"test://a/{i}", "name": f"a{i}"} for i in range(700)]
        mcp_resources.register(self.provider("test://a/{n}", list_fn=lambda: many))
        mcp_resources.register(self.provider("test://stały", list_fn=lambda: [{"uri": "test://stały", "name": "stały"}]))
        listing = mcp_resources.list_resources()
        self.assertEqual(len(listing), 500)
        self.assertTrue(all(item["description"].endswith("(pierwsze 500)") for item in listing))
        self.assertEqual([item["uriTemplate"] for item in mcp_resources.list_templates()], ["test://a/{n}"])
        self.assertEqual(set(mcp_resources.list_templates()[0]), {"uriTemplate", "name", "description", "mimeType"})

    def test_failing_list_fn_does_not_break_other_providers(self):
        def boom():
            raise RuntimeError("awaria")
        mcp_resources.register(self.provider("test://zły", list_fn=boom))
        mcp_resources.register(self.provider("test://dobry", list_fn=lambda: [{"uri": "test://dobry", "name": "dobry"}]))
        self.assertEqual([item["uri"] for item in mcp_resources.list_resources()], ["test://dobry"])


class ReadTests(ModuleCase):
    def test_read_kinds_masking_blob_and_errors(self):
        mcp_resources.register(self.provider("test://tekst", read_fn=lambda u, p: ("TOKEN=abcdefghijklmnopqrstuvwxyz123456\n", "text/plain")))
        mcp_resources.register(self.provider("test://json", read_fn=lambda u, p: ('{"klucz": "x"}', "application/json")))
        mcp_resources.register(self.provider("test://bin", read_fn=lambda u, p: (b"\x00\x01", "application/octet-stream")))
        mcp_resources.register(self.provider("test://zły", read_fn=lambda u, p: (_ for _ in ()).throw(ValueError("zły adres"))))
        mcp_resources.register(self.provider("test://brak", read_fn=lambda u, p: (_ for _ in ()).throw(FileNotFoundError("x"))))
        mcp_resources.register(self.provider("test://odmowa", read_fn=lambda u, p: (_ for _ in ()).throw(core.mcp_guard.PolicyDenied())))
        mcp_resources.register(self.provider("test://awaria", read_fn=lambda u, p: (_ for _ in ()).throw(RuntimeError("tajne"))))
        text = mcp_resources.read("test://tekst")["contents"][0]
        self.assertIn("[ZAMASKOWANO", text["text"])
        self.assertEqual(mcp_resources.read("test://json")["contents"][0], {"uri": "test://json", "mimeType": "application/json", "text": '{"klucz": "x"}'})
        self.assertEqual(mcp_resources.read("test://bin")["contents"][0]["blob"], "AAE=")
        for uri, code, label in (("test://zły", -32602, "invalid_argument"), ("test://brak", -32002, "not_found"),
                                 ("test://odmowa", -32002, "protected_path"), ("test://nieznany", -32002, "not_found")):
            with self.subTest(uri=uri), self.assertRaises(mcp_resources.ResourceError) as caught:
                mcp_resources.read(uri)
            self.assertEqual(caught.exception.code, code)
            self.assertIn(f"ERR {label}", caught.exception.message)
        reply_before = len(self.out)
        reply = self.rpc("resources/read", {"uri": "test://awaria"})
        self.assertEqual(reply["error"]["code"], -32603)
        self.assertNotIn("tajne", reply["error"]["message"])
        self.assertGreater(len(self.out), reply_before)

    def test_path_result_is_checked_by_guard_and_cut(self):
        big = self.root / "large.txt"
        big.write_text("".join(f"{i:05d}\n" for i in range(2000)), encoding="utf-8")
        mcp_resources.register(self.provider("test://plik", read_fn=lambda u, p: (big, "text/plain")))
        mcp_resources.register(self.provider("test://sama-sciezka", read_fn=lambda u, p: big))
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES": "2048"}):
            for uri in ("test://plik", "test://sama-sciezka"):
                text = mcp_resources.read(uri)["contents"][0]["text"]
                body, _, marker = text.rpartition("\n")
                self.assertLessEqual(len(body) + 1, 2048)
                self.assertTrue(body.endswith("\n".join([]) + "00" + body[-3:]) or body[-5:].isdigit())
                self.assertRegex(marker, r"^…\[\+\d+ bajtów, plik=.+large\.txt\]$")
            with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_FILES_PATHS_PROTECTED": str(self.root)}):
                with self.assertRaises(mcp_resources.ResourceError) as caught:
                    mcp_resources.read("test://plik")
                self.assertEqual(caught.exception.code, -32002)

    def test_max_bytes_has_floor_and_default(self):
        self.assertEqual(mcp_resources.max_bytes(), 1048576)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES": "10"}):
            self.assertEqual(mcp_resources.max_bytes(), 1024)
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES_MAX_BYTES": "x"}):
            self.assertEqual(mcp_resources.max_bytes(), 1048576)

    def test_read_requires_uri(self):
        self.assertEqual(self.rpc("resources/read", {})["error"]["code"], -32602)
        self.assertEqual(self.rpc("resources/read", {"uri": ""})["error"]["code"], -32602)

    def test_server_routes_methods_when_enabled_and_not_otherwise(self):
        self.assertEqual(self.rpc("initialize", {})["result"]["capabilities"]["resources"], CAPABILITY)
        self.assertIn("danaco://overflow/{nazwa}", [t["uriTemplate"] for t in self.rpc("resources/templates/list")["result"]["resourceTemplates"]])
        self.assertIn("resources", self.rpc("resources/list")["result"])
        self.assertEqual(self.rpc("resources/subscribe", {"uri": "danaco://session/status"})["result"], {})
        self.assertEqual(self.rpc("resources/unsubscribe", {"uri": "danaco://session/status"})["result"], {})
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "0"}):
            self.assertEqual(self.rpc("resources/list")["error"]["code"], -32601)
            self.assertNotIn("resources", self.rpc("initialize", {})["result"]["capabilities"])

    def test_initialize_without_resources_is_identical_to_previous_shape(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "0", "DANACO_CODE_CLI_TOOLS_CORE_LOG_NOTIFY_LEVEL": "off"}):
            result = self.rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]
        self.assertEqual(list(result), ["protocolVersion", "capabilities", "serverInfo", "instructions", "_meta"] if "_meta" in result
                         else ["protocolVersion", "capabilities", "serverInfo", "instructions"])
        self.assertEqual(result["capabilities"], {"tools": {"listChanged": False}})


class NotificationTests(ModuleCase):
    def setUp(self) -> None:
        super().setUp()
        mcp_resources.bind(self.server._send)
        mcp_resources.register(self.provider("test://stały"))

    def updates(self, uri: str = "test://stały") -> list[dict]:
        return [m for m in self.notes() if m.get("method") == "notifications/resources/updated" and m["params"]["uri"] == uri]

    def test_updated_only_for_subscribed_uri(self):
        """Test 7 (część modułu): `notify_updated` zgłasza komunikat z `uri` tylko po `subscribe`."""
        mcp_resources.notify_updated("test://stały")
        self.assertEqual(self.updates(), [])
        self.assertEqual(self.rpc("resources/subscribe", {"uri": "test://stały"})["result"], {})
        mcp_resources.notify_updated("test://stały")
        self.assertEqual(self.updates(), [{"jsonrpc": "2.0", "method": "notifications/resources/updated", "params": {"uri": "test://stały"}}])
        self.rpc("resources/unsubscribe", {"uri": "test://stały"})
        time.sleep(0.6)
        mcp_resources.notify_updated("test://stały")
        self.assertEqual(len(self.updates()), 1)

    def test_subscribing_to_nonexistent_uri_is_not_an_error(self):
        self.assertEqual(self.rpc("resources/subscribe", {"uri": "test://nie-istnieje"})["result"], {})
        mcp_resources.notify_updated("test://nie-istnieje")
        self.assertEqual(len(self.updates("test://nie-istnieje")), 1)

    def test_interval_of_500_ms_sends_last_change_late(self):
        mcp_resources.subscribe("test://stały")
        stamps: list[float] = []
        original = self.server._emit
        self.server._emit = lambda message: (stamps.append(time.monotonic()), original(message))
        for _ in range(5):
            mcp_resources.notify_updated("test://stały")
            time.sleep(0.05)
        self.assertEqual(len(self.updates()), 1)
        time.sleep(0.6)
        self.assertEqual(len(self.updates()), 2)
        self.assertGreaterEqual(stamps[1] - stamps[0], 0.45)
        time.sleep(0.6)
        self.assertEqual(len(self.updates()), 2)
        mcp_resources.notify_updated("test://stały")
        self.assertEqual(len(self.updates()), 3)

    def test_nothing_is_sent_after_close(self):
        mcp_resources.subscribe("test://stały")
        mcp_resources.notify_updated("test://stały")
        mcp_resources.notify_updated("test://stały")  # zaplanowane opóźnione
        mcp_resources.close()
        time.sleep(0.7)
        mcp_resources.notify_updated("test://stały")
        mcp_resources.notify_list_changed()
        self.assertEqual(len(self.updates()), 1)
        self.assertEqual([m for m in self.notes() if m["method"].endswith("list_changed")], [])

    def test_list_changed_and_switch(self):
        mcp_resources.notify_list_changed()
        self.assertEqual([m["method"] for m in self.notes()], ["notifications/resources/list_changed"])
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESOURCES": "0"}):
            mcp_resources.subscribe("test://stały")
            mcp_resources.notify_updated("test://stały")
        self.assertEqual(self.updates(), [])

    def test_unbound_module_sends_nothing(self):
        mcp_resources.reset()
        mcp_resources.subscribe("test://stały")
        mcp_resources.notify_updated("test://stały")
        self.assertEqual(self.notes(), [])


class ObserverTests(ModuleCase):
    def setUp(self) -> None:
        super().setUp()
        mcp_resources.bind(self.server._send)
        mcp_resources.register_core()
        self.directory = Path(core.results_output.session_dir(SESSION, create=True))

    def updates(self, uri: str) -> list[dict]:
        return [m for m in self.notes() if m.get("method") == "notifications/resources/updated" and m["params"]["uri"] == uri]

    def test_observer_runs_only_with_a_session_subscription(self):
        """Test 11 (flaga): wątek obserwatora istnieje wyłącznie przy subskrypcji `danaco://session/*`."""
        self.assertFalse(mcp_resources.observer_running())
        mcp_resources.subscribe("danaco://overflow/x")
        self.assertFalse(mcp_resources.observer_running())
        mcp_resources.subscribe("danaco://session/tasks.md")
        self.assertTrue(mcp_resources.observer_running())
        mcp_resources.subscribe("danaco://session/activity.md")
        mcp_resources.unsubscribe("danaco://session/tasks.md")
        self.assertTrue(mcp_resources.observer_running())
        mcp_resources.unsubscribe("danaco://session/activity.md")
        self.assertFalse(mcp_resources.observer_running())

    def test_observe_once_reports_changed_files_of_other_processes(self):
        board = self.directory / "tasks.md"
        board.write_text("a\n", encoding="utf-8")
        mcp_resources.subscribe("danaco://session/tasks.md")
        self.assertEqual(mcp_resources.observe_once(), [])
        board.write_text("a\nb\n", encoding="utf-8")
        self.assertEqual(mcp_resources.observe_once(), ["danaco://session/tasks.md"])
        self.assertEqual(len(self.updates("danaco://session/tasks.md")), 1)
        self.assertEqual(mcp_resources.observe_once(), [])

    def test_created_file_is_reported_and_report_prefers_export_over_autosave(self):
        mcp_resources.subscribe("danaco://session/report.md")
        reports = self.directory / "reports"
        reports.mkdir()
        (reports / "report.md").write_text("autosave", encoding="utf-8")
        self.assertEqual(mcp_resources.observe_once(), ["danaco://session/report.md"])
        self.assertEqual(mcp_resources.read("danaco://session/report.md")["contents"][0]["text"], "autosave")
        (reports / "export-1.md").write_text("export", encoding="utf-8")
        self.assertEqual(mcp_resources.read("danaco://session/report.md")["contents"][0]["text"], "export")

    def test_own_events_notify_directly_and_resource_read_does_not_loop(self):
        """Hak `activity.record` zgłasza `updated` od razu; odczyt zasobu `activity.*` nie wyzwala kolejnego."""
        uri = "danaco://session/activity.md"
        mcp_resources.subscribe(uri)
        core.activity.record(core.activity.make_event(SESSION, "danaco_read", "read", "ok", "plik", "x"))
        self.assertEqual(len(self.updates(uri)), 1)
        time.sleep(0.6)
        mcp_resources.read(uri)
        mcp_resources.read(uri)
        time.sleep(0.8)
        self.assertEqual(len(self.updates(uri)), 1)
        self.assertEqual(mcp_resources.observe_once(), [])
        core.activity.record(core.activity.make_event(SESSION, "danaco_read", "read", "ok", "plik", "y"), force=True)
        self.assertEqual(len(self.updates(uri)), 1)  # wyciszone tuż po odczycie zasobu własnej grupy
        mcp_resources.reset()

    def test_session_summary_write_notifies_status_and_session_json(self):
        mcp_resources.subscribe("danaco://session/status")
        mcp_resources.subscribe("danaco://session/session.json")
        core.session_summary.refresh("test", session=SESSION)
        self.assertEqual(len(self.updates("danaco://session/status")), 1)
        self.assertEqual(len(self.updates("danaco://session/session.json")), 1)

    def test_status_resource_is_markdown_with_session_summary(self):
        content = mcp_resources.read("danaco://session/status")["contents"][0]
        self.assertEqual(content["mimeType"], "text/markdown")
        document = core.session_summary.build(str(self.directory))
        self.assertEqual((document["schema_version"], document["session"]), (1, SESSION))
        self.assertTrue(content["text"].startswith("### Zadania\n"), content["text"])  # odczyt zasobu dopisuje własne zdarzenie do dziennika
        for heading in ("### Joby", "### Agenci", "### Ostatnie (", "### Wyniki"):
            self.assertIn(heading, content["text"])
        self.assertNotIn("```json", content["text"])

    def test_overflow_listing_covers_recent_text_files_of_all_server_directories(self):
        default = self.root / core.DEFAULT_OVERFLOW_DIR
        programs = self.root / "danaco-programs-results"
        for directory in (default, programs):
            directory.mkdir()
        (default / "a-1.txt").write_text("a", encoding="utf-8")
        (programs / "b-1.txt").write_text("b", encoding="utf-8")
        (default / "other.dat").write_text("x", encoding="utf-8")
        stale = default / "old-1.txt"
        stale.write_text("s", encoding="utf-8")
        old = time.time() - core.OVERFLOW_KEEP_S - 60
        os.utime(stale, (old, old))
        names = {item["name"] for item in mcp_resources.list_resources() if item["uri"].startswith("danaco://overflow/")}
        self.assertEqual(names, {"a-1.txt", "b-1.txt"})
        self.assertEqual(mcp_resources.read("danaco://overflow/b-1.txt")["contents"][0]["text"], "b")
        for name in ("..", "a/b", "..%2Fx", "a\\b"):
            with self.subTest(name=name), self.assertRaises(mcp_resources.ResourceError) as caught:
                mcp_resources.read("danaco://overflow/" + name)
            self.assertEqual(caught.exception.code, -32602)

    def test_session_files_listing_is_recursive_and_limited_to_500(self):
        files = self.directory / "files"
        (files / "g" / "h").mkdir(parents=True)
        (files / "g" / "h" / "x y.txt").write_text("1", encoding="utf-8")
        (files / "a.json").write_text("{}", encoding="utf-8")
        listing = {item["uri"]: item for item in mcp_resources.list_resources() if item["uri"].startswith("danaco://session/files/")}
        self.assertEqual(set(listing), {"danaco://session/files/a.json", "danaco://session/files/g/h/x%20y.txt"})
        self.assertEqual(listing["danaco://session/files/a.json"]["mimeType"], "application/json")
        self.assertEqual(mcp_resources.read("danaco://session/files/g/h/x%20y.txt")["contents"][0]["text"], "1")
        for index in range(520):
            (files / f"f{index:03d}.txt").write_text("x", encoding="utf-8")
        everything = mcp_resources.list_resources()
        capped = [item for item in everything if item["uri"].startswith("danaco://session/files/")]
        self.assertEqual(len(everything), 500)  # łączny wykaz nie przekracza 500 pozycji
        self.assertGreaterEqual(len(capped), 490)
        self.assertTrue(all(item["description"].endswith("(pierwsze 500)") for item in capped))


class ContractTests(unittest.TestCase):
    def test_module_imports_only_allowed_core_modules(self):
        import test_import_contract as contract
        imported = contract.imported_modules(MCP / "mcp_resources.py")
        self.assertLessEqual(imported & {"mcp_core", "mcp_guard", "activity", "mcp_notify", "mcp_environment", "cache", "results_output",
                                         "session_summary"}, {"mcp_core", "mcp_guard", "activity", "mcp_notify"})

    def test_importlinter_lists_the_module(self):
        text = (MCP / ".importlinter").read_text(encoding="utf-8")
        self.assertIn("contract:zasoby", text)
        self.assertGreaterEqual(text.count("mcp_resources"), 3)


if __name__ == "__main__":
    unittest.main()
