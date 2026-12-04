<!-- Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved. -->
<!-- Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl -->
<!-- https://github.com/DanacoOfficial | support@danaco-group.pl -->
# /danaco-nexus/danaco-programs/catalog — rejestr programów i skille

## Cel

Jedno źródło prawdy o programach w `/danaco-nexus/danaco-programs`: każde polecenie z PATH ma tu wpis.
Czyta go serwer MCP `danaco-programs-mcp` (narzędzia `ProgramsDescribe`, `ProgramsCatalog`, `SearchPrograms`, `ProgramsRun`; kod w `/danaco-nexus/danaco-programs/agents/danaco-mcp/`); z rejestru powstaje
też indeks na dysku — nie trafia do żadnego `CLAUDE.md` ani kontekstu sesji.

## Kto korzysta

Serwer MCP `danaco-programs`, hook obowiązku opisu programu, usługa `danaco-programs-write-check` (czyta `write-probes.tsv`, pisze `write-check.md`)
i usługa `danaco-programs-index` (przebudowa indeksu po zmianie `registry/`, `skills/` albo `bin/`). Zapis rejestru: konto `danaco-official`, wyłącznie przez `danaco-registry`.

## Wykaz

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `registry/` | wpisy programów według kategorii (`<kategoria>.json`). Zawartość zarządzana przez `danaco-registry`. | danaco-official (`danaco-registry`) | tak |
| `skills/` | paczki skilli programów (`<polecenie>/SKILL.md`, `references/`, `scripts/`) oraz `indeks.json`, `lista.tsv` i `stan-*.tsv` (dane źródłowe indeksu skilli czytanego przez Nexusa). Zawartość zarządzana przez `danaco-registry` i `build_index.py`. | danaco-official | tak |
| `aliases.json` | wrappery `bin/` będące aliasem, wersją albo poleceniem pomocniczym pozycji głównej | danaco-official (`danaco-registry`) | tak |
| `categories.json` | opis każdej kategorii pokazywany w definicji narzędzia MCP | danaco-official | tak |
| `indexes.json` | indeksy `danaco-id-NNNN` programów i maszyn | `indexes.py` | tak |
| `indexes.py` | nadawanie, rezerwacja i kontrola indeksów | danaco-official | tak |
| `registry-schema.json` | schemat walidacji wpisów rejestru | danaco-official | tak |
| `skill-standard.md` | wiążący wzór skilli i opisów | danaco-official | tak |
| `entry.py` | zapis do rejestru pod blokadą (polecenie `danaco-registry`) | danaco-official | tak |
| `build_index.py` | walidacja rejestru i generowanie plików pochodnych (`--sprawdz`: sama walidacja, bez zapisu) | danaco-official | tak |
| `test_skill_required.py` | testy pola `skill_required`: schemat, wykluczenie z `skill_optional`, 99 wpisów rejestru | danaco-official | tak |
| `INDEX.md` | pełny indeks programów z opisami, dowiązany jako `/danaco-nexus/danaco-programs/INDEX.md`. Plik generowany, poza gitem. | `build_index.py` | tak |
| `paths.sh` | PATH programów dla sesji. Plik generowany, poza gitem. | `build_index.py` | tak |
| `vms.json` | maszyny stref środowisk dla serwera MCP. Plik generowany, poza gitem. | `build_index.py` | tak |
| `write-probes.tsv` | lista prób zapisu programów z pola `write_probe`. Plik generowany, poza gitem. | `build_index.py` | tak |
| `write-check.md` | raport ostatniej kontroli zapisu programów. Plik generowany, poza gitem. | `danaco-programs-write-check` | tak |
| `.registry-lock`, `.git-lock` | pliki blokad zapisu rejestru i równoległych commitów, puste | `flock` | tak |
| `__pycache__/` | pamięć podręczna bajtkodu Pythona. Zawartość zarządzana przez Pythona. | python | nie |

## Sprzątanie

Pliki generowane odtwarza `build_index.py`; nic nie jest czyszczone automatycznie. Skille i wpisy usuwa konto `danaco-official`
razem z programem (stara wersja do kosza przez `rm`).

## Opis rejestru

