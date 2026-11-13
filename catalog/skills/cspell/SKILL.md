---
name: cspell
description: "cspell 10.3 sprawdza pisownię w plikach projektu po polsku i angielsku naraz, ze słownikiem pl_PL z odmianą (SGJP); bez własnej konfiguracji nakładka używa gotowego pliku cspell-pl. Dobrze nadaje się do Markdown, MDX, Astro, TSX, HTML, kodu i komentarzy, bo pozwala dopisać własny słownik terminów. Sięgaj po ten skill, gdy zlecenie brzmi: sprawdź literówki w tekstach strony przed publikacją, korekta pisowni w plikach MDX, Astro, TSX i Markdown, kontrola pisowni w CI, dopisz nazwy własne do słownika, dlaczego polskie słowa są zgłaszane jako błędy. Gramatykę i interpunkcję po polsku sprawdza languagetool, a pojedyncze słowa w potoku hunspell."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie cspell (alias cspell-esm bez nakładki); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0387
  program: cspell
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "10.3.6"
---

# cspell — pisownia polska i angielska w plikach projektu

## 1. Do czego służy i kiedy go użyć

`cspell` sprawdza pisownię w plikach tekstowych i w kodzie: w tekstach i w komentarzach. Na serwerze polecenie `cspell` to
nakładka, która domyślnie ładuje konfigurację polską: słowniki polski (pl_PL z odmianą, SGJP) i angielski naraz. Dzięki temu w
jednym pliku z polskim tekstem i angielskimi terminami nie ma fałszywych zgłoszeń.

Użyj `cspell`, gdy:

