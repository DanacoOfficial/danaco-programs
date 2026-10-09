# Katalog programów serwera

Jedno źródło prawdy o programach w `/danaco-nexus/danaco-programs`: każde polecenie z PATH ma tu wpis.
Czyta go serwer MCP `danaco-programy` (narzędzia `szukaj`, `opis`, `dzialy`, `lista`); z rejestru powstaje
też indeks na dysku — nie trafia do żadnego `CLAUDE.md` ani kontekstu sesji.

```
rejestr/<dział>.json   wpisy: polecenie, sciezka, dzial, do_czego, kiedy_uzywac, wywolanie, proba, status, skill,
                       krotki_opis, opis_szczegolowy (od 2026-10-01 wymagane), aliasy
aliasy.json            nakładki bin/ będące aliasem, wersją albo poleceniem pomocniczym pozycji głównej (alias_of)
dzialy.json            jedno zdanie o każdym dziale
indeksy.json           indeksy danaco-id-NNNN wszystkich programów i maszyn (nadaje indeksy.py, numer nigdy nie wraca)
indeksy.py             nadawanie, rezerwacja i kontrola indeksów (pole "id" wpisów rejestru)
standard-skilli.md     wiążący wzór skilli i opisów; kontrola: danaco-skill-test, danaco-opisy-test
wpis.py                zapis do rejestru pod blokadą, ze schematem i atomowo (polecenie danaco-rejestr)
skille/<nazwa>/        pełne instrukcje programu (SKILL.md) - wpis wskazuje je polem "skill"
        |  zbuduj_indeks.py
        v
katalog/INDEKS.md           pełny indeks z opisami (dowiązanie /danaco-nexus/danaco-programs/INDEKS.md)
katalog/sciezki.sh          PATH programów: /danaco-nexus/danaco-services/claude-code/bin i /danaco-nexus/danaco-programs/bin (+ wyjątek python)
```

## Działy

Według funkcji programu, nie miejsca instalacji. Piętnaście działów, bez działu „inne”:
`3d`, `grafika`, `obraz`, `wideo`, `dzwiek`, `dokumenty`, `kod`, `testy`, `web`, `dane`, `devops`,
`bezpieczenstwo`, `ai`, `mobilne`, `danaco`. Zakres każdego opisuje `dzialy.json`.

## Zakres

Każde polecenie wykonywalne z `/danaco-nexus/danaco-programs/bin` i z katalogów `DANACO_PROGRAMY_PATH` (`sciezki.sh`).
Wyjątek: interpretery w środowiskach Pythona (`srodowisko/bin/python3.13` itp.) — jedno środowisko to jeden
wpis `python-<nazwa>` z listą ważnych pakietów. Wpisy programów systemowych (`/usr/bin`) są dozwolone,
gdy polecenie jest w PATH.

## Wpis

Pola według `schemat-rejestru.json`. Najważniejsze:
- `do_czego` — 1–2 zdania: co robi i czym się wyróżnia (model widzi najpierw tylko to pole);
- `kiedy_uzywac` — 2–4 sytuacje językiem zadań użytkownika („usuń tło ze zdjęcia”, „lektor po polsku”);
- `wywolanie` — jeden działający przykład; `proba` — szybki test (do 10 s), tylko do odczytu;
- `status` — `dziala` albo `nie-dziala`, wynik próby z dnia `zweryfikowano`;
- `sciezka` — `/danaco-nexus/danaco-programs/bin/<polecenie>` (dowiązanie albo nakładka; od 03.10.2026 jedyny katalog programów w PATH);
- `krotki_opis` — jedno zdanie (15–120 znaków, zwykle do 100): co program robi; bez nazwy i wersji na początku;
- `opis_szczegolowy` — 300–8000 znaków w wierszach: Do czego, Kiedy używać, Kiedy nie używać, Wywołanie (przykład),
  Test działania (z datą i wynikiem), Pułapki (lista), Powiązane programy, Aliasy, Pełna instrukcja (skill);
