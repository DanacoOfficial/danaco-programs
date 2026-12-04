# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
"""Testy pola `skill_required` rejestru programów (schemat, walidator, przenoszenie przy `zastap`, dane rzeczywiste).

Uruchomienie: python3 -I -m pytest -p no:cacheprovider --basetemp="$TMPDIR/pytest-catalog" test_skill_required.py
Testy czytają rejestr (tylko odczyt) i nie zapisują plików pochodnych.
"""
import copy
import glob
import json
import os
import sys

sys.dont_write_bytecode = True
CATALOG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CATALOG)

import build_index  # noqa: E402
import entry  # noqa: E402

EXPECTED_REQUIRED = 99


def load_schema():
    with open(os.path.join(CATALOG, "registry-schema.json"), encoding="utf-8") as stream:
        return json.load(stream)


def load_tools():
    tools = []
    for path in sorted(glob.glob(os.path.join(CATALOG, "registry", "*.json"))):
        with open(path, encoding="utf-8") as stream:
            tools.extend(json.load(stream)["tools"])
    return tools


def sample_entry():
    """Pierwszy wpis rejestru bez pól kontrolowanych jako przykład poprawnego wpisu."""
    tool = next(t for t in load_tools() if "skill_required" not in t and "skill_optional" not in t)
    return copy.deepcopy(tool)


def validate(tool):
    schema = load_schema()
    pattern = schema["properties"]["tools"]["items"]
    return build_index.waliduj(tool, pattern, schema, "$test")


def test_schema_declares_boolean_field():
    properties = load_schema()["properties"]["tools"]["items"]["properties"]
    assert properties["skill_required"]["type"] == "boolean"
    assert "skill_optional" in properties


def test_entry_carries_field_over_on_replace():
    assert "skill_required" in entry.POLA_PRZENOSZONE
    assert "skill_optional" in entry.POLA_PRZENOSZONE


def test_valid_entry_with_field_passes():
    tool = sample_entry()
    tool["skill_required"] = True
    assert validate(tool) == []


def test_non_boolean_value_is_rejected():
    tool = sample_entry()
    tool["skill_required"] = "tak"
    errors = validate(tool)
    assert errors and "skill_required" in errors[0]


def test_both_fields_are_rejected():
    tool = sample_entry()
    tool["skill_required"] = True
    tool["skill_optional"] = True
    errors = validate(tool)
    assert any("niedozwolone połączenie pól" in error for error in errors)


def test_unknown_field_is_still_rejected():
    tool = sample_entry()
    tool["skill_wymagany"] = True
    assert any("nieznane pole" in error for error in validate(tool))


def test_registry_has_expected_required_programs_without_overlap():
    tools = load_tools()
    required = [t["command"] for t in tools if t.get("skill_required") is True]
    assert len(required) == EXPECTED_REQUIRED
    assert not [t["command"] for t in tools if "skill_required" in t and "skill_optional" in t]


def test_whole_registry_passes_validation():
    entries, skipped, errors = build_index.wczytaj()
    assert errors == []
    assert sum(1 for t in entries + skipped if t.get("skill_required")) == EXPECTED_REQUIRED
