#!/usr/bin/env python3
# Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved.
# Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl
# https://github.com/DanacoOfficial | support@danaco-group.pl
"""Indeksy zasobów katalogu programów: danaco-id-NNNN dla każdego programu i maszyny wirtualnej.

Plik catalog/indexes.json jest jedynym źródłem numerów. Numer nadaje się raz i nigdy nie używa
ponownie, także po usunięciu zasobu (wpis dostaje wtedy "state": "retired"). Programy rejestru
mają ten sam numer w polu "id" swojego wpisu w catalog/registry/<category>.json.

Plik indexes.json: "_description", "next" (następny wolny numer), "indexes" (danaco-id-NNNN → wpis
z polami "type": program | vm, "name", "category", "state": active | pending-registration | retired,
opcjonalnie "skill_source").

Uruchomienie (pod blokadą rejestru):
  flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3 /danaco-nexus/danaco-programs/catalog/indexes.py assign
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py reserve <program|vm> <nazwa> [--category D] [--skill-source SKILL]
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py check
  python3 /danaco-nexus/danaco-programs/catalog/indexes.py show <nazwa|danaco-id-NNNN>

Kody wyjścia: 0 - zgodne, 1 - niezgodności (wypisane), 2 - błędne wywołanie.
"""
import argparse
import json
import os
import re
import sys
import tempfile

CATALOG_DIR = os.path.dirname(os.path.abspath(__file__))
REGISTRY_DIR = os.path.join(CATALOG_DIR, "registry")
INDEXES_FILE = os.path.join(CATALOG_DIR, "indexes.json")
ID_PATTERN = re.compile(r"^danaco-id-\d{4}$")
TYPES = ("program", "vm")
STATES = ("active", "pending-registration", "retired")
DESCRIPTION = ("Indeksy zasobów katalogu programów (danaco-id-NNNN). Numer nadaje się raz i nigdy nie używa "
               "ponownie. Zmiany wyłącznie przez catalog/indexes.py.")


def number_of(identifier):
    return int(identifier.rsplit("-", 1)[1])


def identifier_of(number):
    return f"danaco-id-{number:04d}"


def write_json(path, data):
    fd, temporary = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".indexes-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    os.chmod(temporary, 0o664)
    os.replace(temporary, path)


def load_indexes():
    if not os.path.exists(INDEXES_FILE):
        return {"_description": DESCRIPTION, "next": 1, "indexes": {}}
    with open(INDEXES_FILE, encoding="utf-8") as stream:
        return json.load(stream)


def load_registry():
    files = {}
    for name in sorted(os.listdir(REGISTRY_DIR)):
        if name.endswith(".json"):
            with open(os.path.join(REGISTRY_DIR, name), encoding="utf-8") as stream:
                files[name] = json.load(stream)
    return files


def find_by_name(data, kind, name):
    for identifier, entry in data["indexes"].items():
        if entry.get("type") == kind and entry.get("name") == name and entry.get("state") != "retired":
            return identifier
    return None


def add_entry(data, entry):
    identifier = identifier_of(data["next"])
    if identifier in data["indexes"]:
        raise SystemExit(f"indexes.json: {identifier} już istnieje, a 'next' wskazuje na niego")
    data["indexes"][identifier] = entry
    data["next"] += 1
    return identifier


def assign(_args):
    """Nadaje numery wpisom rejestru bez pola id (kolejność: kategoria, potem polecenie bajtowo)."""
    data = load_indexes()
    registry = load_registry()
    entries = sorted(((name, w) for name, d in registry.items() for w in d["tools"]),
                     key=lambda pair: (pair[1]["category"], pair[1]["command"].encode()))
    assigned = 0
    for _name, w in entries:
        if w.get("id"):
            continue
        identifier = find_by_name(data, "program", w["command"])
        if identifier:
            data["indexes"][identifier].update({"category": w["category"], "state": "active"})
        else:
            identifier = add_entry(data, {"type": "program", "name": w["command"], "category": w["category"],
                                          "state": "active"})
        w["id"] = identifier
        assigned += 1
    for name, content in registry.items():
        for w in content["tools"]:
            identifier = w.get("id")
            if identifier:
                # pole id stoi zaraz po poleceniu - czytelny wpis
                ordered = {"command": w["command"], "id": identifier}
                ordered.update({k: v for k, v in w.items() if k not in ("command", "id")})
                w.clear()
                w.update(ordered)
        write_json(os.path.join(REGISTRY_DIR, name), content)
    write_json(INDEXES_FILE, data)
    print(f"nadano: {assigned}, następny wolny: {identifier_of(data['next'])}")
    return check(None)


