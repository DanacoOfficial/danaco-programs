---
name: harper-cli
description: "Sprawdza offline gramatykę, pisownię i styl tekstów angielskich w Markdown i zwykłym tekście (Harper 2.11, 892 reguły, dialekty US, UK, AU, CA, IN, słownik projektu): raport kompaktowy, JSON albo statystyka, kod 1 przy uwagach. Używaj zawsze, gdy trzeba sprawdzić angielski README, dokumentację, opis produktu, ofertę albo stronę przed publikacją, zrobić szybki lint tekstu angielskiego w CI albo ujednolicić pisownię brytyjską lub amerykańską, także gdy użytkownik nie wymienia harper. Tylko angielski: tekst polski sprawdza languagetool, pełniejszą gramatykę angielską daje harper razem z languagetool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0404
  program: harper-cli
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.11.0"
---

# harper-cli

Szybki, offline'owy lint angielskiego. Znajduje literówki i część błędów gramatycznych (około
dwóch trzecich w pomiarze), więc do tekstu publikowanego dołóż LanguageTool i lekturę. Polskiego
nie rozumie — na zdaniu „Zażółć gęślą jaźń w domu.” zgłasza 5 bezsensownych uwag.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `harper-cli` → `/danaco-nexus/danaco-programs/bin/harper-cli` (Rust, słownik wbudowany) |
| wersja | `harper-cli 2.11.0`, 892 reguły (`harper-cli config`) |
| kody wyjścia | 0 brak uwag; 1 uwagi (`Error: Lints were found`) |
| słownik domyślny | `~/.config/harper-ls/dictionary.txt` — w zamkniętym katalogu domowym; słownik trzymaj w projekcie i podawaj `-u` |

## Przepisy

### Raport kompaktowy i kod wyjścia

```bash przepis
printf 'This are a test of teh grammar.\nTheir going to recieve it.\n' > e.md
harper-cli lint --format compact --quiet e.md 2>&1 || echo "kod=$?"
# oczekiwane: e.md:2:1: Grammar::TheirToTheyre: Did you mean `they're`?
# oczekiwane: Spelling::SpellCheck
# oczekiwane: kod=1
```

Format `plik:wiersz:kolumna: Rodzaj::Reguła: komunikat`. „This are” przechodzi bez uwagi — tego
błędu harper nie wykrywa.

### JSON do dalszej obróbki

```bash przepis
printf 'Their going to recieve it.\n' > e.md
harper-cli lint --format json --quiet e.md 2>/dev/null | jq -c '.[0].lints[] | {rule, line, matched_text}' || true
# oczekiwane: {"rule":"SpellCheck","line":1,"matched_text":"recieve"}
# oczekiwane: {"rule":"TheirToTheyre","line":1,"matched_text":"Their"}
```

### Pisownia brytyjska: dialekt zamiast słownika

```bash przepis
printf 'The colour was finalised and organised.\n' > b.md
harper-cli lint --format compact --quiet b.md 2>/dev/null | grep -c SpellCheck || true
harper-cli lint --format compact --quiet -d uk b.md && echo "uk: brak uwag"
# oczekiwane: 3
# oczekiwane: uk: brak uwag
```

Dialekty: `us` (domyślny), `uk`, `au`, `ca`, `in`. Dla klientów z UE zwykle `uk` — ustal wariant
przed lintem.

### Słownik projektu i wyłączenie reguły

```bash przepis
printf 'Danaco uses pnpm and OAuth2 in 5 ms.\n' > t.md
harper-cli lint --format compact --quiet t.md 2>&1 | grep -c '::' || true
printf 'Danaco\npnpm\nOAuth2\n' > slownik-en.txt
harper-cli lint --format compact --quiet -u slownik-en.txt --ignore ExpandTimeShorthands t.md && echo "czysto"
# oczekiwane: 4
# oczekiwane: czysto
```

Do słownika (jedno słowo w wierszu) dopisuj tylko poprawne nazwy: marki, produkty, akronimy. Skrót
`ms` w tekście technicznym jest poprawny — regułę `ExpandTimeShorthands` wyłącz `--ignore`.

## Polecenia i opcje

| Polecenie | Działanie |
|---|---|
| `lint PLIK…` | raport; ze stdin `echo tekst \| harper-cli lint` |
| `lint -c PLIK` | liczba uwag i statystyka reguł |
| `config` | 892 reguły z opisem (JSON) — szukaj `jq 'with_entries(select(.value.description\|test("comma";"i")))\|keys'` |
| `metadata SŁOWO` | `null` = słowa nie ma w słowniku |
| `mine-words PLIK` | częstość słów (powtórzenia) |

Opcje `lint`: `--format compact|json`, `--quiet`, `-d DIALEKT`, `-u SŁOWNIK`, `--ignore REGUŁA`,
`--only REGUŁA`, `-o` (bez scalania nakładających się uwag), `--no-color`.

Markdown jest parsowany: kod w `` `…` `` i blokach kodu nie jest sprawdzany. Ten sam tekst w `.txt`
zgłosi `npm ci` jako literówkę — lintuj dokumentację jako `.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki uwag w poprawnym tekście | zły dialekt, brak słownika | `-d uk`, `-u slownik.txt` |
| bezsensowne uwagi | tekst polski | `languagetool` z `pl-PL` |
| `No lints found`, a tekst ma błędy | brak reguły na ten błąd | LanguageTool i lektura |
| `Note: There is no user dictionary …` | informacja o domyślnym słowniku | ignoruj albo podaj `-u` |
| `Broken pipe` przy `\| head` | zamknięty potok | kosmetyka, nie błąd danych |
| `Error: Invalid dialect` | nieznany kod dialektu | `us`, `uk`, `au`, `ca`, `in` |

Kiedy co innego: tekst polski i pełniejsza gramatyka angielska — `languagetool`; przewodnik stylu
firmy, terminologia, zakazane słowa — `vale`; pisownia w kodzie — `cspell`.

## Pliki paczki

- `references/text-proofreading-for-publication.md` — czytaj przed korektą tekstu dla klienta
  (pokrycie błędów harper i LanguageTool, procedura, błędy, których nie łapie żaden automat)
  i przy wpinaniu harper w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `harper-cli` · danaco-id-0404 · plik `SKILL.md`
