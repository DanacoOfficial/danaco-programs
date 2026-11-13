# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zrzut wyników 26 narzędzi serwerów MCP do porównania bajt w bajt przed i po zmianie (PW-01, krok A).

Użycie:
    python3 result_snapshot.py --write   zapisuje zrzuty do katalogu /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/snapshots/results/<serwer>/
    python3 result_snapshot.py           porównuje bieżące wyniki ze zrzutami i wypisuje różnice (kod 1 przy różnicach)

Każdy moduł serwera z `module_servers.MODULE_SERVERS` startuje jak w README, rozdział „Eksploatacja i utrzymanie” (`env -i`, PYTHONDONTWRITEBYTECODE=1, /usr/bin/python3 -I)
w ustalonym środowisku próbnym (katalog tymczasowy, dane z katalogu /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/snapshots/fixtures). Dla przypadku `CASES` zapisywany jest
pierwszy blok `text` odpowiedzi (`<narzędzie>-<nr>.txt`) oraz `isError` i typy bloków `content` (`<narzędzie>-<nr>.json`).
Normalizowane są wyłącznie fragmenty zmienne w czasie: czasy w milisekundach, daty ISO, katalog tymczasowy i adres lokalnego
serwera testowego.
"""
from __future__ import annotations

import argparse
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
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import module_servers  # noqa: E402

MCP = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "snapshots" / "fixtures"
RESULTS = Path(__file__).resolve().parent / "snapshots" / "results"
NEXUS_HOST = "danaco-nexus"
TIMEOUT_S = 60
LOCAL_WEB = "danaco-web-mcp+local"  # drugi proces serwera sieci z DANACO_CODE_CLI_TOOLS_WEB_LOCAL_ALLOWED=1


@dataclass
class Context:
    """Stan przebiegu jednego serwera: katalog tymczasowy, adres serwera HTTP i wyniki poprzednich wywołań."""
    tmp: str
    fixtures: str
    host: str = ""
    texts: dict[str, str] = field(default_factory=dict)

    def background_job(self) -> str:
        found = re.search(r"JOB (job-\d+)", self.texts.get("danaco_shell:background", ""))
        return found.group(1) if found else "job-0"

    def job_of(self, tag: str) -> str:
        found = re.search(r"JOB (job-\d+)", self.texts.get(f"danaco_shell:{tag}", ""))
        return found.group(1) if found else "job-0"


@dataclass
class Case:
    server: str
    tool: str
    args: dict[str, Any] | Callable[[Context], dict[str, Any]]
    tag: str = ""  # klucz zapamiętania tekstu wyniku w Context.texts
    only_nexus: bool = False


def shell_job(action: str, **extra: Any) -> Callable[[Context], dict[str, Any]]:
    return lambda ctx: {"action": action, "job_id": ctx.background_job(), **extra}


def programs_first(ctx: Context) -> dict[str, Any]:
    return {"name": "jq", "include_skill": False}


FX = "{FX}"
P, A, F, S, W, T = ("danaco-programs-mcp", "danaco-agents-mcp", "danaco-files-mcp", "danaco-shell-mcp", LOCAL_WEB, "danaco-tasks-mcp")
NOTE = f"{FX}/notes.ipynb"

CASES: list[Case] = [
    # programs
    Case(P, "danaco_programs_catalog", {}),
    Case(P, "danaco_programs_catalog", {"category": "devops"}),
    Case(P, "danaco_programs_catalog", {"category": "nieistniejaca"}),
    Case(P, "danaco_programs_search", {"query": "ffmpeg"}),
    Case(P, "danaco_programs_search", {}),
    Case(P, "danaco_programs_describe", programs_first),
    Case(P, "danaco_programs_describe", {}),
    Case(P, "danaco_vm_catalog", {}),
    Case(P, "danaco_vm_catalog", {"pool": "linux", "include_skill": False}),
    Case(P, "danaco_vm_catalog", {"pool": "nieistniejaca"}),
    Case(P, "danaco_programs_run", {"command": "echo ok", "timeout_s": 10}, only_nexus=True),
    Case(P, "danaco_programs_run", {"timeout_s": 10}),
    # agents
    Case(A, "danaco_agent_list", {}),
    Case(A, "danaco_agent_list", {"state": "nieistniejacy"}),
    Case(A, "danaco_agent_result", {"number": 999}),
    Case(A, "danaco_agent_result", {}),
    # files: danaco_read
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "offset": 10, "limit": 5}),
    Case(F, "danaco_read", {"offset": 1}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "limit": 3, "verbosity": "quiet"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "header_only": True}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.json", "json_path": "zagniezdzony.a"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/obraz.png"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "around": {"pattern": "wiersz 060", "context": 2}}),
    Case(F, "danaco_read", {"file_path": f"{FX}/sample_module.py", "syntax": "outline"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "limit": 2, "format": "json"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "limit": 2, "format": "markdown"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/sekret.env"}),
    # files: danaco_glob
    Case(F, "danaco_glob", {"pattern": "**/*.txt", "path": f"{FX}/drzewo"}),
    Case(F, "danaco_glob", {"path": f"{FX}/drzewo"}),
    Case(F, "danaco_glob", {"pattern": "**/*.txt", "path": f"{FX}/drzewo", "verbosity": "quiet"}),
    Case(F, "danaco_glob", {"pattern": "**/*.txt", "path": f"{FX}/drzewo", "count_only": True}),
    Case(F, "danaco_glob", {"pattern": "**/*", "path": f"{FX}/drzewo", "group_by": "ext"}),
    Case(F, "danaco_glob", {"pattern": "**/*", "path": f"{FX}/drzewo", "view": "tree"}),
    Case(F, "danaco_glob", {"pattern": "**/*.txt", "path": f"{FX}/drzewo", "format": "json"}),
    Case(F, "danaco_glob", {"pattern": "**/*.txt", "path": f"{FX}/drzewo", "format": "markdown"}),
    # files: danaco_grep
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "output_mode": "content"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "output_mode": "files_with_matches"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "output_mode": "count"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "count_by": "ext"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "adaptive": True}),
    Case(F, "danaco_grep", {"path": f"{FX}/drzewo"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "verbosity": "quiet"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "format": "json"}),
    Case(F, "danaco_grep", {"pattern": "wzorzec", "path": f"{FX}/drzewo", "sort": "path", "format": "markdown"}),
    # files: danaco_stat
    Case(F, "danaco_stat", {"paths": [f"{FX}/plik.txt", f"{FX}/drzewo", f"{FX}/brak.txt"]}),
    Case(F, "danaco_stat", {"paths": [f"{FX}/plik.txt"], "hash": True}),
    Case(F, "danaco_stat", {}),
    Case(F, "danaco_stat", {"paths": [f"{FX}/plik.txt"], "verbosity": "quiet"}),
    Case(F, "danaco_stat", {"paths": [f"{FX}/plik.txt"], "format": "json"}),
    Case(F, "danaco_stat", {"paths": [f"{FX}/plik.txt"], "format": "markdown"}),
    # files: danaco_write
    Case(F, "danaco_write", {"file_path": f"{FX}/nowy.txt", "content": "alfa\nbeta\ngamma\n", "mode": "create"}),
    Case(F, "danaco_write", {"file_path": f"{FX}/nowy.txt", "content": "alfa\nbeta\ngamma\n", "mode": "overwrite", "skip_if_identical": True}),
    Case(F, "danaco_write", {"file_path": f"{FX}/nowy.txt", "content": "zmieniona\n", "mode": "overwrite", "dry_run": True}),
    Case(F, "danaco_write", {"file_path": f"{FX}/zly.json", "content": "{niepoprawny", "validate": "reject"}),
    Case(F, "danaco_write", {"content": "bez sciezki"}),
    Case(F, "danaco_write", {"file_path": f"{FX}/cichy.txt", "content": "x\n", "verbosity": "quiet"}),
    # files: danaco_edit
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "old_string": "alfa", "new_string": "ALFA"}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "old_string": "t", "new_string": "T", "replace_all": True}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "old_string": "gamma", "new_string": "GAMMA", "dry_run": True}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "line_range": [2, 2], "new_string": "linia zastępcza"}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "edits": [{"old_string": "ALFA", "new_string": "alfa"}, {"old_string": "gamma", "new_string": "Gamma"}]}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "old_string": "nie ma takiego tekstu", "new_string": "x"}),
    Case(F, "danaco_edit", {"file_path": f"{FX}/nowy.txt", "old_string": "alfa", "new_string": "x", "verbosity": "quiet"}),
    # files: danaco_notebook_edit
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "read"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "read", "view": "outline"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "replace", "cell_id": "c2", "source": "x = 10\nprint(x)"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "insert", "index": 1, "cell_type": "markdown", "source": "wstawiona"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "export", "export_format": "py"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "read", "verbosity": "quiet"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "read", "format": "json"}),
    Case(F, "danaco_notebook_edit", {"file_path": NOTE, "action": "read", "format": "markdown"}),
    # shell
    Case(S, "danaco_shell", {"command": "printf 'a\\nb\\n'"}),
    Case(S, "danaco_shell", {"command": "exit 3"}),
    Case(S, "danaco_shell", {}),
    Case(S, "danaco_shell", {"command": "seq 1 200", "output": "head_tail", "max_output_chars": 300}),
    Case(S, "danaco_shell", {"command": "printf 'a\\nb\\n'", "verbosity": "quiet"}),
    Case(S, "danaco_shell", {"command": "printf 'a\\nb\\n'", "format": "json"}),
    Case(S, "danaco_shell", {"command": "printf 'a\\nb\\n'", "format": "markdown"}),
    Case(S, "danaco_shell", {"command": "sleep 0.2; echo tlo", "background": True}, tag="background"),
    Case(S, "danaco_shell_job", lambda ctx: {"action": "status", "job_id": ctx.background_job(), "wait_s": 10, "until": "exit"}),
    Case(S, "danaco_shell_job", shell_job("output")),
    Case(S, "danaco_shell_job", {"action": "list"}),
    Case(S, "danaco_shell_job", shell_job("stop")),
    Case(S, "danaco_shell_job", shell_job("status", verbosity="quiet")),
    Case(S, "danaco_shell_job", shell_job("status", format="json")),
    Case(S, "danaco_shell_job", shell_job("status", format="markdown")),
    Case(S, "danaco_shell_job", {"action": "status", "job_id": "job-9999"}),
    Case(S, "danaco_shell_job", {"action": "purge"}),
    # web
    Case("danaco-web-mcp", "danaco_web_fetch", {"url": "http://127.0.0.1:1/"}),
    Case("danaco-web-mcp", "danaco_web_fetch", {}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "result_format": "text"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "result_format": "links"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "result_format": "headings"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "result_format": "meta"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "method": "HEAD"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "result_format": "headers"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "verbosity": "quiet"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "format": "json"}),
    Case(W, "danaco_web_fetch", lambda ctx: {"url": f"http://{ctx.host}/page.html", "format": "markdown"}),
    # tasks
    Case(T, "danaco_task_create", {"subject": "Pierwsze zadanie", "description": "Opis pierwszego zadania."}),
    Case(T, "danaco_task_create", {"tasks": [{"subject": "Wsad A", "ref": "a"}, {"subject": "Wsad B", "ref": "b", "blockedBy": ["a"]},
                                             {"subject": "Wsad C", "ref": "c", "blockedBy": ["a", "b"]}]}),
    Case(T, "danaco_task_create", {"subject": "Pierwsze zadanie", "description": "Opis pierwszego zadania.", "dedupe": True}),
    Case(T, "danaco_task_create", {}),
    Case(T, "danaco_task_create", {"subject": "Ciche", "verbosity": "quiet"}),
    Case(T, "danaco_task_create", {"subject": "Json", "format": "json"}),
    Case(T, "danaco_task_create", {"subject": "Markdown", "format": "markdown"}),
    Case(T, "danaco_task_get", {"taskId": "1"}),
    Case(T, "danaco_task_get", {"taskId": "1", "history": "full"}),
    Case(T, "danaco_task_get", {"taskId": "3", "with_blockers": True}),
    Case(T, "danaco_task_get", {"taskId": "999"}),
    Case(T, "danaco_task_get", {"taskId": "1", "verbosity": "quiet"}),
    Case(T, "danaco_task_get", {"taskId": "1", "format": "json"}),
    Case(T, "danaco_task_get", {"taskId": "1", "format": "markdown"}),
    Case(T, "danaco_task_list", {}),
    Case(T, "danaco_task_list", {"view": "summary"}),
    Case(T, "danaco_task_list", {"view": "board"}),
    Case(T, "danaco_task_list", {"view": "tree"}),
    Case(T, "danaco_task_list", {"ready": True}),
    Case(T, "danaco_task_list", {"group_by": "status"}),
    Case(T, "danaco_task_list", {"status": "nieistniejacy"}),
    Case(T, "danaco_task_list", {"verbosity": "quiet"}),
    Case(T, "danaco_task_list", {"format": "json"}),
    Case(T, "danaco_task_list", {"format": "markdown"}),
    Case(T, "danaco_task_update", {"taskId": "1", "status": "in_progress"}),
    Case(T, "danaco_task_update", {"taskId": "1", "add_tags": ["wazne"]}),
    Case(T, "danaco_task_update", {"taskId": "2", "addBlockedBy": ["1"]}),
    Case(T, "danaco_task_update", {"taskId": "1", "subject": "Zmieniony temat", "expect_rev": 1}),
    Case(T, "danaco_task_update", {"taskId": "1", "priority": "high", "verbosity": "quiet"}),
    Case(T, "danaco_task_update", {"taskId": "1", "priority": "low", "format": "json"}),
    Case(T, "danaco_task_update", {"taskId": "1", "priority": "normal", "format": "markdown"}),
    Case(T, "danaco_task_update", {}),
    Case(T, "danaco_task_update", {"taskId": "3", "status": "deleted"}),
    Case(T, "danaco_report", {"action": "add", "items": [
        {"kind": "done", "text": "Pierwsza pozycja", "ref": "1"}, {"kind": "problem", "text": "Druga pozycja", "ref": "2"}]}),
    Case(T, "danaco_report", {"action": "show"}),
    Case(T, "danaco_report", {"action": "render"}),
    Case(T, "danaco_report", {"action": "stats"}),
    Case(T, "danaco_report", {"action": "config"}),
    Case(T, "danaco_report", {}),
    Case(T, "danaco_report", {"action": "show", "verbosity": "quiet"}),
    Case(T, "danaco_report", {"action": "show", "format": "json"}),
    Case(T, "danaco_report", {"action": "show", "format": "markdown"}),
    # nowe wartości enum (zrzuty dopisane po zmianie; istniejące zrzuty bez zmian)
    Case(F, "danaco_read", {"file_path": f"{FX}/sample_module.py", "syntax": "symbols"}),
    Case(F, "danaco_read", {"file_path": f"{FX}/plik.txt", "syntax": "symbols"}),
    # tasks: danaco_status; sekcja activity pomijana tam, gdzie wiersze dziennika niosą godzinę wywołania
    Case(T, "danaco_status", {"sections": ["tasks", "jobs", "agents", "results"]}),
    Case(T, "danaco_status", {"sections": ["jobs"]}),
    Case(T, "danaco_status", {"sections": ["activity"], "activity_lines": 0}),
    Case(T, "danaco_status", {"sections": ["x"]}),
    Case(T, "danaco_status", {"activity_lines": 51}),
    Case(T, "danaco_status", {"verbosity": "quiet"}),
    Case(T, "danaco_status", {"sections": ["tasks", "results"], "format": "json", "fields": ["tasks", "results"]}),
    Case(T, "danaco_status", {"sections": ["tasks", "jobs", "agents", "results"], "format": "markdown"}),
    Case(T, "danaco_status", {"sections": ["tasks"], "format": "compact"}),
    # danaco_shell: nowe pola progress_regex i notify (zrzuty dopisane po zmianie); tekst wyniku z nowym polem jest identyczny jak bez niego
    Case(S, "danaco_shell", {"command": "printf '10%%\\n50%%\\n'", "progress_regex": "(\\d+)%"}),
    Case(S, "danaco_shell", {"command": "echo x", "progress_regex": "("}),
    Case(S, "danaco_shell", {"command": "echo x", "notify": "none"}),
    Case(S, "danaco_shell", {"command": "true", "background": True, "notify": "error"}),
    Case(A, "danaco_agent_stop", {"number": 999}),
    Case(A, "danaco_agent_list", {"state": "error"}),
    Case(A, "danaco_agent_list", {"wait_s": 5}),
    Case(A, "danaco_agent_list", {"wait_s": 601}),
    # tasks: pole progress (wywołania z nowym polem; wiersze listy z paskiem postępu)
    Case(T, "danaco_task_create", {"subject": "Zadanie z postępem", "progress": 40}),
    Case(T, "danaco_task_list", {}),
    Case(T, "danaco_task_list", {"view": "summary"}),
    # tasks: danaco_task_list view=timeline (zadania próbne bez terminu due, więc jedna grupa „bez terminu”)
    Case(T, "danaco_task_list", {"view": "timeline"}),
    Case(T, "danaco_task_list", {"view": "timeline", "format": "json"}),
    Case(T, "danaco_task_list", {"view": "timeline", "format": "markdown"}),
    Case(T, "danaco_task_list", {"view": "timeline", "group_by": "status"}),
    # tasks: danaco_task_update z polem progress
    Case(T, "danaco_task_update", {"taskId": "1", "progress": 70}),
    Case(T, "danaco_task_update", {"taskId": "1", "progress": 101}),
    # tasks: danaco_report action=activity i action=export (wiersze dziennika niosą godzinę wywołania, więc tylko błędy i eksport)
    Case(T, "danaco_report", {"action": "activity", "statuses": ["x"]}),
    Case(T, "danaco_report", {"action": "show", "limit": 3}),
    Case(T, "danaco_report", {"action": "export", "export_format": "pdf"}),
    Case(T, "danaco_report", {"action": "export", "export_format": "md", "verbosity": "quiet"}),
    # danaco_shell_job: nowa akcja wait_any i pole progress_regex (zrzuty dopisane po zmianie)
    Case(S, "danaco_shell_job", {"action": "status", "wait_s": 10, "until": "exit"}),
    Case(S, "danaco_shell_job", {"action": "wait_any", "wait_s": 1}),
    Case(S, "danaco_shell", {"command": "sleep 20", "background": True}, tag="waiting"),
    Case(S, "danaco_shell_job", {"action": "wait_any"}),
    Case(S, "danaco_shell_job", {"action": "list", "progress_regex": "(\\d+)%"}),
    Case(S, "danaco_shell_job", {"action": "status", "progress_regex": "("}),
    Case(S, "danaco_shell_job", lambda ctx: {"action": "stop", "job_id": ctx.job_of("waiting")}),
    Case(S, "danaco_shell_job", {"action": "wait_any", "wait_s": 1, "format": "json"}),
]
TOOLS_LIST_SERVERS = ("danaco-agents-mcp",)  # danaco_agent_start uruchamia proces, więc zapisywany jest tylko `tools/list` serwera


def case_id(index: int) -> str:
    """Identyfikator przypadku `<narzędzie>-<nr>`; numer liczony w obrębie narzędzia, od 01."""
    case = CASES[index]
    number = sum(1 for other in CASES[:index + 1] if other.tool == case.tool)
    return f"{case.tool}-{number:02d}"


def case_server(case: Case) -> str:
    return case.server.removesuffix("+local")


def servers() -> list[tuple[str, str]]:
    """Moduły serwerów objęte zrzutami (nazwa, plik w tym katalogu).

    Od 8.11.2026 `servers.tsv` rejestruje jeden serwer `Danaco` (launcher `danaco-code-mcp.py`), więc moduły dawnych serwerów
    pochodzą z `module_servers.MODULE_SERVERS`; zrzuty dotyczą nadal ich kodu, uruchamianego bezpośrednio."""
    return list(module_servers.MODULE_SERVERS)


# -- normalizacja

TS_PATTERN = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:?\d\d)?")
HTTP_DATE = re.compile(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), \d\d (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4} \d\d:\d\d:\d\d GMT")


def normalize(text: str, ctx: Context) -> str:
    for path in sorted({ctx.tmp, os.path.realpath(ctx.tmp)}, key=len, reverse=True):
        text = text.replace(path, "<TMP>")
    if ctx.host:
        text = text.replace(ctx.host, "<HOST>")
    # etag jest skrótem treści, a treść zawiera ścieżkę katalogu tymczasowego (nazwa zależy od uruchomienia i konta) oraz adres serwera
    # próbnego (port losowy); stabilny skrót tekstu po normalizacji nie istnieje, więc wartość etag jest zastępowana znacznikiem.
    text = re.sub(r'(etag(?:=|":"|": "|: ))[0-9a-f]{12}\b', r"\1<ETAG>", text)
    text = re.sub(r"(OK insert |\] (?:markdown|code|raw) )[0-9a-f]{8}\b", r"\1<CELL>", text)  # identyfikator wstawionej komórki jest losowy
    text = re.sub(r'("id":")[0-9a-f]{8}(")', r"\1<CELL>\2", text)
    text = re.sub(r"\b\d{8}-\d{6}-[0-9a-f]{6}\b", "<RUN>", text)  # identyfikator zadania `danaco_programs_run` (data, godzina, losowy sufiks)
    text = re.sub(r"czas \d+(?:\.\d+)? s\b", "czas <N> s", text)
    text = re.sub(r"proces-\d+", "proces-<PID>", text)  # katalog zadań powłoki nosi numer procesu serwera
    text = re.sub(r'"usage":\{[^}]*\}', '"usage":{<USAGE>}', text)  # zużycie procesora i pamięci mierzone przez system
    text = re.sub(r'"(durationMs|ageSeconds|idleSeconds)":\d+', r'"\1":<N>', text)
    text = re.sub(r"\b(EXIT \d+) <?\d+(?:\.\d+)?s", r"\1 <DUR>", text)  # czas trwania w jednowierszowych potwierdzeniach powłoki
    text = re.sub(r"\bOK <?\d+(?:\.\d+)?s (\d+L)", r"OK <DUR> \1", text)
    text = re.sub(r"\b(DONE job-\d+ -?\d+) \d+(?:\.\d+)?s", r"\1 <DUR>", text)
    text = re.sub(r"\bundo=[0-9a-f]{8}\b", "undo=<ID>", text)  # identyfikator cofnięcia `danaco_edit` jest losowy
    text = re.sub(r'"mtime":\d+(?:\.\d+)?', '"mtime":<TS>', text)  # czas modyfikacji w sekundach epoki (format json)
    text = re.sub(r"\[\d+ ms\]", "[<N> ms]", text)
    text = re.sub(r"(?<![\w.])\d+(?:\.\d+)?ms\b", "<N>ms", text)
    text = HTTP_DATE.sub("<TS>", text)
    return TS_PATTERN.sub("<TS>", text)


def substitute(value: Any, ctx: Context) -> Any:
    if isinstance(value, str):
        return value.replace("{FX}", ctx.fixtures)
    if isinstance(value, list):
        return [substitute(item, ctx) for item in value]
    if isinstance(value, dict):
        return {key: substitute(item, ctx) for key, item in value.items()}
    return value


FIXED_MTIME = 1767225600  # 2026-01-01T00:00:00Z


def fix_times(root: Path) -> None:
    """Stały czas modyfikacji danych próbnych, by kolejność wyników (sortowanie po mtime) nie zależała od chwili uruchomienia."""
    for path in sorted(root.rglob("*"), reverse=True):
        os.utime(path, (FIXED_MTIME, FIXED_MTIME))
    os.utime(root, (FIXED_MTIME, FIXED_MTIME))


# -- serwer HTTP próbny

class QuietHandler(http.server.BaseHTTPRequestHandler):
    """Stała strona z fixtures; stałe nagłówki Date i Server, więc odpowiedź nie zależy od czasu."""
    page = b""

    def version_string(self) -> str:
        return "snapshot"

    def date_time_string(self, timestamp: float | None = None) -> str:
        return "Thu, 01 Jan 2026 00:00:00 GMT"

    def do_GET(self) -> None:  # noqa: N802 — nazwa wymagana przez http.server
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(self.page)))
        self.end_headers()
        self.wfile.write(self.page)

    def do_HEAD(self) -> None:  # noqa: N802
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(self.page)))
        self.end_headers()

    def log_message(self, *_args: Any) -> None:
        return


def start_http_server(page: bytes) -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = type("PageHandler", (QuietHandler,), {"page": page})
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"127.0.0.1:{httpd.server_address[1]}"


# -- proces serwera MCP

def build_catalog(root: Path) -> Path:
    catalog = root / "catalog"
    (catalog / "registry").mkdir(parents=True)
    (catalog / "skills").mkdir()
    (catalog / "registry" / "all.json").write_text(json.dumps({"tools": [
        {"command": "jq", "category": "data", "purpose": "filtruje JSON", "skill_optional": True},
        {"command": "ffmpeg9", "category": "video", "purpose": "koduje wideo", "skill_optional": True},
        {"command": "rsync", "category": "devops", "purpose": "synchronizuje katalogi", "skill_optional": True}]}), encoding="utf-8")
    (catalog / "categories.json").write_text(json.dumps({"data": "Dane.", "video": "Wideo.", "devops": "Serwery."}), encoding="utf-8")
    (catalog / "vms.json").write_text(json.dumps({"command": "danaco-vm", "queue": ["nexus"], "vms": {
        "linux": {"system": "Debian 13", "slots": 2, "description": "Linux."}}}), encoding="utf-8")
    return catalog


def server_environment(tmp: str, local_web: bool) -> dict[str, str]:
    assignment = Path(tmp) / "assignment.json"
    assignment.write_text(json.dumps({"categories": [], "programs": [], "all": True}), encoding="utf-8")
    env = {"PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": tmp, "DANACO_SESSION": tmp, "DANACO_CODE_CLI_TOOLS_CORE_RESULTS_DIR": f"{tmp}/activity",
           "DANACO_CODE_CLI_TOOLS_TASKS_DIR": f"{tmp}/tasks", "DANACO_CODE_CLI_TOOLS_SHELL_JOBS_DIR": f"{tmp}/jobs", "DANACO_CODE_CLI_TOOLS_FILES_STATE_DIR": f"{tmp}/state",
           "DANACO_CODE_CLI_TOOLS_CORE_AUDIT_FILE": f"{tmp}/audit.jsonl", "DANACO_CODE_CLI_TOOLS_CORE_CACHE_DIR": f"{tmp}/cache",
           "DANACO_CODE_CLI_TOOLS_WEB_FETCH_CACHE_TTL_S": "0", "DANACO_ASSIGNMENT": str(assignment),
           # Serwer programów: katalog wzorcowy w trybie local (jak w tools_list_snapshot.py), niezależny od żywego katalogu programów.
           "HOME": tmp, "DANACO_PROGRAMS_MODE": "local", "DANACO_CATALOG": str(build_catalog(Path(tmp))),
           "DANACO_EXCHANGE_DIR": str(Path(tmp) / "exchange")}
    (Path(tmp) / "exchange").mkdir(exist_ok=True)
    if local_web:
        env["DANACO_CODE_CLI_TOOLS_WEB_LOCAL_ALLOWED"] = "1"
    return env


class ServerProcess:
    """Proces serwera MCP po stdio; wywołania są sekwencyjne (jedno naraz), więc stan narzędzi jest deterministyczny."""

    def __init__(self, file: str, env: dict[str, str]) -> None:
        self.process = subprocess.Popen(["env", "-i", *[f"{key}={value}" for key, value in env.items()], "/usr/bin/python3", "-I", str(MCP / file)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                        cwd=env["TMPDIR"])  # katalog roboczy poza repozytorium: `danaco_programs_run` zapisuje wyniki w bieżącym katalogu
        self.next_id = 0
        self.request("initialize", {"protocolVersion": "2025-06-18"})
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            message["params"] = params
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        deadline = time.monotonic() + TIMEOUT_S
        while time.monotonic() < deadline:
            line = self.process.stdout.readline()
            if not line:
                break
            reply = json.loads(line)
            if reply.get("id") == self.next_id:
                return reply
        raise RuntimeError(f"Brak odpowiedzi serwera na {method}.")

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.kill()


def describe(reply: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Pierwszy blok `text` odpowiedzi oraz opis (`isError`, typy bloków `content`); błąd protokołu zapisuje się jako tekst JSON."""
    result = reply.get("result")
    if result is None:
        return json.dumps(reply.get("error"), ensure_ascii=False, sort_keys=True), {"isError": None, "content": [], "protocolError": True}
    blocks = result.get("content", [])
    text = next((block.get("text", "") for block in blocks if block.get("type") == "text"), "")
    return text, {"isError": result.get("isError"), "content": [block.get("type") for block in blocks]}


