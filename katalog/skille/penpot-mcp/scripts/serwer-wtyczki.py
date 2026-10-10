# skill: penpot-mcp | danaco-id: danaco-id-0589 | plik: scripts/serwer-wtyczki.py
# Serwer plików wtyczki Penpot MCP z nagłówkami CORS; użycie: serwer-wtyczki.py KATALOG_DIST (port 4400, 127.0.0.1).
import http.server, sys, functools
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        super().end_headers()
    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()
http.server.ThreadingHTTPServer(("127.0.0.1", 4400), functools.partial(H, directory=sys.argv[1])).serve_forever()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `penpot-mcp` · danaco-id-0589 · plik `scripts/serwer-wtyczki.py`
