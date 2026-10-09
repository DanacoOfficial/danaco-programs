---
name: languagetool
description: "LanguageTool 6.6 na serwerze Danaco (`languagetool-commandline.jar` do jednorazowej kontroli plików i stdin, `languagetool-server.jar` jako usługa HTTP na 127.0.0.1:8010 do integracji i pracy hurtowej) — sprawdzanie pisowni, gramatyki, interpunkcji i stylu polskiego tekstu (literówki, brak przecinków, powtórzenia, odmiana, false friends), z możliwością automatycznego zastosowania poprawek. Sięgaj po ten skill, gdy trzeba sprawdzić poprawność językową polskiego tekstu przed publikacją (treść strony, e-mail, dokument), zbudować bramkę korekty w potoku redakcyjnym, albo gdy pada „sprawdź pisownię\", „korekta\", „błędy językowe\", „languagetool\"."
---

# LanguageTool — korekta polskiego tekstu: co wykrywa, czego nie, jak nie zepsuć tekstu

LanguageTool 6.6 (`/danaco-nexus/danaco-programs/serwery/languagetool`): usługa HTTP działa stale na
**127.0.0.1:8010** (60 języków) — to pierwszy wybór; CLI `languagetool` (nakładka na
`languagetool-commandline.jar`, JDK 21) — do pojedynczych plików bez usługi. Sprawdzone 02.10.2026
na danaco-nexus na 20 zdaniach z typowymi błędami (pliki próbne w `$TMPDIR`).

## 1. Co wykrywa — zmierzone

20 zdań, każde z jednym typowym błędem; usługa `pl-PL`, 0,7 s:

| Błąd | Wykryty | Reguła (kategoria) | Propozycja |
|---|---|---|---|
| „Nie wiem czy przyjdzie” | tak | BRAK_PRZECINKA_CZY (PUNCTUATION) | „wiem, czy” |
| „kurtkę bo było zimno” | tak | BRAK_PRZECINKA_SPOJNIK_PROSTY | „kurtkę, bo” |
| „zespołu którzy pracowali” | tak (tylko przecinek) | BRAK_PRZECINKA_KTORY | „zespołu, którzy” — **niezgodność „zespołu… którzy” zostaje** |
| poszłem, wziąść, klijenta, na codzień | tak | PL_SIMPLE_REPLACE, MORFOLOGIK (TYPOS) | poprawne |
| **wogóle** | tak | MORFOLOGIK | **„Ogóle”** — zła propozycja (poprawnie: „w ogóle”) |
| **przyszłem** | tak | MORFOLOGIK | **„Przyszłej”** — zła propozycja (poprawnie: „przyszedłem”) |
| w każdym bądź razie, w dniu dzisiejszym, w temacie, odnośnie umowy | tak | STYLE, REDUNDANCY | poprawne |
| „w Środę” | tak | DNI_TYGODNIA (CASING) | „środę” |
| „Mi się wydaje” | tak | ZAIMKI_KROTKIE | „Mnie” |
| „bardzo bardzo” | tak | WORD_REPEAT_RULE | „bardzo” |
| „100zł” | tak | JEDNOSTKA_LICZBA (NUMBERS) | „100 zł” |
| „w nawiązaniu do rozmowy” | **zgłoszone** | W_NAWIAZANIU_DO (STYLE) | to poprawny zwrot urzędowy — fałszywe zgłoszenie w pismach |
| „zrobiłem to na szybko” (potoczne) | nie | — | — |
| „Dzwoniłem do Pana Nowaka” (wielka litera poza zwrotem do adresata) | nie | — | — |

Wynik: 18 z 20 zdań. Wnioski:
- **Interpunkcja, ortografia, zwroty niezalecane** — mocna strona; przecinki przed „czy”, „bo”,
  „który” to najczęstsze błędy w tekstach firmowych.
- **Propozycje bywają złe** (wogóle → Ogóle, przyszłem → Przyszłej). Zgłoszenie jest trafne,
  poprawkę wybiera człowiek.
- Nie ocenia rejestru (potoczność), składni zdań złożonych ani zasad grzecznościowych.
- Nazwy własne spoza słownika (Danaco, Nexus) są zgłaszane jako literówki — filtruj słownikiem
  projektu (sekcja 3).
- `motherTongue=pl` dla tekstu angielskiego (false friends: eventually, actual, fabric, receipt) —
  sprawdzone: **0 zgłoszeń**; kalek polsko-angielskich LT tu nie wykrywa.

**Tryb `picky`** (`level=picky` / `--level PICKY`) dodaje reguły typograficzne, m.in.
CUDZYSLOW_DRUKARSKI (`"tak"` → `„tak”`); na zdaniach testowych bez cudzysłowów — ta sama liczba
zgłoszeń. Wielokropka `...` ani dywizu zamiast półpauzy nie zgłasza — to `typograf` i
`typografia_pl.py` (skill `narzedzia-tekstu-pl`).

## 2. Automatyczne poprawki (`-a`) psują tekst

```bash
languagetool -l pl-PL -a tekst.txt > poprawiony.txt     # sprawdzone — wynik niżej
```
Z 20 zdań `-a` zrobił m.in.: „**Ogóle** nie rozumiem tego zapisu”, „**Przyszłej**, zobaczyłem,
zwyciężyłem”, „Szanowny Panie, **nawiązując do rozmowy przesyłam** umowę” (zamiana stylu
wprowadziła nowy błąd — brak przecinka po imiesłowie), „zespołu, którzy pracowali” (niezgodność
została). **Nie używaj `-a` na tekście klienta.** Dopuszczalne wyłącznie z `-eo -e` na wybranych,
jednoznacznych regułach (np. `-e JEDNOSTKA_LICZBA,WORD_REPEAT_RULE`) i z przeglądem `diff`.

