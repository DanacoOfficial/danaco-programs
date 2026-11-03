"""Testy modułu web_ops: ochrona SSRF, połączenie z zatwierdzonym adresem, przekierowania, pamięć podręczna, dekompresja,
konwersja HTML, wybór fragmentów, JSON i stronicowanie. Testy nie wymagają rdzenia MCP ani dostępu do sieci."""
from __future__ import annotations

import gzip
import http.server
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import zlib
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))

import web_ops  # noqa: E402

ARTICLE = """<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Tytuł strony</title>
<meta name="description" content="Opis strony"><meta property="og:site_name" content="Serwis"><link rel="canonical" href="/kanon">
<script>var hidden = 1;</script><style>p { color: red }</style></head>
<body><header class="site-header"><nav><a href="/">Start</a> <a href="/o-nas">O nas</a></nav></header>
<main><h1>Główny tytuł</h1>
<p>Pierwszy akapit z <a href="/podstrona#czesc">odnośnikiem</a> i <strong>pogrubieniem</strong> oraz <em>kursywą</em>, dość długi, aby spełnić próg treści głównej.</p>
<h2>Sekcja A</h2><p>Treść sekcji A zawiera słowo kluczowe zebra oraz dodatkowy tekst opisowy.</p>
<ul><li>Pierwszy</li><li>Drugi<ul><li>Zagnieżdżony</li></ul></li></ul>
<h2>Sekcja B</h2><p>Treść sekcji B bez szczególnych słów, ale z długim opisem.</p>
<pre><code class="language-python">print("x")
    wcięcie</code></pre>
<table><tr><th>Nazwa</th><th>Wartość</th></tr><tr><td>a</td><td>1</td></tr></table>
<img src="/i.png" alt="Rysunek"><img src="/t.gif" alt="">
<h3>Podsekcja B1</h3><p>Szczegóły podsekcji.</p></main>
<footer>Stopka firmy</footer><script>track()</script></body></html>"""

