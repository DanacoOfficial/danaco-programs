---
name: pybabel
description: "Prowadzi tłumaczenia gettext w aplikacjach Pythona (Babel 2.18.0, polecenie pybabel): extract wyciąga teksty z _(), gettext i ngettext z kodu oraz szablonów Jinja2 (mapowanie -F babel.cfg) do szablonu .pot, init zakłada katalog .po języka z poprawnym nagłówkiem Plural-Forms dla polskiego (3 formy), update scala nowe teksty i oznacza zmienione jako fuzzy, compile tworzy .mo (fuzzy tylko z -f), --list-locales wypisuje locale CLDR. Używaj zawsze, gdy trzeba dodać wersję językową aplikacji Pythona (Flask, Django bez makemessages, skrypty, CLI), zaktualizować tłumaczenia po zmianie kodu, skompilować .po do .mo albo gdy tłumaczenie nie działa po kompilacji lub liczba mnoga daje „2 plików”, także gdy użytkownik nie wymienia Babel. Klucze i18next w JS i TS obsługuje i18next-cli, aplikacje Qt pyside6-lupdate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0826
  program: pybabel
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.18.0"
---

# pybabel

Wiersz poleceń biblioteki Babel do cyklu gettext: kod oznaczony `_()` i `ngettext()` → szablon
`.pot` → katalog `.po` na język → skompilowany `.mo`, który czyta moduł `gettext` w aplikacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pybabel` — skrypt interpretera środowiska `dzwiek/glos` |
| wersja | pybabel 2.18.0; w tym samym środowisku Jinja2 3.1.6 (ekstrakcja z szablonów działa) |
| uwaga | Babel trafił na serwer jako zależność środowiska syntezy mowy; przebudowa tamtego środowiska może usunąć polecenie |
| aplikacja | w kodzie aplikacji używaj `gettext` z biblioteki standardowej albo Babel z venv projektu, nie środowiska `glos` |

## Kiedy pybabel, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tłumaczenia gettext aplikacji Pythona | `pybabel` |
| klucze `t()` w JS, TS, React (i18next) | `i18next-cli` |
| konwersje PO, XLIFF, JSON i kontrola jakości tłumaczeń | `translate-toolkit` (`pocount`, `pofilter`) |
| projekty C, PHP z GNU gettext | `xgettext`, `msgfmt` |
| aplikacje Qt (`.ts`, `.qm`) | `pyside6-lupdate`, `pyside6-lrelease` |

## Zasady pracy

1. Nowy język zakładaj `pybabel init -l pl` — wpisuje poprawny `Plural-Forms` dla polskiego
   (`nplurals=3`). Plik skopiowany z angielskiego (`nplurals=2`) daje „2 plików” i „22 plików”.
2. Po zmianie kodu: `extract` + `update`, nigdy ponowny `init` — `init` nadpisuje plik `.po`
   razem z tłumaczeniami.
3. `update` oznacza zmienione teksty jako `fuzzy`, a usunięte przenosi do komentarzy `#~`.
   `compile` bez `-f` pomija wpisy fuzzy — aplikacja pokaże tekst źródłowy, choć `--statistics`
   liczy je jako przetłumaczone. Przejrzyj fuzzy przed wydaniem.
4. `compile` kończy się kodem 0 przy niepełnym tłumaczeniu — kompletność sprawdzaj osobno
   (`translate-toolkit pocount`, `msgfmt --statistics`).
5. Teksty z parametrami: nazwane pola (`{name}`, `%(name)s`), całe zdania, liczba mnoga przez
   `ngettext`, nigdy sklejanie fragmentów.
6. Szablony Jinja2 wymagają pliku mapowania `-F babel.cfg`; bez niego `extract` je pomija.

## Przepisy

### Pełny cykl i liczba mnoga po polsku