## 3. Przepis główny — korekta pliku z raportem

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/languagetool/references/lt_sprawdz.py tekst.txt \
  --slownik slownik-projektu.txt [--picky] [--wylacz W_NAWIAZANIU_DO,W_TEMACIE] [--json]
```
Wysyła plik do usługi częściami po akapitach (≤ 20 000 znaków), pomija zgłoszenia pisowni słów ze
słownika projektu, wypisuje `wiersz:kolumna  KATEGORIA  REGUŁA  fragment -> propozycje | komunikat`,
nie zmienia pliku. Kod 0 — czysto, 1 — są zgłoszenia, 2 — usługa niedostępna. Sprawdzone: plik
80 KB (4000 zdań) — 3,2 s; ze słownikiem `Danaco, Nexus` i `--picky` na `Powiedział "tak"… Firma
Danaco i Nexus.` zostały tylko 2 zgłoszenia cudzysłowów.

Postępowanie ze zgłoszeniami:
1. TYPOS — popraw albo (nazwa własna) dopisz do słownika projektu.
2. PUNCTUATION, GRAMMAR, CASING, NUMBERS — zwykle poprawiaj; przeczytaj całe zdanie, bo poprawka
   bywa częściowa („zespołu, którzy” → „zespołu, który pracował”).
3. STYLE, REDUNDANCY — decyzja redakcyjna zależna od rodzaju tekstu; w pismach urzędowych wyłącz
   reguły zwrotów, które klient świadomie stosuje (`--wylacz`), i zapisz listę w projekcie.
4. Ponów kontrolę do zera zgłoszeń albo listy świadomie pozostawionych.

Format tekstu: Markdown/HTML przed wysłaniem zamień na czysty tekst (`pandoc -t plain --wrap=none`),
inaczej znaczniki dają fałszywe zgłoszenia, a pozycje nie zgadzają się z plikiem źródłowym.

## 4. API usługi i CLI

```bash
curl -s --data-urlencode "text@plik.txt" -d language=pl-PL [-d level=picky] \
  [-d disabledRules=R1,R2] [-d enabledRules=R3] [-d disabledCategories=STYLE] \
  http://127.0.0.1:8010/v2/check | jq '.matches[] | {rule: .rule.id, kat: .rule.category.id, msg: .message, poz: .offset, dl: .length, prop: [.replacements[:3][].value]}'
curl -s http://127.0.0.1:8010/v2/languages | jq length        # 60 — sonda, czy usługa żyje
```
CLI (gdy usługa nie działa): `languagetool -l pl-PL plik.txt`, `--json`, `-d REGUŁY`,
`-e REGUŁY -eo` (tylko wskazane), `--disablecategories STYLE`, `--level PICKY`, `-u` (lista słów
nieznanych), `-r KATALOG` (rekurencyjnie), `-adl` (wykrycie języka), `-m JĘZYK` (język ojczysty).
Uruchomienie CLI to start JVM: 1,6 s i ok. 10 s czasu procesora na plik — przy wielu plikach używaj
usługi. Własnej instancji usługi nie uruchamiaj bez potrzeby (zajmuje ok. 1 GB RAM); jeśli trzeba,
na porcie z puli zadania: `java -cp …/languagetool-server.jar org.languagetool.server.HTTPServer --port PORT`.

Własnego słownika usługa nie przyjmuje w zapytaniu — dlatego filtr słownika w skrypcie z sekcji 3.

## 5. Bramka w potoku redakcyjnym

```bash
pandoc artykul.md -t plain --wrap=none -o "$TMPDIR/artykul.txt"
python3 …/lt_sprawdz.py "$TMPDIR/artykul.txt" --slownik slownik.txt --wylacz "$(cat lt-wylaczone.txt)" \
  > "$TMPDIR/lt.txt" || { cat "$TMPDIR/lt.txt"; exit 1; }
```
Kolejność w redakcji: treść i zrozumiałość (`fog-pl`) → LanguageTool + `hunspell`/`aspell` →
typografia (`typograf`, `typografia_pl.py`) → lektura. Typografia na końcu, bo LT w trybie picky i
tak zgłosi tylko cudzysłowy.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst po korekcie gorszy niż przed | `-a` z błędnymi propozycjami | raport + ręczne poprawki (sekcja 3) |
| setki zgłoszeń nazw własnych | brak słownika projektu | `--slownik` |
| zgłoszenia w znacznikach HTML/Markdown | wysłany plik źródłowy | `pandoc -t plain` |
| `Connection refused` na 8010 | usługa nie działa | CLI albo zgłoś administratorowi (nie restartuj usług) |
| zgłoszenia „w nawiązaniu do” w pismach | reguła stylu niepasująca do rejestru | `--wylacz W_NAWIAZANIU_DO` |
| zero zgłoszeń, a tekst potoczny | LT nie ocenia rejestru | lektura; `pllum`/redakcja |
| zła pozycja zgłoszenia po edycji | pozycje liczone dla wysłanego tekstu | ponów kontrolę po zmianach |

## 7. Łączenie z innymi programami

`narzedzia-jezykowe-pl` (aspell, hunspell, pllum + kontrola faktów), `narzedzia-tekstu-pl`
(typografia, FOG-PL, Morfeusz), `harper-cli` (angielski), `pandoc` (konwersja do tekstu), `jq`.

Licencja: LanguageTool — LGPL-2.1+; użycie usługi i CLI do korekty tekstów klienta bez ograniczeń.
