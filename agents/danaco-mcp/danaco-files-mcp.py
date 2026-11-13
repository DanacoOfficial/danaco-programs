#!/usr/bin/env python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP „danaco-files-mcp”: własne narzędzia plikowe Danaco (stdio, JSON-RPC 2.0, tylko biblioteka standardowa).

Protokół, filtr konta, pola wspólne i render wyniku zapewnia `mcp_core.py`; narzędzia pochodzą z modułów z listy `TOOL_MODULES`.
Każdy moduł udostępnia `tool_specs() -> {nazwa: ToolSpec}`. Moduł `files_write_tools` jest opcjonalny: gdy go brak, serwer
udostępnia wyłącznie narzędzia odczytu.

Zmienne: `DANACO_CODE_CLI_TOOLS_FILES_ENABLED` (głowa grupy; 0 = obszar wyłączony) i członkowie `DANACO_CODE_CLI_TOOLS_FILES_*`.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import mcp_core as core

VERSION = "1.0.0"
TOOL_MODULES = ["files_read_tools", "files_write_tools"]
OPTIONAL_MODULES = {"files_write_tools"}
INSTRUCTIONS = (
    "Narzędzia plikowe Danaco. Do odczytu plików (tekst, obrazy, PDF, notebooki) służy danaco_read, do szukania plików po nazwie "
    "danaco_glob, do szukania treści danaco_grep, do metadanych wielu ścieżek danaco_stat. Podstawowe parametry to file_path, "
    "offset, limit, pattern, path, glob i output_mode. Ścieżki chronione (sekrety, klucze) są "
    "odrzucane. Duże wyniki są stronicowane: kolejną stronę zwraca cursor albo offset z końcowego wiersza wyniku."
)
_LOADED: dict | None = None


def load_tools() -> dict:
    """Narzędzia ze wszystkich modułów z TOOL_MODULES; brak modułu opcjonalnego nie jest błędem."""
    global _LOADED
    if _LOADED is not None:
        return _LOADED
    tools: dict = {}
    for module_name in TOOL_MODULES:
        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError as error:
            if module_name in OPTIONAL_MODULES and error.name == module_name:
                continue
            raise
        for name, spec in module.tool_specs().items():
            if name in tools:
                raise RuntimeError(f"Narzędzie {name} zarejestrowano w dwóch modułach.")
            tools[name] = spec
    _LOADED = tools
    return tools


SERVER = core.Server("danaco-files-mcp", VERSION, load_tools, INSTRUCTIONS, area="FILES")


def tools_list() -> list[dict]:
    return SERVER.tools_list()


def main() -> None:
    SERVER.serve()


if __name__ == "__main__":
    main()
