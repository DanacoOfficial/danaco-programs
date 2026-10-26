#!/usr/bin/env bash
# skill: linkinator
# danaco-id: danaco-id-1090
# program: linkinator
# plik: scripts/strona-probna.sh
# Tworzy w bieżącym katalogu dwie strony próbne do przepisów linkinatora i zapisuje serwer odpowiedzi HTTP.
# Użycie: strona-probna.sh PORT   (PORT to port serwera statusów, wpisywany w odnośniki strony site/)
# site/ : zepsute linki lokalne (zepsuty.html, logo.png, kotwica), tło w CSS i odnośniki do serwera statusów (200, 301, 403, 404).
# czyste/: strona z odnośnikami bez rozszerzeń (/o-nas) i podkatalogiem, do porównania z --clean-urls.
# serwer-statusow.py PORT : odpowiada na /ok (200), /przeniesiona (301 do /ok), /zabroniona (403), inne ścieżki 404.
set -euo pipefail

port=${1:?podaj port serwera statusów}
mkdir -p site czyste/podstrona
cat > site/index.html <<EOF
<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Start</title><link rel="stylesheet" href="styl.css"></head>
<body><h1 id="gora">Start</h1>
<a href="o-nas.html">O nas</a>
<a href="zepsuty.html">Zepsuty</a>
<a href="o-nas.html#zespol">Zespół</a>
<a href="o-nas.html#brak-kotwicy">Brak kotwicy</a>
<img src="logo.png" alt="Logo">
<a href="http://127.0.0.1:$port/ok">ok</a>
<a href="http://127.0.0.1:$port/przeniesiona">przeniesiona</a>
<a href="http://127.0.0.1:$port/zabroniona">zabroniona</a>
<a href="http://127.0.0.1:$port/nie-ma">nie ma</a>
</body></html>
EOF
cat > site/o-nas.html <<'EOF'
<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>O nas</title></head>
<body><h2 id="zespol">Zespół</h2><a href="index.html">Start</a></body></html>
EOF
printf 'body { background: url(tlo.png); }\n' > site/styl.css
cat > czyste/index.html <<'EOF'
<!doctype html><title>Start</title><a href="/o-nas">O nas</a> <a href="/podstrona/">Podstrona</a> <a href="/brak">Brak</a>
EOF
printf '<!doctype html><title>O nas</title><p>O nas</p>\n' > czyste/o-nas.html
printf '<!doctype html><title>Podstrona</title><p>Podstrona</p>\n' > czyste/podstrona/index.html
cat > serwer-statusow.py <<'EOF'
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Obsluga(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/ok":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
        elif self.path == "/przeniesiona":
            self.send_response(301)
            self.send_header("Location", "/ok")
            self.end_headers()
        elif self.path == "/zabroniona":
            self.send_response(403)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    do_HEAD = do_GET

    def log_message(self, *argumenty):
        pass


HTTPServer(("127.0.0.1", int(sys.argv[1])), Obsluga).serve_forever()
EOF
echo "strony próbne gotowe: site/ czyste/ serwer-statusow.py"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `linkinator` · danaco-id-1090 · plik `scripts/strona-probna.sh`
