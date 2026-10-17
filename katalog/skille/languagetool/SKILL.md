---
name: languagetool
description: "Sprawdza pisownię, gramatykę, interpunkcję i styl tekstu polskiego (LanguageTool 6.6): brak przecinków przed czy, bo, który, literówki, niezalecane zwroty, powtórzenia, liczby z jednostkami; usługa HTTP na 127.0.0.1:8010 do pracy hurtowej i integracji oraz CLI do pojedynczych plików, raport ze słownikiem projektu. Używaj zawsze, gdy pada: sprawdź pisownię, korekta tekstu, błędy językowe, interpunkcja, kontrola korekty przed publikacją, sprawdź e-mail, ofertę albo treść strony po polsku. Tekst angielski sprawdza harper-cli, typografię typograf i typografia-pl, zrozumiałość fog-pl, sam słownik hunspell."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (JDK 21) oraz usługa HTTP 127.0.0.1:8010; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0410
  program: languagetool
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "6.6"
---

# languagetool

LanguageTool 6.6 (`/danaco-nexus/danaco-programs/serwery/languagetool`) działa na serwerze na dwa
sposoby. Usługa HTTP `danaco-nexus-languagetool` na **127.0.0.1:8010** (60 języków) odpowiada
w ułamku sekundy i jest pierwszym wyborem. Polecenie `languagetool` (nakładka na
`languagetool-commandline.jar`, JDK 21) startuje JVM przy każdym wywołaniu — 2–10 s i kilka rdzeni,
więc nadaje się do pojedynczych plików, gdy usługa nie działa.

## Co wykrywa, a czego nie (pomiar na 20 zdaniach z typowymi błędami)

| Błąd | Wykryty | Reguła (kategoria) | Propozycja |
|---|---|---|---|
| „Nie wiem czy przyjdzie”, „kurtkę bo było zimno” | tak | BRAK_PRZECINKA_CZY, BRAK_PRZECINKA_SPOJNIK_PROSTY (PUNCTUATION) | przecinek |
| „zespołu którzy pracowali” | tylko przecinek | BRAK_PRZECINKA_KTORY | niezgodność „zespołu… którzy” zostaje |
| poszłem, wziąść, klijenta, na codzień | tak | PL_SIMPLE_REPLACE, MORFOLOGIK_RULE_PL_PL (TYPOS) | poprawne |
| wogóle, przyszłem | tak | MORFOLOGIK_RULE_PL_PL | **złe**: „Ogóle”, „Przyszłej” |
| w każdym bądź razie, w temacie, odnośnie umowy | tak | STYLE, REDUNDANCY | poprawne |
| „w Środę”, „Mi się wydaje”, „bardzo bardzo”, „100zł” | tak | DNI_TYGODNIA, ZAIMKI_KROTKIE, WORD_REPEAT_RULE, JEDNOSTKA_LICZBA | poprawne |
| „w nawiązaniu do rozmowy” | zgłoszone | W_NAWIAZANIU_DO (STYLE) | fałszywe w pismach urzędowych |
| rejestr potoczny, wielka litera w „Pana Nowaka” | nie | — | — |

Wnioski: interpunkcja, ortografia i zwroty niezalecane to mocna strona. Zgłoszenie jest zwykle
trafne, ale propozycję wybiera człowiek. Nazwy własne spoza słownika (Danaco, Nexus) wracają jako
literówki — filtruj je słownikiem projektu. Program nie ocenia rejestru ani składni zdań złożonych;
dla tekstu angielskiego z `motherTongue=pl` nie wykrywa kalek (eventually, actual).

Tryb `picky` (`level=picky`, w CLI `--level PICKY`) dodaje m.in. CUDZYSLOW_DRUKARSKI (`"tak"` →
`„tak”`). Wielokropka `...` ani dywizu zamiast półpauzy nie zgłasza — to robią `typograf`
i `typografia-pl`.

## Przepisy

### Raport z usługi ze słownikiem projektu

```bash przepis
printf 'Nie wiem czy przyjdzie. Poszłem do domu.\nFirma Danaco ma 100zł.\n' > tekst.txt
printf 'Danaco\n' > slownik.txt
python3 "$SKILL_DIR/scripts/lt_sprawdz.py" tekst.txt --slownik slownik.txt || echo "kod=$?"
# oczekiwane: 1:5	PUNCTUATION	BRAK_PRZECINKA_CZY	wiem czy -> wiem, czy
# oczekiwane: PL_SIMPLE_REPLACE	Poszłem -> Poszedłem
# oczekiwane: JEDNOSTKA_LICZBA	100zł -> 100 zł
# oczekiwane: zgloszen: 3
# oczekiwane: kod=1
```

Skrypt wysyła plik do usługi częściami po akapitach (do 20 000 znaków), pomija zgłoszenia pisowni
słów ze słownika, podaje `wiersz:kolumna` w pliku i niczego nie zmienia. Kod 0 — czysto, 1 — są
zgłoszenia, 2 — usługa niedostępna. Opcje: `--picky`, `--wylacz REG1,REG2`, `--jezyk en-US`,
`--json`. Plik 80 KB (4000 zdań) — około 3 s.