```bash przepis
mkdir -p app
printf 'from gettext import gettext as _, ngettext\n\n\ndef raport(nazwa, n):\n    print(_("Report for {name}").format(name=nazwa))\n    print(ngettext("{n} file", "{n} files", n).format(n=n))\n' > app/main.py
pybabel extract -o messages.pot app 2>/dev/null
pybabel init -i messages.pot -d locale -l pl 2>/dev/null
grep -o 'nplurals=3' locale/pl/LC_MESSAGES/messages.po
python3 "$SKILL_DIR/scripts/wypelnij-po.py" locale/pl/LC_MESSAGES/messages.po 'Report for {name}=Raport dla {name}' '{n} file={n} plik|{n} pliki|{n} plików'
pybabel compile -d locale 2>/dev/null
python3 -c "import gettext; t = gettext.translation('messages', 'locale', languages=['pl']); print(t.gettext('Report for {name}').format(name='Kowalski')); print(', '.join(t.ngettext('{n} file', '{n} files', n).format(n=n) for n in (1, 2, 5, 22, 112)))"
# oczekiwane: nplurals=3
# oczekiwane: Raport dla Kowalski
# oczekiwane: 1 plik, 2 pliki, 5 plików, 22 pliki, 112 plików
```

`scripts/wypelnij-po.py` wpisuje tłumaczenia do `.po` z wiersza poleceń (formy mnogie rozdzielone
`|`) — do prób i automatyzacji; tłumacz pracuje w edytorze PO.

### Aktualizacja po zmianie kodu i wpisy fuzzy

```bash przepis
mkdir -p app
printf 'from gettext import gettext as _\nprint(_("Report for {name}"))\n' > app/main.py
pybabel extract -o messages.pot app 2>/dev/null && pybabel init -i messages.pot -d locale -l pl 2>/dev/null
python3 "$SKILL_DIR/scripts/wypelnij-po.py" locale/pl/LC_MESSAGES/messages.po 'Report for {name}=Raport dla {name}'
printf 'from gettext import gettext as _\nprint(_("Report for {name}!"))\n' > app/main.py
pybabel extract -o messages.pot app 2>/dev/null && pybabel update -i messages.pot -d locale 2>/dev/null
grep -o '#, fuzzy' locale/pl/LC_MESSAGES/messages.po
pybabel compile -d locale 2>/dev/null
python3 -c "import gettext; print(gettext.translation('messages', 'locale', languages=['pl']).gettext('Report for {name}!'))"
pybabel compile -d locale -f 2>/dev/null
python3 -c "import gettext; print(gettext.translation('messages', 'locale', languages=['pl']).gettext('Report for {name}!'))"
# oczekiwane: #, fuzzy
# oczekiwane: Report for {name}!
# oczekiwane: Raport dla {name}
```

### Szablony Jinja2 przez plik mapowania

```bash przepis
mkdir -p app tpl
printf 'from gettext import gettext as _\nprint(_("Save"))\n' > app/main.py
printf '<h1>{{ _("Hello") }}</h1>\n' > tpl/strona.html
pybabel extract -o bez-mapy.pot tpl 2>/dev/null
grep -c 'Hello' bez-mapy.pot || true
printf '[python: app/**.py]\n[jinja2: tpl/**.html]\n' > babel.cfg
pybabel extract -F babel.cfg -o messages.pot . 2>/dev/null
grep -E '^msgid "(Save|Hello)"' messages.pot
# oczekiwane: 0
# oczekiwane: msgid "Save"
# oczekiwane: msgid "Hello"
```

### Locale CLDR

```bash przepis
pybabel --list-locales | grep -E '^pl '
pybabel --version
# oczekiwane: Polish
# oczekiwane: pybabel 2.18.0
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „2 plików”, „22 plików” | `Plural-Forms` z angielskiego (`nplurals=2`) | katalog z `pybabel init -l pl` |
| tłumaczenie znika po `init` | `init` nadpisał `.po` | po zmianie kodu tylko `update` |
| aplikacja pokazuje tekst angielski mimo tłumaczenia | wpis `fuzzy` pominięty w `compile` | przejrzyj i usuń `fuzzy` albo `compile -f` |
| teksty z szablonów nie trafiają do `.pot` | brak `-F babel.cfg` | mapowanie `[jinja2: **.html]` |
| `compile` kod 0 przy brakach | kompilacja nie jest kontrolą | `translate-toolkit pocount`, `msgfmt --statistics` |
| `FileNotFoundError` w `gettext.translation` | zły katalog albo domena | `localedir/pl/LC_MESSAGES/<domena>.mo` |

## Pliki paczki

- `scripts/wypelnij-po.py PLIK.po 'źródło=tłumaczenie' …` — uruchom, gdy trzeba wpisać tłumaczenia do
  pliku `.po` bez edytora (próby, automatyzacja); formy mnogie rozdziel `|`, usuwa znacznik `fuzzy`
  z wypełnionych wpisów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pybabel` · danaco-id-0826 · plik `SKILL.md`
