#!/usr/bin/env python3
# skill: plantuml
# danaco-id: danaco-id-0592
# program: plantuml
# plik: scripts/erd-z-bazy.py
# ERD PlantUML z bazy SQLite.
import sqlite3
import sys


def erd(sciezka: str) -> str:
    db = sqlite3.connect(f"file:{sciezka}?mode=ro", uri=True)
    wiersze = ["@startuml", "hide circle", "skinparam linetype ortho"]
    relacje = []
    tabele = [t for (t,) in db.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
    for t in tabele:
        kolumny = db.execute(f'pragma table_info("{t}")').fetchall()
        obce = {r[3]: r[2] for r in db.execute(f'pragma foreign_key_list("{t}")')}
        wiersze.append(f'entity "{t}" as {t} {{')
        for k in [k for k in kolumny if k[5]]:
            wiersze.append(f"  *{k[1]} : {k[2].lower()} <<PK>>")
        wiersze.append("  --")
        for k in [k for k in kolumny if not k[5]]:
            wymagane = "*" if k[3] else ""
            fk = " <<FK>>" if k[1] in obce else ""
            wiersze.append(f"  {wymagane}{k[1]} : {k[2].lower()}{fk}")
            if k[1] in obce:
                relacje.append(f"{obce[k[1]]} ||--o{{ {t}")
        wiersze.append("}")
    return "\n".join(wiersze + relacje + ["@enduml"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("użycie: erd-z-bazy.py baza.db > erd.puml")
    print(erd(sys.argv[1]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `plantuml` · danaco-id-0592 · plik `scripts/erd-z-bazy.py`