### CLI bez usługi: zgłoszenia i kod wyjścia

```bash przepis
printf 'To jest tekst z błendem. Poszłem do domu.\n' > t.txt
languagetool -l pl-PL t.txt 2>/dev/null | grep -o 'Rule ID: [A-Z_]*'
languagetool -l pl-PL t.txt > /dev/null 2>&1; echo "kod=$?"
# oczekiwane: Rule ID: MORFOLOGIK_RULE_PL_PL
# oczekiwane: Rule ID: PL_SIMPLE_REPLACE
# oczekiwane: kod=0
# limit: 300
```

CLI kończy się kodem 0 także po znalezieniu błędów. W skryptach licz pozycje `matches` z `--json`
albo używaj `scripts/lt_sprawdz.py`. Statystyki czasu idą na stderr — bierz tylko stdout.

### Automatyczna poprawka tylko jednoznacznej reguły

```bash przepis
printf 'Nie wiem czy przyjdzie. Firma ma 100zł.\n' > t.txt
languagetool -l pl-PL -a -eo -e JEDNOSTKA_LICZBA t.txt 2>/dev/null > poprawiony.txt
cat poprawiony.txt
# oczekiwane: Nie wiem czy przyjdzie. Firma ma 100 zł.
# limit: 300
```

**Nie używaj `-a` bez `-eo -e`.** Na 20 zdaniach pełne `-a` wpisało „Ogóle nie rozumiem”,
„Przyszłej, zobaczyłem”, a zamiana zwrotu „w nawiązaniu do” wprowadziła nowy błąd interpunkcyjny.
Automat dopuszczaj tylko dla reguł jednoznacznych (`JEDNOSTKA_LICZBA`, `WORD_REPEAT_RULE`)
i zawsze z przeglądem `diff`.

## API usługi

```bash
curl -s --data-urlencode "text@plik.txt" -d language=pl-PL [-d level=picky] \
  [-d disabledRules=R1,R2] [-d enabledRules=R3] [-d disabledCategories=STYLE] \
  http://127.0.0.1:8010/v2/check | jq '.matches[] | {rule: .rule.id, kat: .rule.category.id, msg: .message, poz: .offset, dl: .length}'
curl -s http://127.0.0.1:8010/v2/languages | jq length        # 60 — usługa żyje
```

Usługa nie przyjmuje własnego słownika w zapytaniu — dlatego filtr w skrypcie. Przydatne opcje CLI:
`--json`, `-d REGUŁY`, `-e REGUŁY -eo`, `--disablecategories STYLE`, `--level PICKY`, `-u` (słowa
nieznane), `-r KATALOG`, `-adl` (wykrycie języka), `-m JĘZYK` (język ojczysty). Własnej instancji
usługi nie uruchamiaj bez potrzeby (około 1 GB RAM); usługi systemowej nie restartuj sam.

## Postępowanie ze zgłoszeniami

1. TYPOS — popraw albo, gdy to nazwa własna, dopisz do słownika projektu.
2. PUNCTUATION, GRAMMAR, CASING, NUMBERS — zwykle poprawiaj, ale czytaj całe zdanie, bo poprawka
   bywa częściowa („zespołu, którzy” wymaga „zespołu, który pracował”).
3. STYLE, REDUNDANCY — decyzja redakcyjna; w pismach urzędowych wyłącz zwroty świadomie stosowane
   przez klienta (`--wylacz W_NAWIAZANIU_DO,W_TEMACIE`) i zapisz listę w projekcie.
4. Markdown i HTML zamień najpierw na czysty tekst (`pandoc -t plain --wrap=none`) — znaczniki
   dają fałszywe zgłoszenia i przesuwają pozycje.
5. Ponów kontrolę do zera zgłoszeń albo listy świadomie pozostawionych.

Kolejność w redakcji: treść i zrozumiałość (`fog-pl`) → `languagetool` i `hunspell` → typografia
(`typograf`, `typografia-pl`) → lektura.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst po korekcie gorszy niż przed | `-a` z błędnymi propozycjami | raport i ręczne poprawki |
| setki zgłoszeń nazw własnych | brak słownika projektu | `--slownik` |
| zgłoszenia w znacznikach | wysłany plik Markdown albo HTML | `pandoc -t plain` |
| `Connection refused` na 8010, kod 2 skryptu | usługa nie działa | CLI; zgłoś administratorowi |
| kod 0 mimo błędów | zachowanie CLI | `--json` albo skrypt |
| zero zgłoszeń w tekście potocznym | program nie ocenia rejestru | lektura, redakcja |
| zła pozycja po edycji | pozycje liczone dla wysłanego tekstu | ponów kontrolę |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/lt_sprawdz.py` | korekta pliku przez usługę: raport `wiersz:kolumna`, słownik projektu, wyłączone reguły, kod wyjścia do kontroli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `languagetool` · danaco-id-0410 · plik `SKILL.md`
