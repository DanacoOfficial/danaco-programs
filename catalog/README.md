<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->
# /danaco-nexus/danaco-programs/catalog — rejestr programów i skille

## Cel

Jedno źródło prawdy o programach w `/danaco-nexus/danaco-programs`: każde polecenie z PATH ma tu wpis.
Czyta go serwer MCP `danaco-programs-mcp` (narzędzia `danaco_programs_search`, `danaco_programs_describe`, `danaco_programs_catalog` i narzędzia kategorii; kod w `agents/danaco-mcp/`); z rejestru powstaje
też indeks na dysku — nie trafia do żadnego `CLAUDE.md` ani kontekstu sesji.

## Kto korzysta

Serwer MCP `danaco-programs`, hook obowiązku opisu programu, Nexus (`programy_serwera.py`, `indeks-skilli.py`),
usługa `danaco-write-check` (czyta `write-probes.tsv`, pisze `write-check.md`), usługa `danaco-programs-index`
(przebudowa indeksu). Zapis rejestru: admin i agent rejestru programów, wyłącznie przez `danaco-registry`.

## Wykaz

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `registry/` | wpisy programów według działów (`<dział>.json`). Zawartość zarządzana przez `danaco-registry`. | admin, agent rejestru (`danaco-registry`) | tak |
| `skills/` | paczki skilli programów (`<polecenie>/SKILL.md`, `references/`, `scripts/`) oraz `indeks.json`, `lista.tsv` i `stan-*.tsv` czytane przez Nexusa. Zawartość zarządzana przez `danaco-registry` i `build_index.py`. | admin, agent rejestru | tak |
| `aliases.json` | nakładki `bin/` będące aliasem, wersją albo poleceniem pomocniczym pozycji głównej | admin, agent rejestru | tak |
| `categories.json` | opis każdej dziedziny pokazywany w definicji narzędzia MCP | admin | tak |
| `indexes.json` | indeksy `danaco-id-NNNN` programów i maszyn | `indexes.py` | tak |
| `indexes.py` | nadawanie, rezerwacja i kontrola indeksów | admin | tak |
| `registry-schema.json` | schemat walidacji wpisów rejestru | admin | tak |
| `skill-standard.md` | wiążący wzór skilli i opisów | admin | tak |
| `entry.py` | zapis do rejestru pod blokadą (polecenie `danaco-registry`) | admin | tak |
| `build_index.py` | walidacja rejestru i generowanie plików pochodnych (`--sprawdz`: sama walidacja, bez zapisu) | admin | tak |
| `test_skill_required.py` | testy pola `skill_required`: schemat, wykluczenie z `skill_optional`, 99 wpisów rejestru | admin | tak |
| `INDEX.md` | pełny indeks programów z opisami, dowiązany jako `../INDEX.md`. Plik generowany, poza gitem. | `build_index.py` | tak |
| `paths.sh` | PATH programów dla sesji. Plik generowany, poza gitem. | `build_index.py` | tak |
| `vms.json` | maszyny stref środowisk dla serwera MCP. Plik generowany, poza gitem. | `build_index.py` | tak |
| `write-probes.tsv` | lista prób zapisu programów z pola `proba_zapisu`. Plik generowany, poza gitem. | `build_index.py` | tak |
| `write-check.md` | raport ostatniej kontroli zapisu programów. Plik generowany, poza gitem. | `danaco-write-check` | tak |
| `.registry-lock`, `.git-lock` | pliki blokad zapisu rejestru i równoległych commitów, puste | `flock` | tak |
| `__pycache__/` | pamięć podręczna bajtkodu Pythona. Zawartość zarządzana przez Pythona. | python | nie |
| `descriptions/` | NIEZNANE — do decyzji: pusty katalog bez odwołań w skryptach katalogu | NIEZNANE | NIEZNANE |

## Sprzątanie

Pliki generowane odtwarza `build_index.py`; nic nie jest czyszczone automatycznie. Skille i wpisy usuwa administrator
razem z programem (stara wersja do kosza przez `rm`). `descriptions/` zgłoszono do decyzji właściciela.

## Opis rejestru

```
registry/<dział>.json   wpisy: polecenie, sciezka, dzial, do_czego, kiedy_uzywac, wywolanie, proba, status, skill,
                       krotki_opis, opis_szczegolowy, standard (2 = przepisany według standardu z 10.10.2026), aliasy
aliases.json            nakładki bin/ będące aliasem, wersją albo poleceniem pomocniczym pozycji głównej (alias_of)
categories.json            opis każdej dziedziny, 450–500 znaków (pokazywany modelowi w definicji narzędzia MCP)
indexes.json           indeksy danaco-id-NNNN wszystkich programów i maszyn (nadaje indexes.py, numer nigdy nie wraca)
indexes.py             nadawanie, rezerwacja i kontrola indeksów (pole "id" wpisów rejestru)
skill-standard.md     wiążący wzór skilli i opisów; kontrola: danaco-skill-test, danaco-descriptions-test
entry.py                zapis do rejestru pod blokadą, ze schematem i atomowo (polecenie danaco-registry)
skills/<nazwa>/        pełne instrukcje programu (SKILL.md) - wpis wskazuje je polem "skill"
        |  build_index.py
        v
catalog/INDEX.md           pełny indeks z opisami (dowiązanie /danaco-nexus/danaco-programs/INDEX.md)
catalog/paths.sh          PATH programów: /danaco-nexus/danaco-services/code-cli/bin i /danaco-nexus/danaco-programs/bin (+ wyjątek python)
```