```
registry/<kategoria>.json  wpisy: command, path, category, purpose, when_to_use, when_not_to_use, invocation, probe, status,
                           verified, skill, short_description, detailed_description, standard (2), aliases
aliases.json            wrappery bin/ będące aliasem, wersją albo poleceniem pomocniczym pozycji głównej (alias_of)
categories.json         opis każdej kategorii, 450–500 znaków (pokazywany modelowi w definicji narzędzia MCP)
indexes.json            indeksy danaco-id-NNNN wszystkich programów i maszyn (nadaje indexes.py, numer nigdy nie wraca)
indexes.py              nadawanie, rezerwacja i kontrola indeksów (pole "id" wpisów rejestru)
skill-standard.md       wiążący wzór skilli i opisów; kontrola: danaco-skill-test, danaco-descriptions-test
entry.py                zapis do rejestru pod blokadą, ze schematem i atomowo (polecenie danaco-registry)
skills/<nazwa>/         pełne instrukcje programu (SKILL.md) - wpis wskazuje je polem "skill"
        |  build_index.py
        v
catalog/INDEX.md        pełny indeks z opisami (dowiązanie /danaco-nexus/danaco-programs/INDEX.md)
catalog/paths.sh        PATH programów: /danaco-nexus/danaco-programs/bin i katalogi PATH z /etc/environment
```

## Kategorie

Według funkcji programu, nie miejsca instalacji. Szesnaście kategorii, bez kategorii „inne”:
`3d`, `graphics`, `images`, `video`, `audio`, `documents`, `code`, `tests`, `web`, `data`, `devops`,
`diagnostics` (stan i wydajność serwerów), `security`, `ai`, `mobile`, `danaco`. Zakres każdej opisuje `categories.json`.

## Zakres

Każde polecenie wykonywalne z `/danaco-nexus/danaco-programs/bin`. Wyjątek: interpretery w środowiskach Pythona
(`srodowisko/bin/python3.13` itp.) — jedno środowisko to jeden wpis `python-<nazwa>` z listą ważnych pakietów.
Wpisy programów systemowych (`/usr/bin`) są dozwolone, gdy polecenie jest w PATH.

## Wpis

Pola według `registry-schema.json`. Najważniejsze:
- `purpose` — 1–2 zdania: co robi i czym się wyróżnia (model widzi najpierw tylko to pole);
- `when_to_use` — 2–4 sytuacje językiem zadań użytkownika („usuń tło ze zdjęcia”, „lektor po polsku”);
- `invocation` — jeden działający przykład; `probe` — szybki test (do 10 s), tylko do odczytu;
- `status` — `dziala` albo `nie-dziala`, wynik próby z dnia `verified`;
- `path` — `/danaco-nexus/danaco-programs/bin/<polecenie>` (dowiązanie albo wrapper; jedyny katalog programów w PATH);
- `short_description` — opis w wykazie kategorii (narzędzie `ProgramsCatalog`): 450–500 znaków w jednym wierszu, co program robi
  i kiedy go wybrać; bez nazwy programu na początku;
- `detailed_description` — opis pełny (narzędzie `ProgramsDescribe`, razem z paczką skilla): 1200–3000 znaków w stałym układzie
  sekcji: Do czego, Kiedy używać, Kiedy nie używać, Wywołanie (przykład), Test działania (z datą i wynikiem),
  Pułapki (lista), Powiązane programy, Pełna instrukcja (skill);
- `skill` — własna paczka programu `skills/<nazwa-polecenia>/`;
- `standard` — `2` we wszystkich wpisach: wpis i paczka spełniają `skill-standard.md`;
- `aliases` — nazwy z `aliases.json` wskazujące tę pozycję (`alias_of`).
- `skill_optional` (boolean, opcjonalne) — `true` = proste narzędzie o oczywistym działaniu (`ls`, `cat`, `wc`): odczyt skilla
  przed pierwszym użyciem nie jest obowiązkowy; lista i opis oznaczają je „[skill opcjonalny]”.
- `skill_required` (boolean, opcjonalne) — `true` = program złożony (koszt, skutki nieodwracalne albo rozbudowana składnia;
  obecnie 99 pozycji): hook `dcc_programs_hook` **odrzuca** uruchomienie, dopóki w sesji nie odczytano skilla narzędziem
  `ProgramsDescribe` z `include_skill=true`; odmowa jest cicha (bez banera), powtarza się przy każdej próbie i nie przerywa tury.
  Programy bez żadnego z dwóch pól to klasa podstawowa: hook przy pierwszym użyciu w sesji dodaje ciche zalecenie odczytu skilla, bez blokady.
  Pola `skill_optional` i `skill_required` **wykluczają się** (`build_index.py` zgłasza „niedozwolone połączenie pól”;
  schemat ma warunek `not`). Przy `danaco-registry zastap` oba pola są przenoszone ze starego wpisu, gdy nowy ich nie podaje
  (`POLA_PRZENOSZONE` w `entry.py`). Ustawienie: `danaco-registry ustaw <polecenie> skill_required true --json`.

