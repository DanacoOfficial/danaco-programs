# Cel probny do testow szablonow nuclei: serwer jak aplikacja SPA (200 i HTML dla kazdej sciezki),
# prawdziwy sekret tylko pod /.env-prawdziwy, naglowki z wersjami. Tylko 127.0.0.1, port z puli zadania.
# Uruchom: python3 cel-probny-spa.py >/dev/null 2>&1 &  (zmien 13190 na swoj port)
import http.server
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/.env-prawdziwy':
            b=b'APP_KEY=base64:abc\nDB_PASSWORD=x\n'; ct='text/plain'
        else:
            b=b'<!doctype html><html><head><title>Sklep</title></head><body><div id="app"></div></body></html>'; ct='text/html'
        self.send_response(200); self.send_header('Content-Type',ct); self.send_header('Server','nginx/1.18.0'); self.send_header('X-Powered-By','PHP/7.4.3'); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',13190),H).serve_forever()
