#!/usr/bin/env python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP (stdio) danaco-view-mcp: próba widoku MCP Apps w kliencie desktop (narzędzie danaco_view_probe, zasób ui://)."""
import json
import sys

VIEW_URI = "ui://danaco/view-probe.html"
VIEW_MIME = "text/html;profile=mcp-app"
VIEW_HTML = """<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Danaco — podgląd</title>
<style>body{font-family:system-ui,sans-serif;margin:12px;color:#1b1b1b}h1{font-size:15px;margin:0 0 8px}
li{margin:4px 0}.done{text-decoration:line-through;color:#7a7a7a}.now{font-weight:600}</style></head>
<body><h1>Danaco — plan agenta (widok próbny)</h1><ol>
<li class="done">Rozpoznanie klienta desktop</li><li class="done">Reguła 3 s dla Bash</li>
<li class="now">Widok MCP Apps w oknie klienta</li><li>Budowa narzędzi Danaco</li></ol></body></html>"""
TOOL = {
    "name": "danaco_view_probe",
    "description": "Pokazuje w oknie klienta próbny widok planu agenta Danaco (MCP Apps).",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    "_meta": {"ui": {"resourceUri": VIEW_URI}, "ui/resourceUri": VIEW_URI},
}


def reply(request_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": request_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def error(request_id, code, message):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}) + "\n")
    sys.stdout.flush()


def handle(message):
    method, request_id, params = message.get("method"), message.get("id"), message.get("params") or {}
    if request_id is None:
        return
    if method == "initialize":
        reply(request_id, {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                           "capabilities": {"tools": {}, "resources": {}},
                           "serverInfo": {"name": "danaco-view-mcp", "version": "0.1"}})
    elif method == "tools/list":
        reply(request_id, {"tools": [TOOL]})
    elif method == "tools/call":
        reply(request_id, {"content": [{"type": "text", "text": "Widok próbny planu agenta Danaco: 2 punkty wykonane, 1 w toku, 1 oczekuje."}],
                           "structuredContent": {"done": 2, "in_progress": 1, "pending": 1},
                           "_meta": {"ui": {"resourceUri": VIEW_URI}}})
    elif method == "resources/list":
        reply(request_id, {"resources": [{"uri": VIEW_URI, "name": "view-probe", "mimeType": VIEW_MIME}]})
    elif method == "resources/read":
        if params.get("uri") != VIEW_URI:
            error(request_id, -32002, "Nie ma takiego zasobu.")
        else:
            reply(request_id, {"contents": [{"uri": VIEW_URI, "mimeType": VIEW_MIME, "text": VIEW_HTML}]})
    elif method == "ping":
        reply(request_id, {})
    else:
        error(request_id, -32601, f"Nieznana metoda: {method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            handle(json.loads(line))
        except (ValueError, TypeError):
            continue


if __name__ == "__main__":
    main()
