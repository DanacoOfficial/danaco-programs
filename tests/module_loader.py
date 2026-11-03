# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Ładowanie modułów serwerów o nazwach z myślnikami (danaco-*-mcp.py), których nie da się zaimportować instrukcją import."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def load_module(name: str, path: Path, register: bool = False) -> ModuleType:
    """Moduł `name` wczytany z pliku `path`; `register` wpisuje go do sys.modules (wymagane przez moduły z dataclass)."""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Nie można wczytać modułu z pliku {path}.")
    module = importlib.util.module_from_spec(spec)
    if register:
        sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