Trzy klasy programów dla hooka obowiązku opisu: podstawowe (brak pól albo `skill_optional`), złożone (`skill_required: true`)
i maszyny wirtualne (`vms.json`, odmowa z banerem do czasu odczytu skilla maszyny).

Zapis do rejestru wyłącznie przez `danaco-registry` (`entry.py`: blokada, kontrola zmienianego wpisu, zapis
atomowy; polecenia `pokaz`, `ustaw`, `usun-pole`, `zastap`, `dodaj`, `usun`, `przenies`, `alias`, `usun-alias`,
`dzial`). Kontrola opisów: `danaco-descriptions-test`, paczek skilli: `danaco-skill-test`.

## Dodanie programu

1. Program do `/danaco-nexus/danaco-programs/<obszar>/<nazwa>/` — nie do projektu, `/usr/local` ani katalogu domowego.
2. Polecenie w `/danaco-nexus/danaco-programs/bin` (pierwszy katalog ścieżki każdej sesji): dowiązanie do programu,
   a wrapper, gdy program potrzebuje zmiennych — modele z dysku bez sieci (`bin/docling`, `bin/whisperx`)
   albo własne biblioteki (`postgresql-18/nakladka.sh`). Katalogów `srodowiska/*/bin` nie dopisuje się
   do ścieżki: każdy ma własne `python` i `pip`.
3. Wpis w `registry/<kategoria>.json` według `registry-schema.json`; `path` wskazuje polecenie z punktu 2,
   `skill` — katalog w `skills/`, jeśli jest.
4. `flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3 /danaco-nexus/danaco-programs/catalog/build_index.py` —
   sprawdza wszystkie wpisy według `registry-schema.json` (wymagane pola, typy, długości, nieznane pola, istnienie
   skilla, powtórzenia, `aliases.json`) i kończy się kodem 1 przy błędach (indeks i tak powstaje).
   Każdy zapis do `registry/*.json`, `aliases.json`, `skills/indeks.json` i schematu: pod tą samą blokadą i atomowo
   (plik tymczasowy w tym samym katalogu → kontrola JSON → `mv`).
5. Alias albo polecenie pomocnicze istniejącego programu (np. `clang-21`, `wineboot`): wpis w `aliases.json`
   (`alias_of`, `path`, `kind`: alias | wersja | polecenie-pakietu) zamiast osobnej pozycji.

## Skille — frontmatter

Każdy `skills/<id>/SKILL.md` zaczyna się poprawnym YAML-em: `name`, `description` jako **jednowierszowy**
napis w cudzysłowie (`description: "…"`) — serwer MCP `danaco-programs` czyta frontmatter wierszami i bloku
`>-` nie rozumie — oraz opcjonalnie `license`. `build_index.py` sprawdza to dla wszystkich skilli.
Pełny wzór paczki skilla (skill-creator, jedna paczka na program, nagłówek z `danaco-id`, stopka licencyjna,
przepisy): `skill-standard.md`. Pliki `skills/indeks.json`, `skills/lista.tsv` i `skills/stan-*.tsv` czyta Nexus
(`programy_serwera.py`, `platforma/kontrole/indeks-skilli.py`).

## Repozytorium

`/danaco-nexus/danaco-programs` jest repozytorium git `DanacoGroup/danaco-programs` (prywatne). Śledzone są tylko
`catalog/`, `bin/`, `README.md` katalogu programów, `agents/README.md`, `.gitleaksignore` (odciski syntetycznych sekretów testów MCP i atrap katalogu) i kod serwerów MCP `agents/danaco-mcp/`; programy, modele i pliki generowane są poza gitem (`.gitignore`).
Po `pull` ze zmianą w `agents/danaco-mcp/`: `agents/danaco-mcp/deploy/danaco-mcp-deploy --check` i
`PYTHONDONTWRITEBYTECODE=1 python3 -I -m pytest agents/danaco-mcp/tests -q`.
Zmiany katalogu idą przez gałąź i PR do `main`; po scaleniu wersję z `main` wdraża konto `danaco-official`
(`sudo git -C /danaco-nexus/danaco-programs pull`, potem `build_index.py`).
