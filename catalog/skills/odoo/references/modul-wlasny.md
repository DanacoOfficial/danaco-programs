---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/modul-wlasny.md
temat: "Własny moduł Odoo 19: szkielet, model z ograniczeniami, widok, uprawnienia, testy w CI, tłumaczenia i kontrola kodu"
---

# Własny moduł

## Kiedy czytać ten plik

Przy pisaniu modułu rozszerzającego Odoo: nowy model, pola wyliczane, ograniczenia, widok, testy i tłumaczenia.

## Punkt wyjścia

`scripts/utworz-modul.py KATALOG` zapisuje działający moduł `danaco_rabaty` (8 plików: manifest, model, uprawnienia, widok listy, testy). To wzorzec do przerobienia na własny: zmień nazwę katalogu i modelu, pola i widok. `odoo scaffold NAZWA KATALOG` daje szkielet czysty (`__manifest__.py`, `models`, `controllers`, `views`, `security`, `demo`), ale z modelem zakomentowanym i plikiem uprawnień wyłączonym w `data` manifestu, więc bez edycji moduł niczego nie robi. Katalog z modułem dopisz do `addons_path` w `odoo.conf`.

## Elementy Odoo 19

| Element | Zapis |
|---|---|
| ograniczenie SQL | `_kwota_dodatnia = models.Constraint("CHECK(kwota >= 0)", "Kwota nie może być ujemna.")`; stare `_sql_constraints` daje ostrzeżenie `Model attribute '_sql_constraints' is no longer supported` |
| ograniczenie w Pythonie | `@api.constrains("procent")` i `raise ValidationError(self.env._("…"))` |
| tłumaczony tekst | `self.env._("tekst")`, nie `_()` z importu |
| pole wyliczane | `compute=…`, `store=True`, `@api.depends(…)` |
| widok listy | `<list editable="bottom">` (w 19 nie `<tree>`) |
| uprawnienia | wiersz w `security/ir.model.access.csv` dla grupy `base.group_user` |
| manifest | `version` `19.0.x.y.z`, `author`, `license`, `depends`, `data` |

Brak klucza `author` w manifeście daje ostrzeżenie `Missing author key` przy każdym ładowaniu. Po instalacji w bazie powstaje ograniczenie `danaco_rabat_kwota_dodatnia` (zmierzone).

## Instalacja i testy

```bash
odoo module install -c odoo-dev.conf -d BAZA danaco_rabaty
odoo -c odoo-dev.conf -d BAZA -u danaco_rabaty --test-tags /danaco_rabaty --stop-after-init --log-level=info
echo $?
```

Zmierzone: instalacja 5 s, testy 8 s. Wynik: `0 failed, 0 error(s) of 2 tests when loading database` i kod 0. Po celowym błędzie w asercji: `FAIL: TestRabat.test_kwota_po_rabacie`, `AssertionError: 2250.0 != 2200.0` i kod 1, wystarczający dla CI. Testy uruchamiaj na kopii bazy, nigdy na produkcji; `TransactionCase` wycofuje zmiany, ale sekwencje identyfikatorów rosną. Testy potrzebują wolnego portu HTTP: przy równolegle działającym serwerze na tym porcie kończą się komunikatem `Port … is in use by another program`, więc zatrzymaj serwer albo zmień `http_port`. Bez `--log-level=info` przy `log_level = warn` wynik testów nie jest wypisywany, widoczny jest tylko kod wyjścia.

## Kontrola kodu i miary

`ruff check --config /danaco-nexus/danaco-programs/applications/odoo/program/ruff.toml KATALOG_MODULU` (konfiguracja z projektu Odoo): moduł wzorcowy przechodzi bez uwag. `odoo cloc -p KATALOG_MODULU` liczy linie (52 linie, 44 kodu). Testy Odoo nie są testami pytest; w CI wywołuj polecenie powyżej na świeżej bazie i sprawdzaj kod wyjścia.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| moduł zainstalowany, ale bez modelu i menu | szkielet ma zakomentowany model i wyłączone CSV | użyj `utworz-modul.py` albo odkomentuj |
| `Access Denied` na modelu | brak wiersza w `ir.model.access.csv` | dopisz uprawnienia |
| widok nie ładuje się | `<tree>` zamiast `<list>` | `<list>` |
| zmiany w kodzie nie widać | brak aktualizacji modułu | `odoo module upgrade` albo `-u moduł` |
| testy nie startują | zajęty port HTTP | zatrzymaj serwer |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/modul-wlasny.md`