- `aliasy` — nazwy z `aliasy.json` wskazujące tę pozycję (`alias_of`).

Pola `krotki_opis` i `opis_szczegolowy` czytają ludzie i narzędzie `opis` serwera MCP; indeks Nexusa ich nie używa
(Nexus czyta `do_czego`, opcjonalnie `krotko` i `dziedzina`).

## Dodanie programu

1. Program do `/danaco-nexus/danaco-programs/<obszar>/<nazwa>/` — nie do projektu, `/usr/local` ani katalogu domowego.
2. Polecenie w `/danaco-nexus/danaco-programs/bin` (pierwszy katalog ścieżki każdej sesji): dowiązanie do programu,
   a nakładka, gdy program potrzebuje zmiennych — modele z dysku bez sieci (`bin/docling`, `bin/whisperx`)
   albo własne biblioteki (`postgresql-18/nakladka.sh`). Katalogów `srodowiska/*/bin` nie dopisuje się
   do ścieżki: każdy ma własne `python` i `pip`.
3. Wpis w `rejestr/<dział>.json` według `schemat-rejestru.json`; `sciezka` wskazuje polecenie z punktu 2,
   `skill` — katalog w `skille/`, jeśli jest.
4. `flock /danaco-nexus/danaco-programs/katalog/.blokada-rejestru python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py` —
   sprawdza wszystkie wpisy według `schemat-rejestru.json` (wymagane pola, typy, długości, nieznane pola, istnienie
   skilla, powtórzenia, `aliasy.json`) i kończy się kodem 1 przy błędach (indeks i tak powstaje).
   Każdy zapis do `rejestr/*.json`, `aliasy.json`, `skille/indeks.json` i schematu: pod tą samą blokadą i atomowo
   (plik tymczasowy w tym samym katalogu → kontrola JSON → `mv`).
5. Alias albo polecenie pomocnicze istniejącego programu (np. `clang-21`, `wineboot`): wpis w `aliasy.json`
   (`alias_of`, `sciezka`, `rodzaj`: alias | wersja | polecenie-pakietu) zamiast osobnej pozycji.

## Pochodzenie

411 wpisów odzyskano 2026-09-22 z rejestru wycofanego tego dnia
(`/danaco-nexus/danaco-trash/cofniecie-2026-09-22/danaco/programy/.kontekst/rejestr`). 2026-09-29 rejestr uporządkowano:
44 pliki (`dodatki-*`, `srodowisko-*`, `jezyk-*`, `uzupelnienie.json` itd.) scalono w pliki działów,
pole `kategoria` zastąpiło pole `dzial`, dopisano brakujące polecenia i usunięto wpisy bez polecenia w PATH.

## Skille — frontmatter

Każdy `skille/<id>/SKILL.md` zaczyna się poprawnym YAML-em: `name`, `description` jako **jednowierszowy**
napis w cudzysłowie (`description: "…"`) — serwer MCP `danaco-programy` czyta frontmatter wierszami i bloku
`>-` nie rozumie — oraz opcjonalnie `license`. `zbuduj_indeks.py` sprawdza to dla wszystkich skilli.
Pełny wzór paczki skilla (nagłówek z `danaco-id`, stopka licencyjna, objętość, przepisy): `standard-skilli.md`.

## Repozytorium

`/danaco-nexus/danaco-programs` jest repozytorium git `DanacoGroup/danaco-programs` (prywatne). Śledzone są tylko
`katalog/`, `bin/` i `README.md` szafki; programy, modele i pliki generowane są poza gitem (`.gitignore`).
Zmiany katalogu idą przez gałąź i PR do `main`; po scaleniu wersję z `main` wdraża admin
(`sudo git -C /danaco-nexus/danaco-programs pull`, potem `zbuduj_indeks.py`).