def reserve(args):
    data = load_indexes()
    if args.type not in TYPES:
        print(f"typ musi być jednym z: {', '.join(TYPES)}", file=sys.stderr)
        return 2
    identifier = find_by_name(data, args.type, args.name)
    if not identifier:
        entry = {"type": args.type, "name": args.name, "category": args.category,
                 "state": "pending-registration" if args.type == "program" else "active"}
        if args.skill_source:
            entry["skill_source"] = args.skill_source
        identifier = add_entry(data, entry)
        write_json(INDEXES_FILE, data)
    print(identifier)
    return 0


def check(_args):
    data = load_indexes()
    registry = load_registry()
    errors = []
    highest = 0
    for identifier, entry in data["indexes"].items():
        if not ID_PATTERN.match(identifier):
            errors.append(f"indexes.json: zły format numeru {identifier}")
            continue
        highest = max(highest, number_of(identifier))
        if entry.get("type") not in TYPES:
            errors.append(f"indexes.json: {identifier}: type {entry.get('type')!r}")
        if entry.get("state") not in STATES:
            errors.append(f"indexes.json: {identifier}: state {entry.get('state')!r}")
    if data["next"] <= highest:
        errors.append(f"indexes.json: next={data['next']} nie jest większy od najwyższego numeru {highest}")
    seen = {}
    for name, content in registry.items():
        for w in content["tools"]:
            identifier = w.get("id")
            if not identifier:
                errors.append(f"registry/{name}: {w['command']}: brak pola id")
                continue
            if identifier in seen:
                errors.append(f"rejestr: {identifier} powtórzony ({seen[identifier]} i {w['command']})")
            seen[identifier] = w["command"]
            entry = data["indexes"].get(identifier)
            if not entry:
                errors.append(f"registry/{name}: {w['command']}: {identifier} nie istnieje w indexes.json")
            elif entry.get("name") != w["command"] or entry.get("type") != "program":
                errors.append(f"registry/{name}: {w['command']}: {identifier} w indexes.json to "
                              f"{entry.get('type')} {entry.get('name')!r}")
            elif entry.get("state") != "active":
                errors.append(f"registry/{name}: {w['command']}: {identifier} ma w indexes.json state {entry.get('state')!r}")
    for identifier, entry in data["indexes"].items():
        if entry.get("type") == "program" and entry.get("state") == "active" and identifier not in seen:
            errors.append(f"indexes.json: {identifier} ({entry.get('name')}) aktywny, ale brak go w rejestrze")
    for error in errors:
        print(error)
    programs = sum(1 for w in data["indexes"].values() if w.get("type") == "program" and w.get("state") == "active")
    print(f"programy w rejestrze: {len(seen)}, aktywne indeksy programów: {programs}, niezgodności: {len(errors)}")
    return 1 if errors else 0


def show(args):
    data = load_indexes()
    for identifier, entry in data["indexes"].items():
        if args.key in (identifier, entry.get("name")):
            print(json.dumps({identifier: entry}, ensure_ascii=False))
            return 0
    return 1


def main():
    parser = argparse.ArgumentParser(description="Indeksy danaco-id zasobów katalogu programów.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("assign", help="nadaj numery wpisom rejestru bez pola id").set_defaults(f=assign)
    reserve_parser = commands.add_parser("reserve", help="zarezerwuj numer dla zasobu spoza rejestru")
    reserve_parser.add_argument("type", help="program albo vm")
    reserve_parser.add_argument("name")
    reserve_parser.add_argument("--category")
    reserve_parser.add_argument("--skill-source", help="istniejący skill, z którego powstanie skill zasobu")
    reserve_parser.set_defaults(f=reserve)
    commands.add_parser("check", help="zgodność indexes.json z rejestrem").set_defaults(f=check)
    show_parser = commands.add_parser("show", help="wpis po nazwie albo numerze")
    show_parser.add_argument("key")
    show_parser.set_defaults(f=show)
    args = parser.parse_args()
    sys.exit(args.f(args))


if __name__ == "__main__":
    main()