## Działy

Według funkcji programu, nie miejsca instalacji. Szesnaście działów, bez działu „inne”:
`3d`, `grafika`, `obraz`, `wideo`, `dzwiek`, `dokumenty`, `kod`, `testy`, `web`, `dane`, `devops`,
`diagnostyka` (od 10.10.2026: stan i wydajność serwerów, wydzielona z `devops` i `kod`),
`bezpieczenstwo`, `ai`, `mobilne`, `danaco`. Zakres każdego opisuje `categories.json`.

## Zakres

Każde polecenie wykonywalne z `/danaco-nexus/danaco-programs/bin` i z katalogów `DANACO_PROGRAMY_PATH` (`paths.sh`).
Wyjątek: interpretery w środowiskach Pythona (`srodowisko/bin/python3.13` itp.) — jedno środowisko to jeden
wpis `python-<nazwa>` z listą ważnych pakietów. Wpisy programów systemowych (`/usr/bin`) są dozwolone,
gdy polecenie jest w PATH.

## Wpis

Pola według `registry-schema.json`. Najważniejsze:
- `do_czego` — 1–2 zdania: co robi i czym się wyróżnia (model widzi najpierw tylko to pole);
- `kiedy_uzywac` — 2–4 sytuacje językiem zadań użytkownika („usuń tło ze zdjęcia”, „lektor po polsku”);
- `wywolanie` — jeden działający przykład; `proba` — szybki test (do 10 s), tylko do odczytu;
- `status` — `dziala` albo `nie-dziala`, wynik próby z dnia `zweryfikowano`;
- `sciezka` — `/danaco-nexus/danaco-programs/bin/<polecenie>` (dowiązanie albo nakładka; od 03.10.2026 jedyny katalog programów w PATH);
- `krotki_opis` — opis w wykazie dziedziny (narzędzie `lista`): 450–500 znaków w jednym wierszu, co program robi
  i kiedy go wybrać; bez nazwy programu na początku;
- `opis_szczegolowy` — opis pełny (narzędzie `opis`, razem z paczką skilla): 1200–3000 znaków w stałym układzie
  sekcji: Do czego, Kiedy używać, Kiedy nie używać, Wywołanie (przykład), Test działania (z datą i wynikiem),
  Pułapki (lista), Powiązane programy, Pełna instrukcja (skill);
- `skill` — własna paczka programu `skills/<nazwa-polecenia>/`;
- `standard` — `2`, gdy wpis i paczka spełniają `skill-standard.md`. Okres przejściowy (przebudowa katalogu od
  10.10.2026): wpis bez tego pola ma stare długości (`krotki_opis` 15–500, `opis_szczegolowy` 300–8000) i nie jest
  sprawdzany pod kątem układu; `build_index.py` podaje liczbę wpisów przepisanych;
- `aliasy` — nazwy z `aliases.json` wskazujące tę pozycję (`alias_of`).
- `skill_optional` (boolean, opcjonalne) — `true` = proste narzędzie o oczywistym działaniu (`ls`, `cat`, `wc`): odczyt skilla
  przed pierwszym użyciem nie jest obowiązkowy; lista i opis oznaczają je „[skill opcjonalny]”.
- `skill_required` (boolean, opcjonalne; standard DANACO NOTICE, decyzja Danaco Official z 2026-11-08) — `true` = program
  złożony (koszt, skutki nieodwracalne albo rozbudowana składnia; lista 50–100 pozycji, obecnie 99): hook `dcc_programs_hook`
  **odrzuca** uruchomienie, dopóki w sesji nie odczytano skilla narzędziem `danaco_programs_describe` z `include_skill=true`;
  odmowa jest cicha (bez banera), powtarza się przy każdej próbie i nie przerywa tury. Programy bez żadnego z dwóch pól to
  klasa podstawowa: hook przy pierwszym użyciu w sesji dodaje ciche zalecenie odczytu skilla, bez blokady.
  Pola `skill_optional` i `skill_required` **wykluczają się** (`build_index.py` zgłasza „niedozwolone połączenie pól”;
  schemat ma warunek `not`). Przy `danaco-registry zastap` oba pola są przenoszone ze starego wpisu, gdy nowy ich nie podaje
  (`POLA_PRZENOSZONE` w `entry.py`). Ustawienie: `danaco-registry ustaw <polecenie> skill_required true --json`.

Trzy klasy programów dla hooka obowiązku opisu: podstawowe (brak pól albo `skill_optional`), złożone (`skill_required: true`)
i maszyny wirtualne (`vms.json`, odmowa z banerem do czasu odczytu skilla maszyny).

