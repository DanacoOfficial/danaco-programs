"""Testy serwera danaco-web-mcp: schematy, rejestr warunkowy wyszukiwarki, wywołania narzędzi na lokalnym serwerze HTTP, mapowanie
błędów, zapis save_to, stronicowanie, klucz z pliku. Wymagają rdzenia mcp_core (pakiet P0); bez niego testy są pomijane."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    import mcp_core as core
except ImportError:
    core = None

import test_web_ops as fixtures  # noqa: E402

SERVER_MODULE = None
if core is not None:
    spec = importlib.util.spec_from_file_location("danaco_web_mcp", MCP / "danaco-web-mcp.py")
    SERVER_MODULE = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(SERVER_MODULE)


@unittest.skipUnless(core is not None, "brak rdzenia mcp_core (pakiet P0)")
class WebServerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http, cls.base = fixtures.start_server()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()

    def setUp(self):
        fixtures.Handler.hits.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.tmp.name))
        patcher = mock.patch.dict(os.environ, {
            "TMPDIR": str(self.root), "DCC_TOOLS_CORE_OWNER_DIR": str(self.root / "out"), "CLAUDE_CODE_SESSION_ID": "sess-web",
            "DCC_TOOLS_CORE_AUDIT_FILE": str(self.root / "audit.jsonl"), "DCC_TOOLS_CORE_CACHE_DIR": str(self.root / "cache")})
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in [n for n in os.environ if n.startswith(("DCC_TOOLS_", "DANACO_CODE_CLI_TOOLS_", "DCC_MAIN_AGENT_"))
                     and n not in ("DCC_TOOLS_CORE_OWNER_DIR", "DCC_TOOLS_CORE_AUDIT_FILE", "DCC_TOOLS_CORE_CACHE_DIR")]:
            os.environ.pop(name)
        os.environ["DCC_TOOLS_WEB_LOCAL_ALLOWED"] = "1"
        os.environ["DCC_TOOLS_WEB_FETCH_RETRIES"] = "0"
        self.out: list = []
        self.server = core.Server("danaco-web-mcp", SERVER_MODULE.VERSION, SERVER_MODULE.tool_definitions, SERVER_MODULE.instructions,
                                  area="WEB", emit=self.out.append)
        self.addCleanup(self.tmp.cleanup)

    def call(self, name: str, arguments: dict) -> dict:
        self.out.clear()
        self.server.handle({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": name, "arguments": arguments}}, sync=True)
        self.assertEqual(len(self.out), 1)
        return self.out[0]["result"]

    def fetch(self, path: str, **arguments) -> dict:
        return self.call("danaco_web_fetch", dict(url=self.base + path, **arguments))

    def text(self, result: dict) -> str:
        return result["content"][0]["text"]

    def tools(self) -> dict:
        self.out.clear()
        self.server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, sync=True)
        return {tool["name"]: tool for tool in self.out[0]["result"]["tools"]}


class SchemaTests(WebServerCase):
    def test_only_fetch_is_registered_without_backend(self):
        self.assertEqual(list(self.tools()), ["danaco_web_fetch"])

    def test_search_registered_only_with_backend(self):
        with mock.patch.dict(os.environ, {"DCC_TOOLS_WEB_SEARCH_BACKEND": "fake"}):
            self.assertEqual(list(self.tools()), ["danaco_web_fetch", "danaco_web_search"])
        with mock.patch.dict(os.environ, {"DCC_TOOLS_WEB_SEARCH_BACKEND": "  "}):
            self.assertEqual(list(self.tools()), ["danaco_web_fetch"])

    def test_fetch_schema(self):
        tool = self.tools()["danaco_web_fetch"]
        schema = tool["inputSchema"]
        self.assertEqual(schema["required"], ["url"])
        self.assertIs(schema["additionalProperties"], False)
        for field in ("url", "method", "result_format", "main_only", "section", "find", "json_path", "max_bytes", "offset",
                      "follow_redirects", "cache", "headers", "format", "save_to", "unchanged_since"):
            self.assertIn(field, schema["properties"], field)
        self.assertEqual(schema["properties"]["result_format"]["enum"], ["markdown", "text", "raw", "headers", "links", "headings", "meta"])
        self.assertNotIn("urls", schema["properties"])
        self.assertTrue(tool["annotations"]["readOnlyHint"])
        self.assertIn("# Instrukcje", tool["description"])
        self.assertLessEqual(len(tool["description"]), 2000)
        self.assertLessEqual(len(tool["description"].split("\n", 1)[0]), 160)
        for field, definition in schema["properties"].items():
            self.assertRegex(definition["description"], r"^[A-ZĄĆĘŁŃÓŚŹŻ].*[.)]$", field)
            if field != "url":
                self.assertIn("Domyślnie", definition["description"], field)

    def test_batch_field_is_hidden_by_default_and_gated(self):
        with mock.patch.dict(os.environ, {"DCC_TOOLS_WEB_FETCH_BATCH": "1", "DCC_TOOLS_CORE_SCHEMA_LEVEL": "full"}):
            self.assertIn("urls", self.tools()["danaco_web_fetch"]["inputSchema"]["properties"])
        result = self.fetch("/article", urls=[self.base + "/json"])
        self.assertTrue(result["isError"])
        self.assertIn("ERR invalid_argument", self.text(result))


class FetchToolTests(WebServerCase):
    def test_markdown_result_and_structured_content(self):
        result = self.fetch("/article")
        self.assertFalse(result["isError"])
        text = self.text(result)
        self.assertTrue(text.startswith("# Główny tytuł"))
        self.assertNotIn("Stopka firmy", text)
        data = result["structuredContent"]
        self.assertEqual((data["http_status"], data["content_type"], data["charset"], data["title"]),
                         (200, "text/html", "utf-8", "Tytuł strony"))
        self.assertTrue(data["etag"])
        self.assertNotIn("url", data)

    def test_unchanged_since_returns_no_content(self):
        etag = self.fetch("/article")["structuredContent"]["etag"]
        result = self.fetch("/article", unchanged_since=etag)
        self.assertEqual(self.text(result), f"= {etag}")
        self.assertTrue(result["structuredContent"]["unchanged"])

    def test_cache_state_is_reported(self):
        self.fetch("/etag")
        self.assertEqual(self.fetch("/etag")["structuredContent"]["cache"], "hit")
        self.assertEqual(len(fixtures.Handler.hits), 1)

    def test_pagination_with_offset(self):
        first = self.fetch("/long", max_bytes=600, result_format="text")
        lines = self.text(first).split("\n")
        next_offset = first["structuredContent"]["next_offset"]
        self.assertRegex(lines[-1], rf"^…\[\+\d+L, offset={next_offset}, plik=\S+\]$")
        full_file = Path(lines[-1].rsplit("plik=", 1)[1].rstrip("]"))
        self.assertIn("Akapit numer 399", full_file.read_text(encoding="utf-8"))
        second = self.fetch("/long", max_bytes=600, result_format="text", offset=next_offset)
        self.assertNotEqual(self.text(second).split("\n")[0], lines[0])
        self.assertEqual(second["structuredContent"]["offset"], next_offset)
        self.assertRegex(self.text(second).split("\n")[-1], r"^…\[\+\d+L, offset=\d+\]$")

    def test_max_bytes_above_page_limit_is_rejected(self):
        self.assertRegex(self.text(self.fetch("/long", max_bytes=20000)), r"^ERR invalid_argument: ")

    def test_default_page_fits_in_result_limit(self):
        result = self.fetch("/long", result_format="text")
        self.assertLessEqual(len(self.text(result)), 10000)
        self.assertGreater(result["structuredContent"]["next_offset"], 0)

    def test_save_to_writes_full_content(self):
        result = self.fetch("/long", result_format="text", save_to="page.txt", max_bytes=600)
        saved = Path(result["structuredContent"]["saved_to"])
        self.assertTrue(saved.is_file())
        self.assertEqual(saved.stat().st_mode & 0o007, 0)
        self.assertIn("Akapit numer 399", saved.read_text(encoding="utf-8"))
        self.assertTrue(str(saved).startswith(str(self.root / "out")))

    def test_save_to_outside_allowed_roots_is_rejected(self):
        result = self.fetch("/article", save_to="/etc/passwd-kopia")
        self.assertTrue(result["isError"])
        self.assertIn("ERR invalid_argument", self.text(result))

    def test_save_to_protected_path_is_denied(self):
        protected = self.root / ".ssh" / "key.txt"
        with mock.patch.dict(os.environ, {"DCC_TOOLS_CORE_SAVE_TO_ROOTS": str(self.root)}):
            result = self.fetch("/article", save_to=str(protected))
        self.assertTrue(result["isError"])
        self.assertFalse(protected.exists())

    def test_http_status_mapping(self):
        expectations = {404: "not_found", 410: "not_found", 429: "limit", 503: "limit", 504: "timeout", 500: "internal", 403: "internal"}
        for status, code in expectations.items():
            with self.subTest(status=status):
                result = self.fetch(f"/status/{status}")
                self.assertTrue(result["isError"])
                self.assertRegex(self.text(result), rf"^ERR {code}: HTTP {status}")

    def test_status_is_available_through_headers_format(self):
        result = self.fetch("/status/404", result_format="headers")
        self.assertFalse(result["isError"])
        self.assertTrue(self.text(result).startswith("HTTP/1.1 404"))

    def test_ssrf_error_code_and_no_request(self):
        os.environ["DCC_TOOLS_WEB_LOCAL_ALLOWED"] = "0"
        result = self.fetch("/article")
        self.assertTrue(result["isError"])
        self.assertRegex(self.text(result), r"^ERR ssrf_blocked: ")
        self.assertEqual(fixtures.Handler.hits, [])
        self.assertNotIn(self.base, self.text(result))
        for url in ("http://169.254.169.254/latest/meta-data/", "http://[::1]/", "http://10.0.0.1/", "http://0x7f.1/"):
            with self.subTest(url=url):
                self.assertRegex(self.text(self.call("danaco_web_fetch", {"url": url})), r"^ERR ssrf_blocked: ")

    def test_hosts_denied_setting(self):
        os.environ["DCC_TOOLS_WEB_HOSTS_DENIED"] = "127.0.0.0/8"
        self.assertRegex(self.text(self.fetch("/article")), r"^ERR ssrf_blocked: ")
        os.environ["DCC_TOOLS_WEB_HOSTS_DENIED"] = "::1/128, example.org"
        self.assertRegex(self.text(self.call("danaco_web_fetch", {"url": "http://[::1]:9/"})), r"^ERR ssrf_blocked: ")

    def test_head_defaults_to_headers_and_rejects_content_formats(self):
        result = self.fetch("/article", method="HEAD")
        self.assertTrue(self.text(result).startswith("HTTP/1.1 200"))
        rejected = self.fetch("/article", method="HEAD", result_format="markdown")
        self.assertRegex(self.text(rejected), r"^ERR invalid_argument: ")

    def test_json_path_and_binary_error(self):
        self.assertEqual(self.text(self.fetch("/json", json_path="items[0].name")), "a")
        self.assertRegex(self.text(self.fetch("/png")), r"^ERR binary: ")

    def test_set_cookie_value_is_not_exposed(self):
        self.assertNotIn("abcdef123456", self.text(self.fetch("/cookie", result_format="headers")))

    def test_invalid_arguments(self):
        cases = [({"url": ""}, "invalid_argument"), ({"url": "ftp://x/"}, "invalid_argument"),
                 ({"url": self.base + "/", "headers": {"Authorization": "Bearer abc"}}, "invalid_argument"),
                 ({"url": self.base + "/article", "section": "brak takiej sekcji"}, "no_match")]
        for arguments, code in cases:
            with self.subTest(arguments=arguments):
                self.assertRegex(self.text(self.call("danaco_web_fetch", arguments)), rf"^ERR {code}: ")
        unknown = self.call("danaco_web_fetch", {"url": self.base + "/", "prompt": "streść"})
        self.assertTrue(unknown["isError"])

    def test_disabled_area(self):
        os.environ["DANACO_CODE_CLI_TOOLS_WEB_ENABLED"] = "0"
        self.assertRegex(self.text(self.fetch("/article")), r"^ERR disabled: ")

    def test_batch_fetch_when_enabled(self):
        os.environ["DCC_TOOLS_WEB_FETCH_BATCH"] = "1"
        os.environ["DCC_TOOLS_CORE_SCHEMA_LEVEL"] = "full"
        result = self.fetch("/etag", urls=[self.base + "/json", self.base + "/status/404"], result_format="text")
        text = self.text(result)
        self.assertIn(self.base + "/json\n", text)
        self.assertIn("ERR not_found", text)
        self.assertEqual([row["http_status"] for row in result["structuredContent"]["results"]], [200, 200, 0])
        too_many = self.fetch("/etag", urls=[self.base + f"/json?{i}" for i in range(8)])
        self.assertRegex(self.text(too_many), r"^ERR limit: ")

    def test_clean_output_contract(self):
        for path in ("/article", "/json", "/long"):
            for fmt in ("text", "compact"):
                with self.subTest(path=path, format=fmt):
                    result = self.fetch(path, format=fmt, result_format="raw" if path == "/json" else "text")
                    self.assertNotIn("elapsed_ms", self.text(result))
                    self.assertNotIn("cached=", self.text(result))
        self.assertEqual(core.lint_text(self.text(self.fetch("/json", result_format="raw"))), [])


class ProcessTests(WebServerCase):
    """Serwer uruchomiony jako osobny proces stdio: filtr środowiska musi przepuścić zmienne DCC_TOOLS_WEB_*."""

    def exchange(self, **extra_env) -> dict:
        messages = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                     "params": {"name": "danaco_web_fetch", "arguments": {"url": self.base + "/json", "result_format": "raw"}}}]
        env = dict(os.environ, **extra_env)
        completed = subprocess.run([sys.executable, str(MCP / "danaco-web-mcp.py")], input="\n".join(json.dumps(m) for m in messages) + "\n",
                                   text=True, capture_output=True, env=env, timeout=60, check=True)
        return {reply["id"]: reply for reply in map(json.loads, completed.stdout.splitlines())}

    def test_local_allowed_variable_reaches_the_process(self):
        reply = self.exchange(DCC_TOOLS_WEB_LOCAL_ALLOWED="1")[2]["result"]
        self.assertFalse(reply["isError"])
        self.assertEqual(json.loads(reply["content"][0]["text"])["total"], 2)

    def test_loopback_is_blocked_in_the_process_by_default(self):
        reply = self.exchange(DCC_TOOLS_WEB_LOCAL_ALLOWED="0")[2]["result"]
        self.assertTrue(reply["isError"])
        self.assertRegex(reply["content"][0]["text"], r"^ERR ssrf_blocked: ")


class SearchToolTests(WebServerCase):
    def setUp(self):
        super().setUp()
        os.environ["DCC_TOOLS_WEB_SEARCH_BACKEND"] = "fake"
        self.requests: list = []
        self.configs: list = []

        def backend(request, config):
            self.requests.append(request)
            self.configs.append(config)
            return [{"title": "A", "url": "https://a.example.org/x", "snippet": "opis  A\nwiersz", "date": "2026-01-01", "source": "a"},
                    {"title": "B", "url": "https://sub.b.example.com/y", "snippet": "opis B"},
                    {"title": "C", "url": "https://c.example.net/z", "snippet": "opis C"},
                    {"title": "bez adresu", "url": ""}]

        patcher = mock.patch.dict(SERVER_MODULE.SEARCH_BACKENDS, {"fake": backend})
        patcher.start()
        self.addCleanup(patcher.stop)

    def search(self, **arguments) -> dict:
        return self.call("danaco_web_search", arguments)

    def test_results_are_listed_without_echo_of_query(self):
        result = self.search(query="zapytanie testowe")
        lines = self.text(result).split("\n")
        self.assertEqual(lines[0], "A\thttps://a.example.org/x\topis A wiersz")
        self.assertEqual(len(lines), 3)
        self.assertNotIn("zapytanie testowe", self.text(result))
        self.assertEqual(result["structuredContent"]["count"], 3)
        self.assertEqual(self.requests[0]["query"], "zapytanie testowe")

    def test_limit_and_domain_filters(self):
        self.assertEqual(self.search(query="q", limit=1)["structuredContent"]["count"], 1)
        allowed = self.search(query="q", allowed_domains=["example.com"])
        self.assertEqual([r["url"] for r in allowed["structuredContent"]["results"]], ["https://sub.b.example.com/y"])
        blocked = self.search(query="q", blocked_domains=["a.example.org", "example.com"])
        self.assertEqual([r["url"] for r in blocked["structuredContent"]["results"]], ["https://c.example.net/z"])
        self.assertEqual(self.text(self.search(query="q", allowed_domains=["nie.ma"])), "0")

    def test_limit_is_capped_by_setting(self):
        os.environ["DCC_TOOLS_WEB_SEARCH_LIMIT_MAX"] = "2"
        self.assertRegex(self.text(self.search(query="q", limit=5)), r"^ERR invalid_argument: ")
        self.assertEqual(self.search(query="q", limit=2)["structuredContent"]["count"], 2)

    def test_unknown_backend_is_reported(self):
        os.environ["DCC_TOOLS_WEB_SEARCH_BACKEND"] = "nieznany"
        self.assertRegex(self.text(self.search(query="q")), r"^ERR disabled: ")

    def test_key_is_read_from_private_file_only(self):
        key_file = self.root / "search.key"
        key_file.write_text("tajny-klucz\n", encoding="utf-8")
        key_file.chmod(0o600)
        os.environ["DCC_TOOLS_WEB_SEARCH_KEY_FILE"] = str(key_file)
        os.environ["DCC_TOOLS_WEB_SEARCH_ENDPOINT"] = "http://127.0.0.1:1/"
        result = self.search(query="q")
        self.assertEqual(self.configs[-1]["key"], "tajny-klucz")
        self.assertEqual(self.configs[-1]["endpoint"], "http://127.0.0.1:1/")
        self.assertNotIn("tajny-klucz", json.dumps(result))

    def test_key_file_with_loose_mode_or_symlink_is_refused(self):
        key_file = self.root / "search.key"
        key_file.write_text("tajny-klucz", encoding="utf-8")
        key_file.chmod(0o644)
        os.environ["DCC_TOOLS_WEB_SEARCH_KEY_FILE"] = str(key_file)
        self.assertRegex(self.text(self.search(query="q")), r"^ERR disabled: .*0600")
        key_file.chmod(0o600)
        link = self.root / "link.key"
        link.symlink_to(key_file)
        os.environ["DCC_TOOLS_WEB_SEARCH_KEY_FILE"] = str(link)
        self.assertRegex(self.text(self.search(query="q")), r"^ERR disabled: ")
        os.environ["DCC_TOOLS_WEB_SEARCH_KEY_FILE"] = str(self.root / "missing.key")
        self.assertRegex(self.text(self.search(query="q")), r"^ERR disabled: ")
        self.assertEqual(self.requests, [])

    def test_key_is_never_taken_from_environment(self):
        for name in ("DCC_TOOLS_WEB_SEARCH_API_KEY", "DCC_TOOLS_WEB_SEARCH_KEY", "SEARCH_API_KEY"):
            os.environ[name] = "ze-zmiennej"
        self.search(query="q")
        self.assertEqual(self.configs[-1]["key"], "")

    def test_fetch_top_appends_page_content(self):
        def backend(request, config):
            return [{"title": "Lokalna", "url": self.base + "/etag", "snippet": "s"}]

        with mock.patch.dict(SERVER_MODULE.SEARCH_BACKENDS, {"fake": backend}):
            text = self.text(self.search(query="q", fetch_top=1))
        self.assertIn(f"{self.base}/etag\nTreść z ETag", text)

    def test_backend_fetch_helper_is_exempt_from_address_check(self):
        os.environ["DCC_TOOLS_WEB_LOCAL_ALLOWED"] = "0"
        captured = {}

        def backend(request, config):
            captured["body"] = config["fetch"](self.base + "/json").body
            return []

        with mock.patch.dict(SERVER_MODULE.SEARCH_BACKENDS, {"fake": backend}):
            self.search(query="q")
        self.assertIn(b"items", captured["body"])


if __name__ == "__main__":
    unittest.main()
