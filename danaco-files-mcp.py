#!/usr/bin/env python3
"""Serwer MCP „danaco-files-mcp”: własne narzędzia plikowe Danaco (stdio, JSON-RPC 2.0, tylko biblioteka standardowa).

Cienki loader: protokół, filtr konta, pola wspólne i render wyniku zapewnia `mcp_core.py`; narzędzia pochodzą z modułów z listy
`TOOL_MODULES`. Każdy moduł udostępnia `tool_specs() -> {nazwa: ToolSpec}`. Moduł zapisu (`files_write_tools`, pakiet P3) może
nie istnieć — wtedy serwer udostępnia tylko narzędzia odczytu (`danaco_read`, `danaco_glob`, `danaco_grep`, `danaco_stat`).

Obrazy i strony PDF jako obrazy: narzędzie odczytu dokłada blok `image` MCP przez `files_read_tools.push_block`; ten loader dołącza go
do odpowiedzi wywołania (rdzeń zwraca dziś wyłącznie blok tekstowy — zgłoszone w raporcie pakietu P2 jako brakujący interfejs rdzenia
`ToolResult.blocks`; po jego dodaniu podklasa poniżej staje się zbędna).

Zmienne: `DANACO_CODE_CLI_TOOLS_FILES_ENABLED` (głowa grupy; 0 = obszar wyłączony) i członkowie `DCC_TOOLS_FILES_*`.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import mcp_core as core  # noqa: E402

VERSION = "1.0.0"
TOOL_MODULES = ["files_read_tools", "files_write_tools"]
OPTIONAL_MODULES = {"files_write_tools"}  # do czasu pakietu P3
INSTRUCTIONS = (
    "Narzędzia plikowe Danaco. Do odczytu plików (tekst, obrazy, PDF, notatniki) służy danaco_read, do szukania plików po nazwie "
    "danaco_glob, do szukania treści danaco_grep, do metadanych wielu ścieżek danaco_stat. Pola wejścia są zgodne z wbudowanymi "
    "narzędziami Read, Glob i Grep (file_path, offset, limit, pattern, path, glob, output_mode). Ścieżki chronione (sekrety, klucze) są "
    "odrzucane. Duże wyniki są stronicowane: kolejna strona to kursor albo offset z końcowej linii odpowiedzi."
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


class FilesServer(core.Server):
    """Serwer plików: dołącza bloki dodatkowe (obrazy) zgromadzone przez narzędzie w bieżącym wątku wywołania."""

    def _build_response(self, *args, **kwargs) -> dict:
        response = super()._build_response(*args, **kwargs)
        try:
            import files_read_tools
            blocks = files_read_tools.take_blocks()
        except ImportError:
            blocks = []
        if blocks and not response.get("isError"):
            response["content"].extend(blocks)
        return response


SERVER = FilesServer("danaco-files-mcp", VERSION, load_tools, INSTRUCTIONS, area="FILES")


def tools_list() -> list[dict]:
    return SERVER.tools_list()


def main() -> None:
    SERVER.serve()


if __name__ == "__main__":
    main()