NO_MAIN = """<html><head><title>Bez main</title></head><body>
<div class="menu"><a href="/a">Menu A</a><a href="/b">Menu B</a><a href="/c">Menu C</a></div>
<div id="wrapper"><div class="sidebar"><a href="/x">Boczny odnośnik</a><p>Reklama boczna</p></div>
<div class="content"><h1>Artykuł</h1>
<p>{p1}</p><p>{p2}</p><p>{p3}</p></div></div>
<div class="footer"><a href="/f">Stopka odnośnik</a></div></body></html>""".format(
    p1="Pierwszy długi akapit artykułu. " * 8, p2="Drugi długi akapit artykułu. " * 8, p3="Trzeci długi akapit artykułu. " * 8)


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    hits: list = []

    def log_message(self, *args):
        pass

    def reply(self, status=200, body=b"", ctype="text/html; charset=utf-8", headers=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = self.path
        Handler.hits.append((self.command, path, {k.lower(): v for k, v in self.headers.items()}))
        if path == "/article":
            self.reply(body=ARTICLE.encode())
        elif path == "/nomain":
            self.reply(body=NO_MAIN.encode())
        elif path == "/redirect":
            self.reply(302, headers={"Location": "/article"})
        elif path == "/loop":
            self.reply(302, headers={"Location": "/loop"})
        elif path == "/to-metadata":
            self.reply(302, headers={"Location": "http://169.254.169.254/latest/meta-data/"})
        elif path == "/to-internal":
            self.reply(302, headers={"Location": "http://internal.test/secret"})
        elif path == "/gzip":
            self.reply(body=gzip.compress("zażółć gęślą jaźń".encode() * 3), ctype="text/plain; charset=utf-8",
                       headers={"Content-Encoding": "gzip"})
        elif path == "/bomb":
            self.reply(body=zlib.compress(b"0" * 20_000_000), ctype="text/plain", headers={"Content-Encoding": "deflate"})
        elif path == "/etag":
            if self.headers.get("If-None-Match") == '"v1"':
                self.send_response(304)
                self.send_header("ETag", '"v1"')
                self.send_header("Connection", "close")
                self.end_headers()
            else:
                self.reply(body="<html><body><p>Treść z ETag, dostatecznie długa dla testu pamięci podręcznej.</p></body></html>".encode(),
                           headers={"ETag": '"v1"'})
        elif path == "/nostore":
            self.reply(body=b"<p>bez zapisu</p>", headers={"Cache-Control": "no-store"})
        elif path == "/json":
            self.reply(body=json.dumps({"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}], "total": 2}).encode(),
                       ctype="application/json")
        elif path == "/latin2":
            self.reply(body="<html><head><meta charset=\"iso-8859-2\"></head><body><p>zażółć gęślą jaźń</p></body></html>".encode("iso-8859-2"),
                       ctype="text/html")
        elif path == "/png":
            self.reply(body=b"\x89PNG\r\n\x1a\n\x00\x00", ctype="image/png")
        elif path == "/slow":
            time.sleep(2)
            self.reply(body=b"late")
        elif path == "/flaky":
            count = sum(1 for hit in Handler.hits if hit[1] == "/flaky")
            self.reply(503 if count == 1 else 200, body="<p>po powtórzeniu</p>".encode(), headers={"Retry-After": "0"})
        elif path.startswith("/status/"):
            self.reply(int(path.rsplit("/", 1)[1]), body=b"blad")
        elif path == "/headers":
            self.reply(body=json.dumps({k.lower(): v for k, v in self.headers.items()}).encode(), ctype="application/json")
        elif path == "/cookie":
            self.reply(body=b"<p>x</p>", headers={"Set-Cookie": "session=abcdef123456; Path=/"})
        elif path == "/long":
            self.reply(body=("".join(f"<p>Akapit numer {i} zażółć gęślą jaźń</p>" for i in range(400))).encode())
        else:
            self.reply(404, body=b"brak")


def start_server() -> tuple:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


class ServerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.base = start_server()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Handler.hits.clear()
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = web_ops.FetchConfig(allow_local=True, cache_dir=os.path.join(self.tmp.name, "cache"), timeout_s=5, retries=0)

    def tearDown(self):
        self.tmp.cleanup()

    def get(self, path, **kwargs):
        return web_ops.fetch(self.base + path, cfg=kwargs.pop("cfg", self.cfg), **kwargs)

    def render(self, path, **options):
        return web_ops.render_response(self.get(path), web_ops.RenderOptions(**options))


class BlockedAddressTests(unittest.TestCase):
    def test_blocked_ranges(self):
        blocked = ["127.0.0.1", "10.1.2.3", "172.16.0.1", "192.168.1.1", "169.254.169.254", "169.254.1.1", "100.64.0.1",
                   "100.100.100.200", "0.0.0.0", "224.0.0.1", "240.0.0.1", "::1", "fe80::1", "fc00::1", "fd00:ec2::254",
                   "::ffff:127.0.0.1", "::ffff:169.254.169.254", "64:ff9b::7f00:1", "2002:7f00:1::", "::", "192.0.2.1"]
        for address in blocked:
            with self.subTest(address=address):
                self.assertTrue(web_ops.blocked_reason(address), address)

    def test_public_addresses_pass(self):
        for address in ("93.184.216.34", "8.8.8.8", "2606:4700:4700::1111", "::ffff:8.8.8.8"):
            with self.subTest(address=address):
                self.assertEqual(web_ops.blocked_reason(address), "")

    def test_numeric_host_forms_are_resolved_and_blocked(self):
        cfg = web_ops.FetchConfig()
        for host in ("2130706433", "0x7f.1", "127.1", "0177.0.0.1", "[::1]", "localhost", "foo.localhost", "metadata.google.internal"):
            with self.subTest(host=host):
                with self.assertRaises(web_ops.WebError) as caught:
                    web_ops.fetch(f"http://{host}/", cfg=cfg)
                self.assertEqual(caught.exception.code, "ssrf_blocked")

    def test_public_name_resolving_to_private_address_is_blocked(self):
        with mock.patch.object(web_ops, "_getaddrinfo", return_value=["93.184.216.34", "10.0.0.5"]):
            with self.assertRaises(web_ops.WebError) as caught:
                web_ops.resolve_host("mixed.test", 80, web_ops.FetchConfig())
        self.assertEqual(caught.exception.code, "ssrf_blocked")

    def test_local_allowed_lifts_address_check(self):
        cfg = web_ops.FetchConfig(allow_local=True)
        self.assertEqual(web_ops.resolve_host("127.0.0.1", 80, cfg), ["127.0.0.1"])
        self.assertEqual(web_ops.resolve_host("169.254.169.254", 80, cfg), ["169.254.169.254"])

    def test_denied_hosts_apply_even_when_local_allowed(self):
        cfg = web_ops.FetchConfig(allow_local=True, hosts_denied=web_ops.parse_denied("blocked.test, .evil.example, 192.168.0.0/16"))
        with mock.patch.object(web_ops, "_getaddrinfo", return_value=["93.184.216.34"]):
            for host in ("blocked.test", "a.blocked.test", "x.evil.example"):
                with self.subTest(host=host), self.assertRaises(web_ops.WebError) as caught:
                    web_ops.resolve_host(host, 80, cfg)
                self.assertEqual(caught.exception.code, "ssrf_blocked")
        with self.assertRaises(web_ops.WebError):
            web_ops.resolve_host("192.168.4.4", 80, cfg)

    def test_trusted_configuration_skips_address_check_only(self):
        cfg = web_ops.FetchConfig(trusted=True, hosts_denied=("blocked.test",))
        self.assertEqual(web_ops.resolve_host("10.0.0.5", 80, cfg), ["10.0.0.5"])
        with self.assertRaises(web_ops.WebError):
            web_ops.resolve_host("blocked.test", 80, cfg)


class UrlTests(unittest.TestCase):
    def test_invalid_urls(self):
        for url in ("", "ftp://example.org/", "file:///etc/passwd", "http://", "http://user:pw@example.org/", "http://exa mple.org:99999/",
                    "http://example.org/\r\nX: y", "javascript:alert(1)", "http://example.org:abc/"):
            with self.subTest(url=url), self.assertRaises(web_ops.WebError) as caught:
                web_ops.parse_url(url)
            self.assertEqual(caught.exception.code, "invalid_argument")

    def test_normalization(self):
        target = web_ops.parse_url("HTTPS://Example.ORG:443/a b/ę?q=zażółć#frag")
        self.assertEqual((target.scheme, target.host, target.port), ("https", "example.org", 443))
        self.assertNotIn("#", target.url)
        self.assertIn("%20", target.path_query)
        self.assertEqual(web_ops.parse_url("http://[2001:db8::1]:8080/x").host, "2001:db8::1")
        idna_host = web_ops.parse_url("http://zażółć.pl/").host
        self.assertTrue(idna_host.startswith("xn--") and idna_host.endswith(".pl"), idna_host)


class PinnedConnectionTests(ServerCase):
    def fake_resolver(self, mapping):
        calls = []

        def resolver(host, port, timeout):
            calls.append(host)
            return list(mapping[host])

        return resolver, calls

    def patch_connect(self, recorded):
        original = web_ops.socket.create_connection
        port = self.server.server_address[1]

        def connect(ips, target_port, timeout):
            recorded.append((list(ips), target_port))
            return original(("127.0.0.1", port), timeout=timeout)

        return mock.patch.object(web_ops, "_connect_any", connect)

    def test_connection_uses_validated_address_and_original_host_header(self):
        resolver, calls = self.fake_resolver({"public.test": ["93.184.216.34"]})
        recorded: list = []
        cfg = web_ops.FetchConfig(cache_ttl_s=0, retries=0)
        with mock.patch.object(web_ops, "_getaddrinfo", resolver), self.patch_connect(recorded):
            resp = web_ops.fetch("http://public.test:8080/headers", cfg=cfg)
        self.assertEqual(recorded, [(["93.184.216.34"], 8080)])
        self.assertEqual(json.loads(resp.body)["host"], "public.test:8080")
        self.assertEqual(calls, ["public.test"], "nazwa rozwiązana raz, bez ponownego rozwiązania")

    def test_redirect_target_is_checked_again(self):
        resolver, calls = self.fake_resolver({"public.test": ["93.184.216.34"], "internal.test": ["10.0.0.5"]})
        recorded: list = []
        cfg = web_ops.FetchConfig(cache_ttl_s=0, retries=0)
        with mock.patch.object(web_ops, "_getaddrinfo", resolver), self.patch_connect(recorded):
            with self.assertRaises(web_ops.WebError) as caught:
                web_ops.fetch("http://public.test/to-internal", cfg=cfg)
        self.assertEqual(caught.exception.code, "ssrf_blocked")
        self.assertEqual(calls, ["public.test", "internal.test"])
        self.assertEqual(len(recorded), 1, "połączenie tylko z pierwszym hostem")

    def test_redirect_to_metadata_address_is_blocked(self):
        resolver, _ = self.fake_resolver({"public.test": ["93.184.216.34"]})
        with mock.patch.object(web_ops, "_getaddrinfo", resolver), self.patch_connect([]):
            with self.assertRaises(web_ops.WebError) as caught:
                web_ops.fetch("http://public.test/to-metadata", cfg=web_ops.FetchConfig(cache_ttl_s=0, retries=0))
        self.assertEqual(caught.exception.code, "ssrf_blocked")

    def test_cache_hit_still_applies_host_policy(self):
        resolver, _ = self.fake_resolver({"public.test": ["93.184.216.34"]})
        cfg = web_ops.FetchConfig(cache_dir=os.path.join(self.tmp.name, "cache"), retries=0)
        with mock.patch.object(web_ops, "_getaddrinfo", resolver), self.patch_connect([]):
            web_ops.fetch("http://public.test/article", cfg=cfg)
            cfg.hosts_denied = ("public.test",)
            with self.assertRaises(web_ops.WebError) as caught:
                web_ops.fetch("http://public.test/article", cfg=cfg)
        self.assertEqual(caught.exception.code, "ssrf_blocked")


class FetchTests(ServerCase):
    def test_blocked_loopback_without_local_flag(self):
        with self.assertRaises(web_ops.WebError) as caught:
            self.get("/article", cfg=web_ops.FetchConfig())
        self.assertEqual(caught.exception.code, "ssrf_blocked")
        self.assertEqual(Handler.hits, [])

    def test_redirect_followed_and_recorded(self):
        resp = self.get("/redirect")
        self.assertEqual(resp.status, 200)
        self.assertTrue(resp.url.endswith("/article"))
        self.assertEqual(resp.redirects[0][0], 302)

    def test_redirect_not_followed(self):
        resp = self.get("/redirect", follow_redirects=False)
        self.assertEqual((resp.status, resp.headers["location"]), (302, "/article"))

    def test_redirect_limit(self):
        with self.assertRaises(web_ops.WebError) as caught:
            self.get("/loop")
        self.assertEqual(caught.exception.code, "limit")
        self.assertEqual(len(Handler.hits), self.cfg.max_redirects + 1)

    def test_gzip_and_deflate_bomb_limit(self):
        resp = self.get("/gzip")
        self.assertEqual(resp.body.decode(), "zażółć gęślą jaźń" * 3)
        bomb = self.get("/bomb", max_bytes=10000)
        self.assertEqual((len(bomb.body), bomb.truncated), (10000, True))

    def test_charset_detection(self):
        self.assertIn("zażółć gęślą jaźń", self.render("/latin2", result_format="text").text)
        self.assertEqual(web_ops.decode_body("zażółć".encode("cp1250"))[1], "cp1250")
        self.assertEqual(web_ops.decode_body("zażółć".encode("utf-8"))[1], "utf-8")
        self.assertEqual(web_ops.decode_body("zażółć".encode("utf-8"), forced="iso-8859-2")[1], "iso-8859-2")

    def test_timeout(self):
        with self.assertRaises(web_ops.WebError) as caught:
            self.get("/slow", timeout=0.5)
        self.assertEqual(caught.exception.code, "timeout")

    def test_retry_after_server_error(self):
        resp = self.get("/flaky", retries=1)
        self.assertEqual(resp.status, 200)
        self.assertEqual(sum(1 for hit in Handler.hits if hit[1] == "/flaky"), 2)

    def test_request_headers(self):
        resp = self.get("/headers", headers={"Accept-Language": "pl", "Referer": "https://example.org/"})
        sent = json.loads(resp.body)
        self.assertEqual((sent["accept-language"], sent["user-agent"]), ("pl", web_ops.DEFAULT_USER_AGENT))
        self.assertIn("gzip", sent["accept-encoding"])
        for name in ("Authorization", "Cookie", "X-Api-Token", "Host"):
            with self.subTest(header=name), self.assertRaises(web_ops.WebError) as caught:
                self.get("/headers", headers={name: "x"})
            self.assertEqual(caught.exception.code, "invalid_argument")
        with self.assertRaises(web_ops.WebError):
            self.get("/headers", headers={"Accept": "a\r\nX-Injected: 1"})

    def test_method_head_has_no_body(self):
        resp = self.get("/article", method="HEAD")
        self.assertEqual((resp.status, resp.body), (200, b""))
        self.assertEqual(Handler.hits[-1][0], "HEAD")

    def test_invalid_method_and_cache_mode(self):
        with self.assertRaises(web_ops.WebError):
            self.get("/article", method="POST")
        with self.assertRaises(web_ops.WebError):
            self.get("/article", cache_mode="always")


class CacheTests(ServerCase):
    def test_second_fetch_comes_from_cache(self):
        first = self.get("/etag")
        second = self.get("/etag")
        self.assertEqual((first.cache, second.cache), ("miss", "hit"))
        self.assertEqual(second.body, first.body)
        self.assertEqual(len(Handler.hits), 1)

    def test_expired_entry_is_revalidated_with_conditional_get(self):
        cfg = web_ops.FetchConfig(allow_local=True, cache_dir=self.cfg.cache_dir, cache_ttl_s=1, retries=0)
        self.get("/etag", cfg=cfg)
        time.sleep(1.2)
        resp = self.get("/etag", cfg=cfg)
        self.assertEqual(resp.cache, "revalidated")
        self.assertEqual(Handler.hits[-1][2].get("if-none-match"), '"v1"')
        self.assertIn(b"ETag", resp.body)

    def test_revalidate_mode_sends_conditional_get_every_time(self):
        self.get("/etag")
        resp = self.get("/etag", cache_mode="revalidate")
        self.assertEqual(resp.cache, "revalidated")
        self.assertEqual(len(Handler.hits), 2)

    def test_bypass_and_only_modes(self):
        self.get("/etag")
        self.assertEqual(self.get("/etag", cache_mode="bypass").cache, "bypass")
        self.assertEqual(len(Handler.hits), 2)
        with self.assertRaises(web_ops.WebError) as caught:
            self.get("/article", cache_mode="only")
        self.assertEqual(caught.exception.code, "not_found")
        self.assertEqual(self.get("/etag", cache_mode="only").cache, "hit")

    def test_no_store_and_custom_headers_are_not_cached(self):
        self.get("/nostore")
        self.get("/nostore")
        self.assertEqual(len(Handler.hits), 2)
        self.get("/article", headers={"Accept-Language": "pl"})
        self.get("/article", headers={"Accept-Language": "pl"})
        self.assertEqual(len(Handler.hits), 4)

    def test_truncated_entry_is_not_reused_for_larger_limit(self):
        self.get("/article", max_bytes=200)
        resp = self.get("/article", max_bytes=100000)
        self.assertEqual(resp.cache, "miss")
        self.assertFalse(resp.truncated)

    def test_cache_ttl_zero_disables_cache(self):
        cfg = web_ops.FetchConfig(allow_local=True, cache_dir=self.cfg.cache_dir, cache_ttl_s=0, retries=0)
        self.get("/etag", cfg=cfg)
        self.get("/etag", cfg=cfg)
        self.assertEqual(len(Handler.hits), 2)

    def test_cache_files_are_private(self):
        self.get("/etag")
        directory = Path(self.cfg.cache_dir)
        self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
        for item in directory.iterdir():
            self.assertEqual(item.stat().st_mode & 0o777, 0o600, item.name)

    def test_cookies_are_not_stored(self):
        self.get("/cookie")
        stored = b"".join(item.read_bytes() for item in Path(self.cfg.cache_dir).glob("*.json"))
        self.assertTrue(stored)
        self.assertNotIn(b"abcdef123456", stored)

    def test_cache_is_pruned_to_size_limit(self):
        cfg = web_ops.FetchConfig(allow_local=True, cache_dir=self.cfg.cache_dir, cache_max_bytes=1500, retries=0)
        for path in ("/article", "/nomain", "/etag", "/json"):
            self.get(path, cfg=cfg)
        size = sum(item.stat().st_size for item in Path(cfg.cache_dir).iterdir())
        self.assertLessEqual(size, 1500)

    def test_corrupt_entry_is_ignored(self):
        self.get("/etag")
        for item in Path(self.cfg.cache_dir).glob("*.bin"):
            item.write_bytes(b"x")
        self.assertEqual(self.get("/etag").cache, "miss")


class HtmlRenderTests(ServerCase):
    def test_markdown_main_content(self):
        text = self.render("/article", result_format="markdown").text
        for expected in ("# Główny tytuł", "## Sekcja A", "### Podsekcja B1", "**pogrubieniem**", "*kursywą*",
                         f"[odnośnikiem]({self.base}/podstrona#czesc)", "- Pierwszy", "- Drugi\n  - Zagnieżdżony",
                         "```python\nprint(\"x\")\n    wcięcie\n```", "| Nazwa | Wartość |", "| --- | --- |", "| a | 1 |",
                         "[obraz: Rysunek]"):
            self.assertIn(expected, text)
        for absent in ("Start", "O nas", "Stopka", "var hidden", "track()", "color: red", "Tytuł strony"):
            self.assertNotIn(absent, text)

    def test_full_page_when_main_only_disabled(self):
        text = self.render("/article", result_format="markdown", main_only=False).text
        self.assertIn("Stopka firmy", text)
        self.assertIn("Start", text)
        self.assertNotIn("var hidden", text)

    def test_text_format_has_no_markup(self):
        text = self.render("/article", result_format="text").text
        self.assertNotIn("**", text)
        self.assertFalse(any(line.startswith("#") for line in text.split("\n")))
        self.assertIn(f"odnośnikiem ({self.base}/podstrona#czesc)", text)
        self.assertIn("Nazwa | Wartość", text)

    def test_link_modes(self):
        none = self.render("/article", links="none").text
        self.assertIn("odnośnikiem", none)
        self.assertNotIn("/podstrona", none)
        listed = self.render("/article", links="list").text
        self.assertIn("odnośnikiem[1]", listed)
        self.assertTrue(listed.rstrip().endswith(f"[1] {self.base}/podstrona#czesc"))

    def test_image_modes(self):
        self.assertNotIn("Rysunek", self.render("/article", images="drop").text)
        self.assertNotIn("[obraz: ]", self.render("/article").text)

    def test_heuristic_main_without_semantic_tags(self):
        text = self.render("/nomain").text
        self.assertIn("# Artykuł", text)
        self.assertIn("Trzeci długi akapit", text)
        for absent in ("Menu A", "Boczny odnośnik", "Reklama boczna", "Stopka odnośnik"):
            self.assertNotIn(absent, text)

    def test_section(self):
        text = self.render("/article", section="sekcja b").text
        self.assertTrue(text.startswith("## Sekcja B"))
        self.assertIn("### Podsekcja B1", text)
        self.assertNotIn("Sekcja A", text)
        self.assertNotIn("Treść sekcji A", text)
        sub = self.render("/article", section="Sekcja A").text
        self.assertNotIn("Sekcja B", sub)
        with self.assertRaises(web_ops.WebError) as caught:
            self.render("/article", section="Nie ma takiej")
        self.assertEqual(caught.exception.code, "no_match")
        self.assertIn("Sekcja A", caught.exception.hint)

    def test_find_with_context(self):
        result = self.render("/article", find="ZEBRA", find_context=0)
        self.assertEqual(result.matches, 1)
        self.assertIn("słowo kluczowe zebra", result.text)
        self.assertNotIn("Sekcja B", result.text)
        wide = self.render("/article", find="ZEBRA", find_context=1).text
        self.assertIn("## Sekcja A", wide)
        self.assertEqual(self.render("/article", find="nieistniejące").text, "0")

    def test_find_rejects_dangerous_pattern(self):
        for pattern in ("(a+)+$", "(.*)*x", "x" * 301, "(unclosed"):
            with self.subTest(pattern=pattern), self.assertRaises(web_ops.WebError) as caught:
                self.render("/article", find=pattern)
            self.assertEqual(caught.exception.code, "invalid_argument")

    def test_outline(self):
        result = self.render("/long", outline_first=True, outline_threshold=1000)
        self.assertTrue(result.outlined)
        self.assertIn("znaków:", result.text)
        self.assertIn("hint:", result.text)
        self.assertFalse(self.render("/article", outline_first=True, outline_threshold=100000).outlined)

    def test_headings_links_meta(self):
        headings = self.render("/article", result_format="headings").text
        self.assertEqual(headings.split("\n"), ["1\tGłówny tytuł", "2\tSekcja A", "2\tSekcja B", "3\tPodsekcja B1"])
        links = self.render("/article", result_format="links").text.split("\n")
        self.assertIn(f"Start\t{self.base}/", links)
        self.assertIn(f"odnośnikiem\t{self.base}/podstrona#czesc", links)
        filtered = self.render("/article", result_format="links", links_filter="podstrona").text
        self.assertEqual(filtered, f"odnośnikiem\t{self.base}/podstrona#czesc")
        self.assertEqual(self.render("/article", result_format="links", links_filter="brak").text, "0")
        meta = self.render("/article", result_format="meta").text
        for expected in ("title: Tytuł strony", "description: Opis strony", "lang: pl", f"canonical: {self.base}/kanon", "site: Serwis",
                         "status: 200 OK", "charset: utf-8"):
            self.assertIn(expected, meta)

    def test_same_host_filter(self):
        html = '<html><body><a href="http://other.test/x">Obcy</a><a href="/lokalny">Lokalny</a></body></html>'
        resp = web_ops.Response(200, "OK", self.base + "/", {"content-type": "text/html"}, [], html.encode())
        result = web_ops.render_response(resp, web_ops.RenderOptions(result_format="links", same_host=True))
        self.assertEqual(result.text, f"Lokalny\t{self.base}/lokalny")

    def test_raw_and_headers(self):
        raw = self.render("/article", result_format="raw").text
        self.assertTrue(raw.startswith("<!DOCTYPE html>"))
        headers = self.render("/cookie", result_format="headers").text
        self.assertTrue(headers.startswith("HTTP/1.1 200 OK"))
        self.assertIn("set-cookie: session=[ZAMASKOWANO]", headers)
        self.assertNotIn("abcdef123456", headers)

    def test_binary_content(self):
        with self.assertRaises(web_ops.WebError) as caught:
            self.render("/png", result_format="markdown")
        self.assertEqual(caught.exception.code, "binary")
        self.assertIn("image/png", self.render("/png", result_format="meta").text)

    def test_option_combinations_are_validated(self):
        with self.assertRaises(web_ops.WebError):
            self.render("/article", result_format="raw", section="x")
        with self.assertRaises(web_ops.WebError):
            self.render("/article", json_path="a")
        with self.assertRaises(web_ops.WebError):
            self.render("/article", result_format="links", links_filter="[")

    def test_malformed_and_deep_html_do_not_fail(self):
        broken = "<div><p>akapit <b>pogrubiony <i>kursywa</div></p></b>tekst<ul><li>a<li>b<table><td>c<td>d</table>" + "<div>" * 500 + "głęboko"
        resp = web_ops.Response(200, "OK", self.base + "/", {"content-type": "text/html"}, [], broken.encode())
        text = web_ops.render_response(resp, web_ops.RenderOptions(main_only=False)).text
        for fragment in ("akapit", "tekst", "- a", "- b", "głęboko"):
            self.assertIn(fragment, text)

    def test_empty_page(self):
        resp = web_ops.Response(200, "OK", self.base + "/", {"content-type": "text/html"}, [], b"<html><body></body></html>")
        self.assertEqual(web_ops.render_response(resp, web_ops.RenderOptions()).text, "0")


class JsonAndTextTests(ServerCase):
    def test_json_formats(self):
        raw = self.render("/json", result_format="raw").text
        self.assertEqual(json.loads(raw)["total"], 2)
        self.assertEqual(json.loads(self.render("/json").text), {"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}], "total": 2})

    def test_json_path(self):
        self.assertEqual(self.render("/json", json_path="items[1].name").text, "b")
        self.assertEqual(self.render("/json", json_path="$.total").text, "2")
        self.assertEqual(json.loads(self.render("/json", json_path="items[*].id").text), [1, 2])
        self.assertEqual(json.loads(self.render("/json", json_path='["items"][0]').text), {"id": 1, "name": "a"})
        for path in ("items[5]", "nope", "items[", "total.x"):
            with self.subTest(path=path), self.assertRaises(web_ops.WebError):
                self.render("/json", json_path=path)

    def test_plain_text_and_xml(self):
        resp = web_ops.Response(200, "OK", "http://x/", {"content-type": "text/plain"}, [], b"linia 1\r\n\r\nlinia 2 https://example.org/a\r\n")
        self.assertEqual(web_ops.render_response(resp, web_ops.RenderOptions(result_format="text")).text, "linia 1\n\nlinia 2 https://example.org/a")
        links = web_ops.render_response(resp, web_ops.RenderOptions(result_format="links")).text
        self.assertEqual(links, "https://example.org/a")
        found = web_ops.render_response(resp, web_ops.RenderOptions(find="linia 2", find_context=0)).text
        self.assertEqual(found, "linia 2 https://example.org/a")
        xml = web_ops.Response(200, "OK", "http://x/", {"content-type": "application/rss+xml"}, [], b"<rss><item>a</item></rss>")
        self.assertEqual(web_ops.render_response(xml, web_ops.RenderOptions()).text, "<rss><item>a</item></rss>")


@unittest.skipUnless(shutil.which("openssl"), "brak programu openssl")
class TlsTests(unittest.TestCase):
    """Połączenie TLS z zatwierdzonym adresem IP: SNI i weryfikacja certyfikatu dotyczą nazwy hosta."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cert, key = os.path.join(cls.tmp.name, "cert.pem"), os.path.join(cls.tmp.name, "key.pem")
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-keyout", key, "-out", cert, "-days", "1", "-nodes",
                        "-subj", "/CN=tls.test", "-addext", "subjectAltName=DNS:tls.test"], check=True, capture_output=True)
        cls.cert = cert
        cls.sni: list = []
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert, key)
        context.sni_callback = lambda sock, name, ctx: cls.sni.append(name)
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.server.socket = context.wrap_socket(cls.server.socket, server_side=True)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def fetch(self, host):
        recorded: list = []
        original = socket.create_connection

        def connect(ips, port, timeout):
            recorded.append(list(ips))
            return original(("127.0.0.1", self.port), timeout=timeout)

        trusted = ssl.create_default_context(cafile=self.cert)
        cfg = web_ops.FetchConfig(cache_ttl_s=0, retries=0, timeout_s=5)
        with mock.patch.object(web_ops, "_getaddrinfo", return_value=["93.184.216.34"]), \
                mock.patch.object(web_ops, "_connect_any", connect), mock.patch.object(web_ops, "_SSL_CONTEXT", trusted):
            return web_ops.fetch(f"https://{host}:{self.port}/headers", cfg=cfg), recorded

    def test_certificate_is_verified_against_host_name(self):
        resp, recorded = self.fetch("tls.test")
        self.assertEqual(resp.status, 200)
        self.assertEqual(recorded, [["93.184.216.34"]])
        self.assertEqual(self.sni[-1], "tls.test")
        self.assertEqual(json.loads(resp.body)["host"], f"tls.test:{self.port}")

    def test_certificate_for_other_name_is_rejected(self):
        with self.assertRaises(web_ops.WebError) as caught:
            self.fetch("other.test")
        self.assertIn("TLS", caught.exception.message)


class PaginationTests(unittest.TestCase):
    def test_pages_reassemble_without_losing_text(self):
        text = "\n".join(f"wiersz {i} zażółć gęślą jaźń" for i in range(300))
        data, offset, pages = text.encode(), 0, []
        while True:
            chunk, nxt, omitted, total = web_ops.paginate(text, offset, 500)
            self.assertLessEqual(len(chunk.encode()), 500)
            pages.append(chunk)
            if not nxt:
                self.assertEqual(omitted, 0)
                break
            self.assertGreater(omitted, 0)
            self.assertIn(data[offset + len(chunk.encode()):nxt], (b"", b"\n"))
            offset = nxt
        self.assertEqual("\n".join(pages), text)
        self.assertEqual(total, len(data))

    def test_multibyte_boundaries(self):
        text = "ż" * 1000
        offset, collected = 0, ""
        while True:
            chunk, nxt, _, _ = web_ops.paginate(text, offset, 101)
            collected += chunk
            if not nxt:
                break
            offset = nxt
        self.assertEqual(collected, text)
        chunk, _, _, _ = web_ops.paginate(text, 1, 10)
        self.assertEqual(chunk, "ż" * 5)

    def test_offset_beyond_text(self):
        with self.assertRaises(web_ops.WebError):
            web_ops.paginate("abc", 10, 100)
        self.assertEqual(web_ops.paginate("", 0, 100)[0], "")


class PathSelectorTests(unittest.TestCase):
    def test_json_select_quoted_and_negative_keys(self):
        data = {"a.b": [10, 20, 30], "c": {"d": None}}
        self.assertEqual(web_ops.json_select(data, '["a.b"][-1]'), 30)
        self.assertEqual(web_ops.json_select(data, "c.d"), None)
        self.assertEqual(web_ops.json_select(data, '["a.b"][*]'), [10, 20, 30])

    def test_etag_is_stable(self):
        self.assertEqual(web_ops.etag_of("a"), web_ops.etag_of("a"))
        self.assertNotEqual(web_ops.etag_of("a"), web_ops.etag_of("b"))
        self.assertEqual(len(web_ops.etag_of("a")), 12)


if __name__ == "__main__":
    unittest.main()
