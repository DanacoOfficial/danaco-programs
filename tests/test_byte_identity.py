# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Test tożsamości bajtowej: pierwszy blok tekstu wyniku każdego narzędzia (oraz `isError` i typy bloków) jest identyczny ze zrzutem
z kroku A PW-01. Każdy przypadek `CASES` z `result_snapshot.py` to osobny podtest; moduł jest pomijany tylko wtedy, gdy nie istnieje
katalog zrzutów."""
from __future__ import annotations

import socket
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import result_snapshot as snap

IDS = snap.case_ids()


@pytest.fixture(scope="module")
def produced():
    if not snap.RESULTS.is_dir():
        pytest.skip("brak katalogu zrzutów")
    return snap.run_all()


@pytest.mark.parametrize("ident", IDS)
def test_result_matches_snapshot(produced, ident):
    item = snap.CASES[IDS.index(ident)]
    if item["host"] and socket.gethostname() != item["host"]:
        pytest.skip(f"przypadek wymaga hosta {item['host']}")
    text, meta = produced[ident]
    expected_text = (snap.RESULTS / f"{ident}.txt").read_text(encoding="utf-8")
    expected_meta = (snap.RESULTS / f"{ident}.json").read_text(encoding="utf-8")
    assert text == expected_text
    assert snap.meta_text(meta) == expected_meta
