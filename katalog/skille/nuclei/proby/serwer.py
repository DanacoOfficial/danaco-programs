import http.server


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Server', 'NexusTestApp/1.3.0-dev')
            self.send_header('X-Powered-By', 'NexusFramework')
            self.end_headers()
            self.wfile.write(b'<html><body>Nexus test app</body></html>')
        elif self.path == '/.env':
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'DB_PASSWORD=sekret123\nAPP_KEY=abc\n')
        elif self.path == '/admin/config.json':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"debug": true, "version": "1.3.0-dev"}')
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        pass


http.server.HTTPServer(('127.0.0.1', 8899), Handler).serve_forever()
