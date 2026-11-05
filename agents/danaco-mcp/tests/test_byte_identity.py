# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Tożsamość bajtowa wyników 26 narzędzi (PW-01): pierwszy blok `text`, `isError` i typy bloków `content` każdego przypadku `CASES`
muszą być identyczne ze zrzutami z katalogu snapshots/results (zapisanymi przez `result_snapshot.py --write` przed zmianami kodu).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import result_snapshot as snapshot  # noqa: E402

CASE_IDS = [(f"{snapshot.case_server(case)}/{snapshot.case_id(index)}") for index, case in enumerate(snapshot.CASES)]
EXTRA_IDS = [f"{name}/tools_list" for name in snapshot.TOOLS_LIST_SERVERS]


@pytest.fixture(scope="module")
def current() -> dict[str, bytes]:
    """Wyniki bieżącego kodu: serwery uruchamiane raz dla całego modułu, przypadki wykonywane sekwencyjnie."""
    if not snapshot.RESULTS.is_dir():
        pytest.skip("Brak katalogu zrzutów snapshots/results (uruchom result_snapshot.py --write).")
    results, _skipped = snapshot.run_cases()
    return results


@pytest.mark.parametrize("ident", CASE_IDS + EXTRA_IDS)
def test_result_is_byte_identical(current: dict[str, bytes], ident: str) -> None:
    names = {name for name in (f"{ident}.txt", f"{ident}.json") if name in current}
    if not names:
        pytest.skip("Przypadek pominięty na tym hoście (wywołanie dozwolone tylko na danaco-nexus).")
    problems = snapshot.compare(current, names=names)
    assert not problems, "\n".join(problems)