Pola `opis_wykaz` i `opis_pelny` wycofano 10.10.2026 (dublowały `krotki_opis` i `opis_szczegolowy`).
Pola `krotki_opis` i `opis_szczegolowy` czytają ludzie i narzędzia `lista` i `opis` serwera MCP; indeks Nexusa ich
nie używa (Nexus czyta `do_czego`, opcjonalnie `krotko` i `dziedzina`).

Zapis do rejestru wyłącznie przez `danaco-registry` (`entry.py`: blokada, kontrola zmienianego wpisu, zapis
atomowy; polecenia `pokaz`, `ustaw`, `usun-pole`, `zastap`, `dodaj`, `usun`, `przenies`, `alias`, `usun-alias`,
`dzial`). Kontrola opisów: `danaco-descriptions-test`, paczek skilli: `danaco-skill-test`.

## Dodanie programu

1. Program do `/danaco-nexus/danaco-programs/<obszar>/<nazwa>/` — nie do projektu, `/usr/local` ani katalogu domowego.
2. Polecenie w `/danaco-nexus/danaco-programs/bin` (pierwszy katalog ścieżki każdej sesji): dowiązanie do programu,
   a nakładka, gdy program potrzebuje zmiennych — modele z dysku bez sieci (`bin/docling`, `bin/whisperx`)
   albo własne biblioteki (`postgresql-18/nakladka.sh`). Katalogów `srodowiska/*/bin` nie dopisuje się
   do ścieżki: każdy ma własne `python` i `pip`.
3. Wpis w `registry/<dział>.json` według `registry-schema.json`; `sciezka` wskazuje polecenie z punktu 2,
   `skill` — katalog w `skills/`, jeśli jest.
4. `flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3 /danaco-nexus/danaco-programs/catalog/build_index.py` —
   sprawdza wszystkie wpisy według `registry-schema.json` (wymagane pola, typy, długości, nieznane pola, istnienie
   skilla, powtórzenia, `aliases.json`) i kończy się kodem 1 przy błędach (indeks i tak powstaje).
   Każdy zapis do `registry/*.json`, `aliases.json`, `skills/indeks.json` i schematu: pod tą samą blokadą i atomowo
   (plik tymczasowy w tym samym katalogu → kontrola JSON → `mv`).
5. Alias albo polecenie pomocnicze istniejącego programu (np. `clang-21`, `wineboot`): wpis w `aliases.json`
   (`alias_of`, `sciezka`, `rodzaj`: alias | wersja | polecenie-pakietu) zamiast osobnej pozycji.

## Pochodzenie

411 wpisów odzyskano 2026-09-22 z rejestru wycofanego tego dnia
(`/danaco-nexus/danaco-trash/cofniecie-2026-09-22/danaco/programy/.kontekst/rejestr`). 2026-09-29 rejestr uporządkowano:
44 pliki (`dodatki-*`, `srodowisko-*`, `jezyk-*`, `uzupelnienie.json` itd.) scalono w pliki działów,
pole `kategoria` zastąpiło pole `dzial`, dopisano brakujące polecenia i usunięto wpisy bez polecenia w PATH.

## Skille — frontmatter

Każdy `skills/<id>/SKILL.md` zaczyna się poprawnym YAML-em: `name`, `description` jako **jednowierszowy**
napis w cudzysłowie (`description: "…"`) — serwer MCP `danaco-programs` czyta frontmatter wierszami i bloku
`>-` nie rozumie — oraz opcjonalnie `license`. `build_index.py` sprawdza to dla wszystkich skilli.
Pełny wzór paczki skilla (skill-creator, jedna paczka na program, nagłówek z `danaco-id`, stopka licencyjna,
przepisy): `skill-standard.md`. Pliki `skills/indeks.json`, `skills/lista.tsv` i `skills/stan-*.tsv` czyta Nexus
(`programy_serwera.py`, `platforma/kontrole/indeks-skilli.py`) — zostają do czasu, aż Nexus przejdzie na zasadę
„nazwa paczki = nazwa polecenia”.

## Repozytorium

`/danaco-nexus/danaco-programs` jest repozytorium git `DanacoGroup/danaco-programs` (prywatne). Śledzone są tylko
`catalog/`, `bin/`, `README.md` szafki, `agents/README.md`, `.gitleaksignore` (odciski syntetycznych sekretów testów MCP i atrap katalogu) i kod serwerów MCP `agents/danaco-mcp/`; programy, modele i pliki generowane są poza gitem (`.gitignore`).
Po `pull` ze zmianą w `agents/danaco-mcp/`: `agents/danaco-mcp/deploy/danaco-mcp-deploy --check` i
`PYTHONDONTWRITEBYTECODE=1 python3 -I -m pytest agents/danaco-mcp/tests -q`.
Zmiany katalogu idą przez gałąź i PR do `main`; po scaleniu wersję z `main` wdraża admin
(`sudo git -C /danaco-nexus/danaco-programs pull`, potem `build_index.py`).
