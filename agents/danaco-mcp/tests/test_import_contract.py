# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Kontrakt importów z pliku .importlinter, sprawdzany bez lint-imports.

lint-imports 2.15 odrzuca moduły płaskie (root_packages przyjmuje tylko katalogi z __init__.py), dlatego ten sam kontrakt
sprawdza analiza AST: moduły narzędzi nie importują się wzajemnie poza rdzeniem, a rdzeń nie importuje narzędzi.
"""

import ast
import configparser
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def imported_modules(path: Path) -> set[str]:
    """Nazwy modułów importowanych w pliku, także w ciałach funkcji (`import x`, `from x import y`)."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module.split(".")[0])
    return found


def contracts() -> list[tuple[str, list[str], list[str]]]:
    parser = configparser.ConfigParser()
    parser.read(ROOT / ".importlinter", encoding="utf-8")
    result = []
    for section in parser.sections():
        if section.startswith("importlinter:contract:"):
            body = parser[section]
            result.append((body["name"], body["source_modules"].split(), body["forbidden_modules"].split()))
    return result


class ImportContractTests(unittest.TestCase):
    def test_contracts_are_defined(self):
        self.assertGreaterEqual(len(contracts()), 5)

    def test_forbidden_imports_are_absent(self):
        for name, sources, forbidden in contracts():
            for source in sources:
                with self.subTest(contract=name, module=source):
                    clash = imported_modules(ROOT / f"{source}.py") & set(forbidden)
                    self.assertFalse(clash, f"{source} importuje {sorted(clash)}")


if __name__ == "__main__":
    unittest.main()
