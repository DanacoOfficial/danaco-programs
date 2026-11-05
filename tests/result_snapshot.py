# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zrzut tekstu wyników narzędzi wszystkich serwerów z `servers.tsv` do porównania bajt w bajt przed i po zmianie (PW-01, krok A).

Użycie:
    python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/result_snapshot.py --write
        zapisuje zrzuty w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/snapshots/results/<serwer>/<narzędzie>-<nr>.txt`
        i `.json`
    python3 /danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/result_snapshot.py
        porównuje wynik bieżącego kodu ze zrzutami i wypisuje różnice (kod wyjścia 1 przy różnicach)

Każdy serwer startuje jak w README rozdz. 8 (`env -i`, `PYTHONDONTWRITEBYTECODE=1`, `/usr/bin/python3 -I`) z ustalonym środowiskiem
próbnym i wykonuje listę `CASES` po kolei w jednym procesie (stan między wywołaniami zachowany). Zapisywany jest pierwszy blok `text`
odpowiedzi (`….txt`) oraz `isError` i typy bloków `content` (`….json`). Normalizowane są wyłącznie fragmenty zmienne w czasie:
czasy `[<n> ms]` i `<n>ms`, daty ISO, znaczniki czasu w nazwach plików, ścieżka katalogu tymczasowego (`<TMP>`) i port serwera
próbnego. Dane wejściowe leżą w `/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/snapshots/fixtures/` i są kopiowane do katalogu tymczasowego ze stałym czasem modyfikacji.
"""
from __future__ import annotations

import difflib
import http.server
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
MCP = Path(__file__).resolve().parents[1]
SNAPSHOTS = MCP / "tests" / "snapshots"
FIXTURES = SNAPSHOTS / "fixtures"
RESULTS = SNAPSHOTS / "results"
PYTHON = "/usr/bin/python3"
NEXUS = "danaco-nexus"
FIXED_MTIME = 1_700_000_000
CALL_TIMEOUT_S = 90

CATALOG_PROGRAM = "jq"  # pierwszy program katalogu próbnego (tools_list_snapshot.build_catalog)
LIST_TOOLS = "@tools/list"  # zamiast wywołania: zrzut listy narzędzi serwera


def case(server: str, tool: str, args: dict[str, Any] | None = None, *, env: dict[str, str] | None = None, wait: float = 0.0,
         host: str = "") -> dict[str, Any]:
    """Jedno wywołanie wzorcowe; `{FX}` w napisach = kopia danych próbnych, `{TMP}` = katalog tymczasowy, `{URL}` = serwer HTTP próbny."""
    return {"server": server, "tool": tool, "args": args or {}, "env": env or {}, "wait": wait, "host": host}


def _files() -> list[dict[str, Any]]:
    f = "files"
    read = "danaco_read"
    return [
        case(f, read, {"file_path": "{FX}/plik.txt"}),
        case(f, read, {}),
        case(f, read, {"file_path": "{FX}/plik.txt", "verbosity": "quiet"}),
        case(f, read, {"file_path": "{FX}/plik.txt", "format": "json", "limit": 3}),
        case(f, read, {"file_path": "{FX}/plik.txt", "format": "markdown", "limit": 3}),
        case(f, read, {"file_path": "{FX}/plik.txt", "offset": 10, "limit": 5}),
        case(f, read, {"file_path": "{FX}/plik.txt", "header_only": True}),
        case(f, read, {"file_path": "{FX}/plik.json", "json_path": "lista"}),
        case(f, read, {"file_path": "{FX}/obraz.png"}),
        case(f, read, {"file_path": "{FX}/plik.txt", "around": {"pattern": "wiersz 060", "context": 2}}),
        case(f, read, {"file_path": "{FX}/module.py", "syntax": "outline"}),
        case(f, read, {"file_path": "{FX}/nie-ma.txt"}),
        case(f, read, {"file_path": "{FX}/sekret.env"}),
        case(f, read, {"file_path": "{FX}/plik.txt", "limit": 2, "verbosity": "verbose"}),
        case(f, "danaco_glob", {"pattern": "**/*.txt", "path": "{FX}/drzewo", "sort": "name"}),
        case(f, "danaco_glob", {}),
        case(f, "danaco_glob", {"pattern": "**/*.txt", "path": "{FX}/drzewo", "verbosity": "quiet"}),
        case(f, "danaco_glob", {"pattern": "**/*", "path": "{FX}/drzewo", "sort": "name", "format": "json"}),
        case(f, "danaco_glob", {"pattern": "**/*", "path": "{FX}/drzewo", "sort": "name", "format": "markdown"}),
        case(f, "danaco_glob", {"pattern": "**/*.txt", "path": "{FX}/drzewo", "count_only": True}),
        case(f, "danaco_glob", {"pattern": "**/*", "path": "{FX}/drzewo", "group_by": "ext", "sort": "name"}),
        case(f, "danaco_glob", {"pattern": "**/*", "path": "{FX}/drzewo", "view": "tree", "sort": "name"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "output_mode": "content", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "output_mode": "files_with_matches", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "output_mode": "count", "sort": "path"}),
        case(f, "danaco_grep", {}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "verbosity": "quiet", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "format": "json", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "format": "markdown", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}/drzewo", "count_by": "ext", "sort": "path"}),
        case(f, "danaco_grep", {"pattern": "wzorzec", "path": "{FX}", "adaptive": True, "sort": "path"}),
        case(f, "danaco_stat", {"paths": ["{FX}/plik.txt", "{FX}/drzewo", "{FX}/nie-ma.txt"]}),
        case(f, "danaco_stat", {}),
        case(f, "danaco_stat", {"paths": ["{FX}/plik.txt"], "verbosity": "quiet"}),
        case(f, "danaco_stat", {"paths": ["{FX}/plik.txt"], "format": "json"}),
        case(f, "danaco_stat", {"paths": ["{FX}/plik.txt"], "hash": True}),
        case(f, "danaco_write", {"file_path": "{TMP}/work/nowy.txt", "content": "pierwszy\ndrugi\n", "mode": "create", "mkdir_parents": True}),
        case(f, "danaco_write", {}),
        case(f, "danaco_write", {"file_path": "{TMP}/work/nowy.txt", "content": "pierwszy\ndrugi\n", "mode": "overwrite",
                                 "skip_if_identical": True, "verbosity": "quiet"}),
        case(f, "danaco_write", {"file_path": "{TMP}/work/nowy.txt", "content": "zmieniony\n", "mode": "overwrite", "dry_run": True}),
        case(f, "danaco_write", {"file_path": "{TMP}/work/zly.json", "content": "{niepoprawny", "validate": "reject", "mkdir_parents": True}),
        case(f, "danaco_write", {"file_path": "{TMP}/work/edytuj.txt", "content": "jeden\ndwa\ntrzy\ndwa\ncztery\n", "mkdir_parents": True}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "old_string": "jeden", "new_string": "raz"}),
        case(f, "danaco_edit", {}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "old_string": "dwa", "new_string": "2", "replace_all": True,
                                "verbosity": "quiet"}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "old_string": "trzy", "new_string": "3", "dry_run": True}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "new_string": "4", "line_range": [5, 5]}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "edits": [{"old_string": "raz", "new_string": "1"},
                                                                             {"old_string": "trzy", "new_string": "III"}]}),
        case(f, "danaco_edit", {"file_path": "{TMP}/work/edytuj.txt", "old_string": "nie ma takiego tekstu", "new_string": "x"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "read"}),
        case(f, "danaco_notebook_edit", {}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "read", "verbosity": "quiet"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "read", "format": "json"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "read", "format": "markdown"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "read", "view": "outline"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "replace", "cell_id": "c3", "source": "print('zmiana')"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "insert", "index": 1, "cell_type": "markdown",
                                         "source": "wstawiona"}),
        case(f, "danaco_notebook_edit", {"file_path": "{FX}/notes.ipynb", "action": "export", "export_format": "py"}),
    ]


def _shell() -> list[dict[str, Any]]:
    s, job = "shell", "danaco_shell_job"
    return [
        case(s, "danaco_shell", {"command": "printf 'a\\nb\\n'"}),
        case(s, "danaco_shell", {}),
        case(s, "danaco_shell", {"command": "printf 'a\\nb\\n'", "verbosity": "quiet"}),
        case(s, "danaco_shell", {"command": "printf 'a\\nb\\n'", "format": "json"}),
        case(s, "danaco_shell", {"command": "printf 'a\\nb\\n'", "format": "markdown"}),
        case(s, "danaco_shell", {"command": "exit 3"}),
        case(s, "danaco_shell", {"command": "seq 1 200", "output": "head_tail", "max_output_chars": 300}),
        case(s, "danaco_shell", {"command": "sleep 0.2; echo tlo", "background": True}),
        case(s, job, {"action": "status", "job_id": "job-7"}, wait=1.0),
        case(s, job, {}),
        case(s, job, {"action": "output", "job_id": "job-7", "verbosity": "quiet"}),
        case(s, job, {"action": "output", "job_id": "job-7", "format": "json"}),
        case(s, job, {"action": "output", "job_id": "job-7", "format": "markdown"}),
        case(s, job, {"action": "list"}),
        case(s, job, {"action": "stop", "job_id": "job-7"}),
        case(s, job, {"action": "purge"}),
    ]


def _web() -> list[dict[str, Any]]:
    w, local = "web", {"DCC_TOOLS_WEB_LOCAL_ALLOWED": "1"}
    return [
        case(w, "danaco_web_fetch", {"url": "http://127.0.0.1:1/"}),
        case(w, "danaco_web_fetch", {}),
        case(w, "danaco_web_fetch", {"url": "http://127.0.0.1:1/", "verbosity": "quiet"}),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "verbosity": "quiet"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "format": "json"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "format": "markdown"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "markdown"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "text"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "links"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "headings"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "meta"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "method": "HEAD"}, env=local),
        case(w, "danaco_web_fetch", {"url": "{URL}/page.html", "result_format": "headers"}, env=local),
    ]


def _tasks() -> list[dict[str, Any]]:
    t = "tasks"
    return [
        case(t, "danaco_task_create", {"subject": "Pierwsze zadanie", "description": "Opis pierwszego zadania.", "ref": "r1"}),
        case(t, "danaco_task_create", {}),
        case(t, "danaco_task_create", {"subject": "Zadanie ciche", "verbosity": "quiet", "ref": "rq"}),
        case(t, "danaco_task_create", {"subject": "Zadanie json", "format": "json", "ref": "rj"}),
        case(t, "danaco_task_create", {"subject": "Zadanie markdown", "format": "markdown", "ref": "rm"}),
        case(t, "danaco_task_create", {"tasks": [{"subject": "Wsad A", "ref": "a"}, {"subject": "Wsad B", "ref": "b", "blockedBy": ["a"]},
                                                 {"subject": "Wsad C", "ref": "c", "blockedBy": ["a", "b"]}]}),
        case(t, "danaco_task_create", {"subject": "Pierwsze zadanie", "description": "Opis pierwszego zadania.", "dedupe": True}),
        case(t, "danaco_task_get", {"taskId": "1"}),
        case(t, "danaco_task_get", {}),
        case(t, "danaco_task_get", {"taskId": "1", "verbosity": "quiet"}),
        case(t, "danaco_task_get", {"taskId": "1", "format": "json"}),
        case(t, "danaco_task_get", {"taskId": "1", "format": "markdown"}),
        case(t, "danaco_task_get", {"taskId": "1", "history": "full"}),
        case(t, "danaco_task_get", {"taskId": "7", "with_blockers": True}),
        case(t, "danaco_task_list", {}),
        case(t, "danaco_task_list", {"status": "bledny"}),
        case(t, "danaco_task_list", {"verbosity": "quiet"}),
        case(t, "danaco_task_list", {"format": "json"}),
        case(t, "danaco_task_list", {"format": "markdown"}),
        case(t, "danaco_task_list", {"view": "summary"}),
        case(t, "danaco_task_list", {"view": "board"}),
        case(t, "danaco_task_list", {"view": "tree"}),
        case(t, "danaco_task_list", {"ready": True}),
        case(t, "danaco_task_list", {"group_by": "status"}),
        case(t, "danaco_task_update", {"taskId": "1", "status": "in_progress"}),
        case(t, "danaco_task_update", {}),
        case(t, "danaco_task_update", {"taskId": "2", "add_tags": ["x", "y"], "verbosity": "quiet"}),
        case(t, "danaco_task_update", {"taskId": "2", "priority": "high", "format": "json"}),
        case(t, "danaco_task_update", {"taskId": "2", "priority": "low", "format": "markdown"}),
        case(t, "danaco_task_update", {"taskId": "3", "addBlockedBy": ["1"]}),
        case(t, "danaco_task_update", {"taskId": "1", "status": "completed", "expect_rev": 99}),
        case(t, "danaco_task_update", {"taskId": "4", "status": "deleted"}),
        case(t, "danaco_report", {"action": "add", "items": [{"kind": "done", "text": "Pozycja pierwsza"},
                                                             {"kind": "next", "text": "Pozycja druga", "ref": "r1"}]}),
        case(t, "danaco_report", {}),
        case(t, "danaco_report", {"action": "add", "items": [{"kind": "decision", "text": "Pozycja cicha"}], "verbosity": "quiet"}),
        case(t, "danaco_report", {"action": "show", "format": "json"}),
        case(t, "danaco_report", {"action": "show", "format": "markdown"}),
        case(t, "danaco_report", {"action": "show"}),
        case(t, "danaco_report", {"action": "render"}),
        case(t, "danaco_report", {"action": "stats"}),
        case(t, "danaco_report", {"action": "config"}),
    ]


def _agents() -> list[dict[str, Any]]:
    a = "agents"
    return [
        case(a, LIST_TOOLS),
        case(a, "danaco_agent_list", {}),
        case(a, "danaco_agent_list", {"state": "working"}),
        case(a, "danaco_agent_result", {"number": 999}),
        case(a, "danaco_agent_result", {}),
    ]


def _programs() -> list[dict[str, Any]]:
    p = "programs"
    return [
        case(p, "danaco_programs_catalog", {}),
        case(p, "danaco_programs_catalog", {"category": "devops"}),
        case(p, "danaco_programs_catalog", {"category": "data"}),
        case(p, "danaco_programs_catalog", {"category": "nieznana"}),
        case(p, "danaco_programs_search", {"query": "ffmpeg"}),
        case(p, "danaco_programs_search", {}),
        case(p, "danaco_programs_describe", {"name": CATALOG_PROGRAM, "include_skill": False}),
        case(p, "danaco_programs_describe", {}),
        case(p, "danaco_vm_catalog", {}),
        case(p, "danaco_vm_catalog", {"pool": "linux", "include_skill": False}),
        case(p, "danaco_programs_run", {"command": "echo ok", "timeout_s": 10}, host=NEXUS),
        case(p, "danaco_programs_run", {}),
    ]


CASES: list[dict[str, Any]] = [*_programs(), *_agents(), *_files(), *_shell(), *_web(), *_tasks()]
SERVERS = {"programs": "danaco-programs-mcp.py", "agents": "danaco-agents-mcp.py", "files": "danaco-files-mcp.py",
           "shell": "danaco-shell-mcp.py", "web": "danaco-web-mcp.py", "tasks": "danaco-tasks-mcp.py"}


def case_ids() -> list[str]:
    """Identyfikatory `<serwer>/<narzędzie>-<nr>` w kolejności `CASES` (numer liczony osobno dla każdego narzędzia)."""
    counters: dict[tuple[str, str], int] = {}
    ids = []
    for item in CASES:
        key = (item["server"], item["tool"].lstrip("@").replace("/", "-"))
        counters[key] = counters.get(key, 0) + 1
        ids.append(f"{key[0]}/{key[1]}-{counters[key]}")
    return ids


# -- normalizacja
_NORMALIZERS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\[\d+ ms\]"), "[<n> ms]"),
    (re.compile(r"(?<![\w.])\d+ms\b"), "<n>ms"),
    (re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?"), "<TS>"),
    (re.compile(r"\d{8}-\d{6}-[0-9a-f]{6}"), "<STAMP>"),
    (re.compile(r"127\.0\.0\.1:\d{2,5}"), "127.0.0.1:<PORT>"),
    (re.compile(r"czas \d+(?:\.\d+)? s"), "czas <n> s"),
    (re.compile(r'"durationMs":\d+'), '"durationMs":<n>'),
    (re.compile(r'"user_s":[\d.]+,"system_s":[\d.]+,"maxrss_kb":\d+'), '"user_s":<n>,"system_s":<n>,"maxrss_kb":<n>'),
    (re.compile(r"elapsed_s=[\d.]+"), "elapsed_s=<n>"),
    (re.compile(r"^date: .* GMT$", re.MULTILINE), "date: <TS>"),
    (re.compile(r"undo=[0-9a-f]{8}"), "undo=<ID>"),
    (re.compile(r"^OK insert [0-9a-f]{8}$", re.MULTILINE), "OK insert <ID>"),
    # etag jest skrótem treści, w której występuje losowa nazwa katalogu tymczasowego (niestabilność wykazana w kroku A) — skrót normalizowany
    (re.compile(r"etag=[0-9a-f]{12}"), "etag=<ETAG>"),
    (re.compile(r'"etag":"[0-9a-f]{12}"'), '"etag":"<ETAG>"'),
    (re.compile(r"^= [0-9a-f]{12}", re.MULTILINE), "= <ETAG>"),
]


def normalize(text: str, tmp: str) -> str:
    text = text.replace(tmp, "<TMP>")
    for pattern, replacement in _NORMALIZERS:
        text = pattern.sub(replacement, text)
    return text


# -- środowisko próbne
def _fill(value: Any, mapping: dict[str, str]) -> Any:
    if isinstance(value, str):
        for key, replacement in mapping.items():
            value = value.replace(key, replacement)
        return value
    if isinstance(value, list):
        return [_fill(item, mapping) for item in value]
    if isinstance(value, dict):
        return {key: _fill(item, mapping) for key, item in value.items()}
    return value


def _prepare(tmp: Path) -> Path:
    """Kopia danych próbnych z ustalonym czasem modyfikacji i plik przydziału programów."""
    target = tmp / "fx"
    shutil.copytree(FIXTURES, target)
    for path in [target, *target.rglob("*")]:
        os.utime(path, (FIXED_MTIME, FIXED_MTIME))
    (tmp / "assignment.json").write_text(json.dumps({"categories": [], "programs": [], "all": True}), encoding="utf-8")
    return target


def _catalog(tmp: Path) -> Path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import tools_list_snapshot
    finally:
        sys.path.pop(0)
    root = tmp / "catalog-root"
    return root / "catalog" if root.is_dir() else tools_list_snapshot.build_catalog(root)


def server_env(tmp: Path, extra: dict[str, str]) -> dict[str, str]:
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(tmp), "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(tmp),
           "DANACO_SESSION": str(tmp), "CLAUDE_CODE_SESSION_ID": "snapshot-session",
           "DCC_TOOLS_CORE_RESULTS_DIR": str(tmp / "activity"), "DCC_TOOLS_TASKS_DIR": str(tmp / "tasks"),
           "DCC_TOOLS_SHELL_JOBS_DIR": str(tmp / "jobs"), "DCC_TOOLS_FILES_STATE_DIR": str(tmp / "state"),
           "DCC_TOOLS_CORE_AUDIT_FILE": str(tmp / "audit.jsonl"), "DCC_TOOLS_CORE_CACHE_DIR": str(tmp / "cache"),
           "DCC_TOOLS_WEB_FETCH_CACHE_TTL_S": "0", "DANACO_ASSIGNMENT": str(tmp / "assignment.json"),
           "DANACO_PROGRAMS_MODE": "local", "DANACO_CATALOG": str(_catalog(tmp)), "DANACO_EXCHANGE_DIR": str(tmp / "exchange")}
    (tmp / "exchange").mkdir(exist_ok=True)
    env.update(extra)
    return env


class Page(http.server.BaseHTTPRequestHandler):
    """Stała strona próbna z pliku `page.html` danych próbnych."""

    def log_message(self, *args: Any) -> None:
        pass

    def do_GET(self) -> None:
        self._reply(self.path.lstrip("/") == "page.html")

    def do_HEAD(self) -> None:
        self._reply(self.path.lstrip("/") == "page.html", head=True)

    def _reply(self, found: bool, head: bool = False) -> None:
        body = (FIXTURES / "page.html").read_bytes() if found else b"brak"
        self.send_response(200 if found else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not head:
            self.wfile.write(body)


class Session:
    """Proces serwera MCP po stdio: wywołania sekwencyjne, odpowiedź czytana do `id` wywołania."""

    def __init__(self, server: str, env: dict[str, str]) -> None:
        self.proc = subprocess.Popen([PYTHON, "-I", str(MCP / SERVERS[server])], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, env=env, text=True, encoding="utf-8",
                                     cwd=env["TMPDIR"])  # pliki wyników zadań programów powstają w katalogu roboczym serwera
        self.next_id = 1
        self.request("initialize", {"protocolVersion": "2025-06-18"})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, message: dict[str, Any]) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        ident, self.next_id = self.next_id, self.next_id + 1
        self.send({"jsonrpc": "2.0", "id": ident, "method": method, "params": params})
        assert self.proc.stdout is not None
        deadline = time.monotonic() + CALL_TIMEOUT_S
        while time.monotonic() < deadline:
            line = self.proc.stdout.readline()
            if not line:
                break
            message = json.loads(line)
            if message.get("id") == ident:
                return message
        raise RuntimeError(f"brak odpowiedzi serwera na {method}")

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        try:
            self.proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def _record(message: dict[str, Any], tool: str) -> tuple[str, dict[str, Any]]:
    if tool == LIST_TOOLS:
        return json.dumps(message["result"]["tools"], ensure_ascii=False, indent=1) + "\n", {"isError": False, "blocks": []}
    if "error" in message:
        return json.dumps(message["error"], ensure_ascii=False, sort_keys=True), {"isError": True, "blocks": ["jsonrpc-error"]}
    result = message["result"]
    blocks = result.get("content", [])
    first = next((b.get("text", "") for b in blocks if b.get("type") == "text"), "")
    return first, {"isError": bool(result.get("isError")), "blocks": [b.get("type") for b in blocks]}


def run_all() -> dict[str, tuple[str, dict[str, Any]]]:
    """Wykonuje wszystkie `CASES`; zwraca {identyfikator: (tekst znormalizowany, {isError, blocks})} bez przypadków pominiętych na tym hoście."""
    produced: dict[str, tuple[str, dict[str, Any]]] = {}
    ids = case_ids()
    with tempfile.TemporaryDirectory(prefix="result-snapshot-") as raw:
        tmp = Path(os.path.realpath(raw))
        fixtures = _prepare(tmp)
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        mapping = {"{FX}": str(fixtures), "{TMP}": str(tmp), "{URL}": f"http://127.0.0.1:{httpd.server_address[1]}"}
        session: Session | None = None
        key: tuple[str, tuple[tuple[str, str], ...]] | None = None
        try:
            for ident, item in zip(ids, CASES, strict=True):
                if item["host"] and socket.gethostname() != item["host"]:
                    continue
                wanted = (item["server"], tuple(sorted(item["env"].items())))
                if wanted != key:
                    if session:
                        session.close()
                    session, key = Session(item["server"], server_env(tmp, item["env"])), wanted
                if item["wait"]:
                    time.sleep(item["wait"])
                if item["tool"] == LIST_TOOLS:
                    message = session.request("tools/list", {})  # type: ignore[union-attr]
                else:
                    message = session.request("tools/call", {"name": item["tool"], "arguments": _fill(item["args"], mapping)})  # type: ignore[union-attr]
                text, meta = _record(message, item["tool"])
                produced[ident] = (normalize(text, str(tmp)), meta)
        finally:
            if session:
                session.close()
            httpd.shutdown()
    return produced


def _paths(ident: str) -> tuple[Path, Path]:
    return RESULTS / f"{ident}.txt", RESULTS / f"{ident}.json"


def meta_text(meta: dict[str, Any]) -> str:
    return json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def write(produced: dict[str, tuple[str, dict[str, Any]]]) -> None:
    for stale in RESULTS.rglob("*") if RESULTS.is_dir() else ():
        if stale.is_file() and stale.relative_to(RESULTS).with_suffix("").as_posix() not in produced:
            stale.unlink()  # zrzut nieistniejącego już przypadku
    for ident, (text, meta) in produced.items():
        txt, js = _paths(ident)
        txt.parent.mkdir(parents=True, exist_ok=True)
        txt.write_text(text, encoding="utf-8")
        js.write_text(meta_text(meta), encoding="utf-8")


def compare(produced: dict[str, tuple[str, dict[str, Any]]]) -> list[str]:
    """Różnice (unified diff) między zrzutami a bieżącym wynikiem; pusta lista = zgodne."""
    problems: list[str] = []
    for ident, (text, meta) in produced.items():
        txt, js = _paths(ident)
        for path, current in ((txt, text), (js, meta_text(meta))):
            if not path.is_file():
                problems.append(f"brak zrzutu {path.relative_to(MCP)}")
                continue
            stored = path.read_text(encoding="utf-8")
            if stored != current:
                problems.append("".join(difflib.unified_diff(stored.splitlines(True), current.splitlines(True),
                                                             f"zrzut/{path.name}", f"bieżący/{path.name}")))
    return problems


if __name__ == "__main__":
    outcome = run_all()
    if "--write" in sys.argv[1:]:
        write(outcome)
        print(f"zapisano {len(outcome)} zrzutów w {RESULTS}")
        sys.exit(0)
    found = compare(outcome)
    print("\n".join(found) if found else f"zgodne: {len(outcome)} przypadków")
    sys.exit(1 if found else 0)