- teksty strony wymagają korekty pisowni przed publikacją;
- w plikach MDX, Astro, TSX, HTML lub Markdown mogą być literówki;
- potrzebna jest kontrola pisowni w CI (kod wyjścia różny od zera przy nieznanym słowie);
- trzeba dopisać nazwy własne i terminy firmowe do słownika projektu;
- polskie słowa są zgłaszane jako błędy i trzeba ustalić dlaczego.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| gramatyka i interpunkcja po polsku | `languagetool` |
| pojedyncze słowa lub tekst z potoku | `hunspell` |
| styl i ton zgodny z przewodnikiem marki | `vale` |
| typografia (cudzysłowy, twarde spacje, półpauzy) | `typografia-pl`, `typograf` |
| zrozumiałość tekstu | `fog-pl` |
| lematy i odmiana | `python-tekst-pl` |
| projekt z własną konfiguracją i samymi słownikami angielskimi | `cspell-esm` |

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/cspell` (nakładka z polską konfiguracją) |
| alias | `cspell-esm`: CSpell bez nakładki, tylko słowniki angielskie |
| wersja | 10.3.6 |
| konfiguracja domyślna | `/danaco-nexus/danaco-programs/content/cspell-pl/cspell.json` (w rejestrze: `dokumenty/cspell-pl/cspell.json`) |
| test działania | `cspell --version >/dev/null 2>&1` |
| praca | lokalnie, bez sieci, milisekundy do ułamka sekundy |

Konfiguracja, słownik własny i pułapka importu: `references/configuration-and-dictionaries.md`.

## 4. Podstawowe użycie

```bash
cspell lint --no-progress "src/**/*.{md,mdx,astro,tsx,html}"
cspell trace usługi
cspell suggestions usugi
```

| Polecenie | Działanie |
|---|---|
| `cspell lint WZORZEC` | sprawdza pliki; kod wyjścia różny od zera przy błędach |
| `--no-progress` | bez paska postępu (wymagane w skryptach i logach) |
| `--no-summary` | bez podsumowania na końcu |
| `-c plik` | własny plik konfiguracji |
| `cspell trace SŁOWO` | w którym słowniku jest słowo albo „No matches found” |
| `cspell suggestions SŁOWO` | propozycje poprawki |

Wzorce plików podawaj w cudzysłowie, żeby rozwinął je `cspell`, a nie powłoka. Kod wyjścia 0 oznacza brak błędów, a 1 co najmniej
jedno nieznane słowo.

## 5. Najważniejsza pułapka: własny cspell.json wyłącza polską konfigurację

Gdy w katalogu jest własny `cspell.json` (albo podano `-c`), nakładka nie dodaje słownika pl_PL. Polskie słowa stają się błędami:
z `"language": "en"` ten sam tekst dawał 22 zgłoszenia zamiast 3. Konfiguracja projektu musi importować polską konfigurację
ze ścieżką bezwzględną:

```json
{
  "version": "0.2",
  "import": ["/danaco-nexus/danaco-programs/content/cspell-pl/cspell.json"],
  "words": ["Danaco", "Kubernetes"]
}
```

Plik zapisze `scripts/konfiguracja-projektu.sh`. Względna ścieżka importu ze wzorca w projekcie nie działa
(`Failed to resolve configuration file`).

## 6. Procedura: korekta tekstów strony przed publikacją

1. Zapisz teksty w katalogu projektu (`src/`) w UTF-8 z polskimi znakami.
2. Jeśli projekt ma własny `cspell.json`, upewnij się, że importuje polską konfigurację (sekcja „Najważniejsza pułapka: własny cspell.json wyłącza polską konfigurację”).
3. Uruchom `bash $SKILL_DIR/scripts/zlicz-bledy.sh "src/**/*.{md,mdx,astro,tsx,html}"`. Skrypt wypisze liczbę zgłoszeń i listę
   unikalnych nieznanych słów.
4. Rozdziel zgłoszenia: literówki popraw w tekście, nazwy własne i terminy dopisz do `words`, zgubione ogonki napraw u źródła.
5. Powtórz uruchomienie skryptu `zlicz-bledy.sh`, aż wynik to `bledy=0`.
6. Kolejne kroki redakcji: gramatyka (`languagetool`), zrozumiałość (`fog-pl`), typografia (ostatnia, bo każda redakcja po niej
   wymaga powtórki).
7. Zapisz w raporcie liczbę poprawionych literówek i listę dopisanych słów z uzasadnieniem.

## 7. Przepisy

Przepisy uruchamiane używają programu `cspell` z nakładką i skryptów paczki. Oczekiwane wartości pochodzą z wyników
sprawdzonych 1 i 2 października 2026.

**Przepis 1. Wersja programu**

```bash przepis
cspell --version
# oczekiwane: 10.3
```

**Przepis 2. Literówki wykryte, polskie słowa przyjęte**

```bash przepis
printf '%s\n' 'Zażółć gęślą jaźń. Klijent kupił ekspress.' > t.md
cspell lint --no-progress t.md && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: Klijent
# oczekiwane: ekspress
# oczekiwane: kod=1
```

Zgłoszone są tylko „Klijent” i „ekspress”. Polskie słowa „Zażółć gęślą jaźń” słownik pl_PL przyjął.

**Przepis 3. Poprawny tekst daje kod 0**

```bash przepis
printf '%s\n' 'Zażółć gęślą jaźń. Klient kupił ekspres.' > ok.md
cspell lint --no-progress ok.md && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: kod=0
```

**Przepis 4. Liczba zgłoszeń i lista słów skryptem paczki**

```bash przepis
printf '%s\n' 'Zażółć gęślą jaźń. Klijent kupił ekspress.' > t.md
bash $SKILL_DIR/scripts/zlicz-bledy.sh t.md || echo "kod=$?"
# oczekiwane: bledy=2 unikalnych=2
# oczekiwane: Klijent
# oczekiwane: ekspress
# oczekiwane: kod=1
```

Skrypt kończy się kodem 1, gdy są zgłoszenia, więc nadaje się jako kontrola w CI.

**Przepis 5. Własna konfiguracja z importem i słowami**

```bash przepis
mkdir projekt
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt Danaco Kubernetes
printf '%s\n' 'Danaco kupił ekspress.' > projekt/t.md
(cd projekt && bash $SKILL_DIR/scripts/zlicz-bledy.sh t.md || true)
# oczekiwane: zapisano projekt/cspell.json
# oczekiwane: bledy=1 unikalnych=1
# oczekiwane: ekspress
```

Słowo „Danaco” zostało dopisane do `words`, więc zgłoszona jest tylko literówka „ekspress”.

**Przepis 6. Pułapka: konfiguracja tylko angielska zgłasza polskie słowa**

```bash przepis
mkdir domyslna angielska
printf '%s\n' 'Zażółć gęślą jaźń. Klijent kupił ekspress.' > domyslna/t.md
cp domyslna/t.md angielska/t.md
printf '%s\n' '{"version":"0.2","language":"en"}' > angielska/cspell.json
domyslne=$(cd domyslna && cspell lint --no-progress --no-summary t.md 2>&1 | grep -c 'Unknown word' || true)
angielskie=$(cd angielska && cspell lint --no-progress --no-summary t.md 2>&1 | grep -c 'Unknown word' || true)
echo "domyslne=$domyslne angielskie=$angielskie"
[ "$angielskie" -gt "$domyslne" ] && echo wiecej-zgloszen-z-angielska-konfiguracja
# oczekiwane: wiecej-zgloszen-z-angielska-konfiguracja
```

Własny `cspell.json` w katalogu wyłączył polską konfigurację nakładki, więc wszystkie polskie słowa stały się błędami.

**Przepis 7. Propozycje poprawki**

```bash przepis
cspell suggestions usugi
# oczekiwane: usługi
```

**Przepis 8. Zgubione ogonki to nie literówki**

```bash przepis
printf '%s\n' 'Nasze uslugi sa dobre.' > t.md
cspell lint --no-progress t.md || true
# oczekiwane: uslugi
```

Taki wynik w dużej liczbie oznacza utratę kodowania w źródle. Napraw kodowanie, a nie dopisuj tych słów do `words`.

**Przepis 9. Wzorzec plików w cudzysłowie rozwija cspell**

```bash przepis
mkdir -p src/pod
printf '%s\n' 'Klijent kupił ekspress.' > src/pod/a.md
printf '%s\n' 'Poprawny tekst.' > src/b.mdx
cspell lint --no-progress "src/**/*.{md,mdx}" && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: a.md
# oczekiwane: kod=1
```

Wzorzec w cudzysłowie obejmuje podkatalogi i oba rozszerzenia; plik `b.mdx` jest poprawny, więc zgłoszenia dotyczą tylko `a.md`.

**Przepis 10. Skrypt odrzuca niebezpieczne słowo w konfiguracji**

```bash przepis
mkdir projekt
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt 'zle"slowo' 2>&1 && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: niedozwolony znak w słowie
# oczekiwane: kod=2
```

**Przepis 11. Konfiguracja domyślna istnieje na serwerze**

```bash przepis
ls /danaco-nexus/danaco-programs/content/cspell-pl/cspell.json /danaco-nexus/danaco-programs/documents/cspell-pl/cspell.json 2>/dev/null | head -n 1
# oczekiwane: cspell-pl/cspell.json
```

Plik leży w jednym z dwóch miejsc: pod nazwą działu `tresci` albo `dokumenty`. Skrypt `konfiguracja-projektu.sh` wybiera istniejące.

**Przepis 12. Czysty tekst w skrypcie liczącym**

```bash przepis
printf '%s\n' 'Zażółć gęślą jaźń. Klient kupił ekspres.' > ok.md
bash $SKILL_DIR/scripts/zlicz-bledy.sh ok.md && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: bledy=0 unikalnych=0
# oczekiwane: kod=0
```

**Przepis 13. Ta sama literówka dwa razy to jedno unikalne słowo**

```bash przepis
printf '%s\n' 'Klijent kupił ekspres.' 'Drugi Klijent też kupił.' > t.md
bash $SKILL_DIR/scripts/zlicz-bledy.sh t.md || true
# oczekiwane: bledy=2 unikalnych=1
# oczekiwane: Klijent
```

Liczba zgłoszeń mówi, ile razy trzeba poprawić tekst, a liczba unikalnych słów, ile wpisów trzeba rozważyć w `words`.

**Przepis 14. Kilka plików naraz**

```bash przepis
printf '%s\n' 'Klijent kupił ekspres.' > a.md
printf '%s\n' 'Poprawny tekst.' > b.md
printf '%s\n' 'Ekspress działa.' > c.md
bash $SKILL_DIR/scripts/zlicz-bledy.sh a.md b.md c.md || true
# oczekiwane: bledy=2 unikalnych=2
```

**Przepis 15. Brak argumentów to błąd użycia**

```bash przepis
bash $SKILL_DIR/scripts/zlicz-bledy.sh 2>&1 && kod=0 || kod=$?; echo kod=$kod
# oczekiwane: Użycie: zlicz-bledy.sh
# oczekiwane: kod=2
```

**Przepis 16. Konfiguracja projektu bez dodatkowych słów**

```bash przepis
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt
grep -c '"import"' projekt/cspell.json
grep -c '"words": \[\]' projekt/cspell.json
# oczekiwane: zapisano projekt/cspell.json
# oczekiwane: 1
```

Plik zawiera import polskiej konfiguracji i pustą listę `words`, do której dopisujesz tylko poprawne słowa.

**Przepis 17. Słowa z polskimi znakami w konfiguracji**

```bash przepis
mkdir projekt
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt Łódź Kraków Żywiec
grep -c 'Żywiec' projekt/cspell.json
# oczekiwane: 1
```

**Przepis 18. Wygenerowany cspell.json jest poprawnym JSON**

```bash przepis
mkdir projekt
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt Danaco Łódź > /dev/null
python3 -c "import json; d=json.load(open('projekt/cspell.json', encoding='utf-8')); print(d['version'], len(d['words']), d['import'][0].endswith('cspell.json'))"
# oczekiwane: 0.2 2 True
```

Plik ma wersję konfiguracji 0.2, listę dwóch słów i bezwzględny import polskiej konfiguracji.

**Przepis 19. Projekt z poprawioną konfiguracją przechodzi kontrolę**

```bash przepis
mkdir projekt
bash $SKILL_DIR/scripts/konfiguracja-projektu.sh projekt Danaco > /dev/null
printf '%s\n' 'Danaco przygotowuje ekspres do kawy dla klienta.' > projekt/t.md
(cd projekt && bash $SKILL_DIR/scripts/zlicz-bledy.sh t.md && kod=0 || kod=$?; echo kod=$kod)
# oczekiwane: bledy=0 unikalnych=0
# oczekiwane: kod=0
```

Poprawny polski tekst z nazwą własną z `words` przechodzi kontrolę bez zgłoszeń.

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki „Unknown word” w poprawnym polskim tekście | `cspell.json` w projekcie bez importu polskiej konfiguracji | import bezwzględny (sekcja „Najważniejsza pułapka: własny cspell.json wyłącza polską konfigurację”) |
| `Failed to resolve configuration file` | względna ścieżka importu | ścieżka bezwzględna |
| dziesiątki zgłoszeń słów bez ogonków | tekst wklejony z utratą kodowania | napraw kodowanie źródła |
| nazwy własne zgłaszane jako błędy | brak wpisów w `words` | dopisz do `words` w `cspell.json` |
| kod wyjścia 1 w CI | każde nieznane słowo | dopisz poprawne słowa, popraw literówki |
| wzorzec rozwinięty przez powłokę | brak cudzysłowu | `"src/**/*.md"` |
| polskie słowa nadal błędne po imporcie | zła ścieżka konfiguracji | sprawdź plik poleceniem `ls` (przepis 11) |
| `cspell-esm` zgłasza polskie słowa | alias bez nakładki, słowniki angielskie | użyj `cspell` |
| tekst w innej kodowaniu niż UTF-8 | wejście w starej stronie kodowej | skonwertuj do UTF-8 |

### 8.1. Jak rozstrzygać zgłoszenia

| Zgłoszenie | Decyzja |
|---|---|
| literówka („Klijent”, „ekspress”) | popraw w tekście |
| nazwa własna lub marka („Danaco”) | dopisz do `words` |
| termin firmowy lub techniczny | dopisz do `words`, jeśli używasz go konsekwentnie |
| słowo bez ogonków („uslugi”) | napraw kodowanie źródła |
| angielski termin w polskim zdaniu | zwykle znany słownikowi angielskiemu; jeśli nie, dopisz do `words` |
| skrót lub kod („SKU”, „NIP”) | dopisz do `words`, jeśli występuje w wielu miejscach |
| słowo w innej odmianie | słownik pl_PL zna odmianę słów pospolitych; dla nazw własnych dopisz formy |
| słowo, które jest błędem, ale powtarza się często | popraw wszędzie, nie dopisuj do `words` |

### 8.2. Zasady prowadzenia słownika projektu

1. Jeden plik `cspell.json` w korzeniu projektu, wersjonowany razem z tekstami.
2. Lista `words` zawiera tylko słowa poprawne, bez literówek, dopisane po sprawdzeniu u klienta lub w źródle.
3. Każdy wpis ma uzasadnienie w historii zmian (nazwa marki, produkt, termin branżowy).
4. Import polskiej konfiguracji zawsze bezwzględny (przepis 5).
5. Po dopisaniu słów uruchom kontrolę ponownie i sprawdź, że liczba zgłoszeń spadła tylko o dopisane słowa.
6. Raz na jakiś czas przejrzyj `words`: usuń słowa, które przestały występować w tekstach.

### 8.3. Miejsce w łańcuchu redakcji tekstu

1. **Treść i zrozumiałość** (`fog-pl`): upraszczaj, zanim poprawiasz szczegóły.
2. **Pisownia** (`cspell` ze słownikiem projektu) i **gramatyka** (`languagetool`).
3. **Typografia** (`typograf`, potem skrypt półpauz i twardych spacji): ostatnia, bo każda redakcja treści po niej wymaga
   powtórki.
4. **Kontrola końcowa:** `cspell` z kodem 0, typografia bez uwag, FOG-PL w progu dla odbiorcy.

Kolejność ma znaczenie, ponieważ poprawki pisowni zmieniają tekst, a typografia musi być wykonana na ostatecznej wersji.

### 8.4. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „sprawdź pisownię strony” | `bash scripts/zlicz-bledy.sh "src/**/*.{md,mdx,astro,tsx,html}"` |
| „dopisz nazwy do słownika” | `bash scripts/konfiguracja-projektu.sh . Nazwa1 Nazwa2` |
| „kontrola w CI” | `cspell lint --no-progress "WZORZEC"`; kod różny od zera blokuje scalenie |
| „jak to się pisze” | `cspell suggestions słowo` |
| „czy słowo jest w słowniku” | `cspell trace słowo` |
| „tekst bez ogonków” | napraw kodowanie, potem ponownie `cspell lint` |

### 8.5. Kontrola w CI

Przykład kroku, który blokuje scalenie zmian przy nieznanych słowach (ilustracja, nie przepis uruchamiany):

```bash
set -e
cspell lint --no-progress "src/**/*.{md,mdx,astro,tsx,html}"
```

Z `set -e` kod 1 z `cspell` przerywa skrypt. Jeśli ma powstać raport, użyj skryptu `zlicz-bledy.sh`: zapisuje liczbę zgłoszeń i
unikalne słowa, a kod wyjścia 1 pozostawia do obsłużenia przez CI. Zasady kontroli:

- kontrola działa na tych samych wzorcach plików, co korekta ręczna, żeby wyniki były porównywalne;
- kontrola korzysta z `cspell.json` z repozytorium, więc dopisanie słowa do `words` jest zmianą widoczną w przeglądzie;
- nie wyłączaj sprawdzania pisowni dla całych katalogów tylko po to, żeby kontrola przeszła;
- wyniki kontroli zapisuj w logu CI razem z listą unikalnych słów.

### 8.6. Co zapisać w raporcie z korekty

1. Wzorzec plików i liczbę sprawdzonych plików.
2. Liczbę zgłoszeń przed i po korekcie.
3. Listę poprawionych literówek (przed i po).
4. Listę słów dopisanych do `words` wraz z uzasadnieniem.
5. Informację o ewentualnych zgubionych ogonkach i naprawie kodowania.
6. Kroki redakcji wykonane po pisowni (gramatyka, zrozumiałość, typografia).

### 8.7. Dodatkowe pytania

**Czy `cspell` sprawdza także komentarze w kodzie?**
Tak, program sprawdza teksty i komentarze w plikach różnych typów; napisy w kodzie wymagają konfiguracji słownika terminów.

**Co z plikami, których nie chcę sprawdzać?**
Nie podawaj ich we wzorcu. Nie wyłączaj sprawdzania dla katalogu tylko po to, żeby uciszyć zgłoszenia.

**Jak sprawdzić jeden plik?**
`cspell lint --no-progress plik.md`.

**Czy `cspell` poprawia tekst?**
Nie. Zgłasza nieznane słowa; poprawki wprowadza człowiek. Propozycje daje `cspell suggestions`.

**Czy wynik zależy od sieci?**
Nie. Słowniki są lokalne, a czas sprawdzenia to ułamek sekundy.

## 9. Weryfikacja wyniku

1. `cspell` kończy się kodem 0 na wszystkich plikach tekstowych projektu.
2. Lista słów w `words` zawiera tylko nazwy własne i terminy, nie literówki.
3. Konfiguracja projektu importuje polską konfigurację serwera.
4. W tekście nie ma zgubionych ogonków.
5. Po korekcie pisowni wykonano gramatykę (`languagetool`) i zrozumiałość (`fog-pl`).
6. Typografia (cudzysłowy, twarde spacje) wykonana jako ostatnia.
7. Wynik zapisany: liczba poprawek, lista dopisanych słów i uzasadnienie.

## 10. Pytania, które padają najczęściej

**Dlaczego `cspell` zgłasza polskie słowa?**
W katalogu jest własny `cspell.json` bez importu polskiej konfiguracji. Dodaj import (sekcja „Najważniejsza pułapka: własny cspell.json wyłącza polską konfigurację”).

**Jak dopisać nazwę firmy?**
Do `words` w `cspell.json` projektu; skrypt `konfiguracja-projektu.sh` zrobi to za Ciebie.

**Czy `cspell` sprawdza gramatykę?**
Nie. Sprawdza pisownię słów. Gramatykę i interpunkcję sprawdza `languagetool`.

**Jak użyć w CI?**
`cspell lint --no-progress "WZORZEC"`; kod różny od zera blokuje scalenie.

**Czym jest `cspell-esm`?**
CSpell bez nakładki, z samymi słownikami angielskimi. Do projektów z własną, kompletną konfiguracją.

## 11. Łączenie z innymi programami

- `languagetool`: gramatyka i interpunkcja po polsku.
- `hunspell`: pojedyncze słowa i tekst z potoku.
- `vale`: przewodnik stylu marki.
- `fog-pl`: zrozumiałość tekstu po korekcie.
- `typograf`: typografia jako ostatni krok.
- `python-tekst-pl`: lematy i odmiana, gdy trzeba ustalić formę słowa.

## 12. Pliki paczki

- `references/configuration-and-dictionaries.md` — sięgnij przy własnym `cspell.json`, słowach własnych, trace i suggestions, zgubionych ogonkach i aliasie `cspell-esm`.
- `scripts/konfiguracja-projektu.sh` — zapisuje `cspell.json` z importem polskiej konfiguracji i słowami własnymi.
- `scripts/zlicz-bledy.sh` — liczy zgłoszenia i wypisuje unikalne nieznane słowa; użyj jako kontroli w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cspell` · danaco-id-0387 · plik `SKILL.md`