def run_cases(only_nexus_allowed: bool | None = None) -> tuple[dict[str, bytes], list[str]]:
    """Wykonuje `CASES`; zwraca zrzuty (ścieżka względem `results/` → bajty) i listę pominiętych przypadków z przyczyną."""
    snapshots: dict[str, bytes] = {}
    skipped: list[str] = []
    on_nexus = socket.gethostname() == NEXUS_HOST if only_nexus_allowed is None else only_nexus_allowed
    page = (FIXTURES / "page.html").read_bytes()
    httpd, host = start_http_server(page)
    try:
        with tempfile.TemporaryDirectory(prefix="result-snapshot-") as root:
            ctxs: dict[str, tuple[Context, ServerProcess]] = {}
            for name in dict.fromkeys(case.server for case in CASES):
                tmp = str(Path(root) / name.replace("+", "-"))
                os.makedirs(tmp)
                shutil.copytree(FIXTURES, Path(tmp) / "fx")
                fix_times(Path(tmp) / "fx")
                ctx = Context(tmp=tmp, fixtures=str(Path(tmp) / "fx"), host=host if name == LOCAL_WEB else "")
                file = dict(servers())[case_server(Case(name, "", {}))]
                ctxs[name] = (ctx, ServerProcess(file, server_environment(tmp, name == LOCAL_WEB)))
            try:
                for index, case in enumerate(CASES):
                    ident = case_id(index)
                    if case.only_nexus and not on_nexus:
                        skipped.append(f"{ident}: pominięto, host to nie {NEXUS_HOST}")
                        continue
                    ctx, process = ctxs[case.server]
                    args = substitute(case.args(ctx) if callable(case.args) else case.args, ctx)
                    text, info = describe(process.request("tools/call", {"name": case.tool, "arguments": args}))
                    text = normalize(text, ctx)
                    if case.tag:
                        ctx.texts[f"{case.tool}:{case.tag}"] = text
                    directory = case_server(case)
                    snapshots[f"{directory}/{ident}.txt"] = text.encode("utf-8")
                    snapshots[f"{directory}/{ident}.json"] = (json.dumps(info, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
                for name in TOOLS_LIST_SERVERS:
                    ctx, process = ctxs.get(name) or (None, None)
                    if process is None:
                        tmp = str(Path(root) / name)
                        os.makedirs(tmp)
                        ctx = Context(tmp=tmp, fixtures=tmp)
                        process = ServerProcess(dict(servers())[name], server_environment(tmp, False))
                        ctxs[name] = (ctx, process)
                    listing = process.request("tools/list")["result"]["tools"]
                    snapshots[f"{name}/tools_list.txt"] = (json.dumps(listing, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
            finally:
                for _ctx, process in ctxs.values():
                    process.close()
    finally:
        httpd.shutdown()
    return snapshots, skipped


def compare(snapshots: dict[str, bytes], names: set[str] | None = None, results: Path = RESULTS) -> list[str]:
    """Różnice (diff) między bieżącymi wynikami a zrzutami na dysku; puste, gdy zrzuty są identyczne bajt w bajt."""
    problems: list[str] = []
    for relative, current in sorted(snapshots.items()):
        if names is not None and relative not in names:
            continue
        path = results / relative
        if not path.exists():
            problems.append(f"{relative}: brak zrzutu")
            continue
        stored = path.read_bytes()
        if stored != current:
            diff = difflib.unified_diff(stored.decode("utf-8", "replace").splitlines(), current.decode("utf-8", "replace").splitlines(),
                                        "zrzut", "bieżący", lineterm="")
            problems.append(f"{relative}:\n" + "\n".join(diff))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="zapisz zrzuty zamiast porównywać")
    parser.add_argument("--results-dir", default=str(RESULTS), help="katalog zrzutów (domyślnie snapshots/results obok tego pliku)")
    arguments = parser.parse_args()
    results = Path(arguments.results_dir)
    snapshots, skipped = run_cases()
    for line in skipped:
        print(f"POMINIĘTO {line}")
    if arguments.write:
        if results.exists():
            shutil.rmtree(results)
        for relative, data in snapshots.items():
            target = results / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        print(f"Zapisano {len(snapshots)} plików w {results}")
        return 0
    problems = compare(snapshots, results=results)
    for problem in problems:
        print(problem)
    print(f"Różnic: {len(problems)} z {len(snapshots)} plików")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
