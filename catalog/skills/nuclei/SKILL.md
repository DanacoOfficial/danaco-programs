---
name: nuclei
description: "nuclei 3.11.1: skaner podatności i błędnych konfiguracji oparty na deklaratywnych szablonach YAML. Wysyła żądania HTTP, DNS, TCP i SSL do wskazanego celu i sprawdza odpowiedź względem reguł: odsłonięte pliki wrażliwe (.env, kopie zapasowe, .git), znane CVE, panele, ujawnione wersje technologii, błędne konfiguracje. Na serwerze leży ponad 13 tysięcy szablonów społeczności. OBOWIĄZKOWO użyj do audytu bezpieczeństwa własnej witryny lub aplikacji klienta przed wdrożeniem, do pisania własnych szablonów i wyciągania wersji z odpowiedzi. Skanuj tylko własne zasoby albo za pisemną zgodą właściciela, zawsze z opcją duc i zawężonym zestawem szablonów."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0076
  program: nuclei
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.11.1"
---

# nuclei

Skill opisuje program `nuclei` (Nuclei Engine v3.11.1, ProjectDiscovery), zainstalowany na serwerze
danaco-nexus. Program sprawdza żywą usługę sieciową szablonami YAML i zgłasza trafienia.

## Do czego służy

`nuclei` wysyła żądania HTTP, DNS, TCP i SSL do wskazanego celu i porównuje odpowiedź z regułami zapisanymi
w szablonach YAML. Szablon opisuje, czego szukać (ścieżka, metoda, nagłówki), i jak rozpoznać trafienie
(dopasowanie słowa, wyrażenia regularnego, kodu statusu). Są dwa tryby pracy:

- **Szablony społeczności** (`nuclei-templates`): 13 622 gotowe reguły na znane CVE, domyślne
  poświadczenia, ujawnione pliki i panele. Leżą we wspólnej pamięci
  `/danaco-nexus/danaco-cache/packages/nuclei-templates` (klon git z 10.10.2026); nakładka `nuclei` wskazuje je
  zmienną `NUCLEI_TEMPLATES_DIR`, więc `-id`, `-tags` i `-severity` działają bez `-t`.
- **Własne szablony**: reguły napisane pod konkretną aplikację klienta, na przykład sprawdzenie, czy plik
  `.env`, kopia bazy lub panel deweloperski nie wyciekły do publicznego dostępu po wdrożeniu. To
  najpraktyczniejsze zastosowanie na tym serwerze.

Najważniejsze cechy programu:

- format szablonu jest deklaratywny i czytelny, więc regułę może zrecenzować osoba bez umiejętności
  programowania,
- jeden silnik obsługuje wiele protokołów ze spójną składnią matcherów i ekstraktorów,
- wynik można zapisać maszynowo (`-jsonl`) do raportu,
- ekstraktory pozwalają wyciągać wartości (na przykład wersje usług), a nie tylko wykrywać problem,
- praca odbywa się na CPU, a sieć służy wyłącznie do kontaktu z celem.

## Zasada nadrzędna: zakres i zgoda

`nuclei` wysyła prawdziwe żądania do działającej usługi. Skanuj wyłącznie własne zasoby albo zasoby klienta
w ramach uzgodnionego zlecenia, za pisemną zgodą właściciela. Skan cudzych hostów bez upoważnienia jest
niedozwolony w większości jurysdykcji, niezależnie od intencji. Przed skanem ustal na piśmie listę hostów,
okno czasowe, kontakt na wypadek problemu i dopuszczalne tempo.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| audyt własnej witryny lub API pod kątem podatności | `nuclei` | pierwszy wybór dla żywej usługi |
| sprawdzenie ujawnionych plików (`.env`, `.git`, kopie) | `nuclei` | własny szablon z matcherem treści |
| wyciągnięcie wersji technologii z odpowiedzi | `nuclei` | ekstraktor w szablonie |
| powtarzalne sprawdzenia na wielu hostach | `nuclei` | lista celów i jeden raport |
| analiza statyczna kodu źródłowego | `semgrep` | `nuclei` nie czyta plików źródłowych |
| podatności w zależnościach i obrazach | `osv-scanner`, `grype`, `trivy` | analiza składu, nie żywej usługi |
| pełny audyt aplikacji z interfejsem | `zap` | skaner o szerszym zakresie |
| audyt TLS serwera | `testssl.sh` | szczegółowe sprawdzenie szyfrów |
| jedno proste sprawdzenie nagłówka | `curl -I` | szybszy niż silnik szablonów |
| konfiguracja poczty domeny | `checkdmarc` | zupełnie inny obszar |

Kryterium rozstrzygające: jeśli sprawdzenie wymaga wysłania prawdziwego żądania do działającej usługi,
to domena `nuclei`. Jeśli chodzi o analizę plików, kodu lub obrazu bez żywego serwisu po drugiej stronie,
wybierz inny program.

### Czego nuclei nie robi

- Nie analizuje kodu źródłowego ani składu oprogramowania.
- Nie zastępuje ręcznego testu penetracyjnego.
- Nie gwarantuje wykrycia wszystkich podatności; brak trafień znaczy tylko, że użyte szablony ich nie
  znalazły.
- Nie koduje wyniku w kodzie wyjścia. Kod wynosi 0 niezależnie od liczby trafień.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `nuclei` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/nuclei` |
| Wersja | Nuclei Engine v3.11.1 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Konfiguracja | `/danaco-nexus/danaco-cache/accounts/<konto>/nuclei` (zmienna `NUCLEI_CONFIG_DIR` z nakładki) |
| Szablony społeczności | `/danaco-nexus/danaco-cache/packages/nuclei-templates` (zmienna `NUCLEI_TEMPLATES_DIR`) |
| Pamięć podręczna | `/danaco-nexus/danaco-cache/accounts/<konto>/xdg/nuclei` |
| Test działania | `nuclei -version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Własne szablony i wyniki trzymaj w katalogu projektu
albo w `$TMPDIR`. Szablony społeczności aktualizuje administrator poleceniem
`git -C /danaco-nexus/danaco-cache/packages/nuclei-templates pull`, nie sam program.

## Krytyczna pułapka: opcja duc

Bez `-duc` (`--disable-update-check`) `nuclei` przy każdym uruchomieniu łączy się z serwerami
ProjectDiscovery i próbuje sam zaktualizować szablony we wspólnym katalogu, także przy `-validate`
jednego pliku. Wspólne szablony zmienia tylko `git pull` administratora, więc zawsze dodawaj `-duc`
jako pierwszą opcję:

```bash
nuclei -duc -u https://cel -id git-config        # szablon społeczności po identyfikatorze
nuclei -duc -u https://cel -t szablon.yaml       # własny szablon
```

Bez `-t`, `-id` i `-tags` skan obejmuje wszystkie 13 622 szablony społeczności, czyli tysiące żądań do
celu. Na celu klienta zawsze zawężaj zestaw (`-tags`, `-severity`, `-id`). Szczegóły konfiguracji:
`references/opcje-i-konfiguracja.md`.

## Zasady uruchamiania

1. **Zawsze `-duc` jako pierwsza opcja.** To chroni przed pobraniem dużych danych.
2. **Najpierw walidacja.** `nuclei -duc -validate -t szablon.yaml`, dopiero potem skan.
3. **Pliki szablonów wprost.** Podawaj `-t a.yaml -t b.yaml` zamiast katalogu z innymi plikami, i
   przekierowuj wejście z `/dev/null`.
4. **Tempo ograniczone.** Na celu produkcyjnym używaj `-rl 10` do `-rl 50`, `-c 5` i `-timeout 10`.
5. **Wynik z `-jsonl`.** Kod wyjścia nie koduje liczby trafień.
6. **Ręczna weryfikacja trafień.** Każde trafienie sprawdź `curl`em, zanim trafi do raportu.
7. **Zakres na piśmie.** Skan poza zakresem jest naruszeniem prawa.
8. **Port metryk.** Przy `-v` ustaw `-mp PORT_Z_PULI`, bo domyślny port metryk nie należy do puli zadania.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-duc` | wyłącza kontrolę i pobieranie aktualizacji |
| `-u`, `-l` | pojedynczy cel, plik z listą celów |
| `-t` | plik lub katalog szablonów |
| `-validate` | sprawdza składnię szablonów bez skanowania |
| `-tl`, `-td` | lista szablonów, pełna treść szablonu |
| `-severity`, `-tags`, `-id` | filtry po wadze, tagach i identyfikatorze |
| `-jsonl`, `-o` | wynik JSON w wierszach i zapis do pliku |
| `-silent`, `-stats` | tryb cichy z paskiem stanu |
| `-debug-req`, `-debug-resp` | zrzut żądania i odpowiedzi |
| `-rl`, `-c`, `-timeout` | limit żądań, współbieżność, limit czasu |

Pełny opis opcji, konfiguracji i pola wyniku JSON: `references/opcje-i-konfiguracja.md`.

## Anatomia szablonu w skrócie

```yaml
id: nexus-env-exposure
info:
  name: Odsloniety plik .env
  severity: critical
  tags: nexus,exposure
http:
  - method: GET
    path:
      - "{{BaseURL}}/.env"
    matchers:
      - type: word
        words: ["DB_PASSWORD", "APP_KEY"]
        condition: and
```

Matchery mają typy `word`, `regex`, `status`, `size`, `binary` i `dsl`. Ekstraktory wyciągają wartości z
odpowiedzi. Pełny opis składni, protokołów poza HTTP i pułapek YAML: `references/szablony-i-matchery.md`.
Gotowe szablony leżą w `assets/`.

## Przepisy

Przepisy uruchamiane używają lokalnego celu próbnego (`scripts/cel-probny.py`), uruchamianego i zamykanego
przez `scripts/skan-na-celu-probnym.sh`. Cel nasłuchuje wyłącznie na `127.0.0.1`, a numer portu wybiera
system. Cel ma trzy tryby: `klasyczny` (odsłonięty `.env`, nagłówki z wersją, `/admin/config.json`),
`spa` (kod 200 dla każdej ścieżki) i `czysty` (kod 404 wszędzie). Wyniki skanów trafiają na standardowe
wyjście, więc przepisy łączą wyjście błędów z wyjściem (`2>&1`).

### Przepis 1: wersja silnika

```bash przepis
nuclei -version 2>&1 | grep -o 'Nuclei Engine Version: v3.11.1'
# oczekiwane: Nuclei Engine Version: v3.11.1
```

### Przepis 2: walidacja własnego szablonu

```bash przepis
nuclei -duc -validate -t "$SKILL_DIR/assets/env-exposure.yaml" </dev/null 2>&1 | grep -o 'All templates validated successfully'
# oczekiwane: All templates validated successfully
```

### Przepis 3: skan z trafieniem

Szablon `assets/env-exposure.yaml` dopasowuje oba słowa `DB_PASSWORD` i `APP_KEY` na ścieżce `/.env`.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" 2>&1 | grep -o 'nexus-env-exposure' | sort -u
# oczekiwane: nexus-env-exposure
```

### Przepis 4: liczba trafień w podsumowaniu

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" 2>&1 | grep -o '1 matches found'
# oczekiwane: 1 matches found
```

### Przepis 5: dwa szablony naraz

Drugi szablon wykrywa nagłówek `Server` z wersją i ma niską wagę.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" -t "$SKILL_DIR/assets/server-header.yaml" 2>&1 | grep -o 'nexus-server-header-version' | sort -u
# oczekiwane: nexus-server-header-version
```

### Przepis 6: filtr po wadze

Z filtrem `critical` zostaje tylko szablon o tej wadze.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" -t "$SKILL_DIR/assets/server-header.yaml" -severity critical 2>&1 | grep -o 'nexus-[a-z-]*' | sort -u
# oczekiwane: nexus-env-exposure
```

### Przepis 7: filtr po tagu

Tag `tech` ma tylko szablon nagłówka z wersją.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" -t "$SKILL_DIR/assets/server-header.yaml" -tags tech 2>&1 | grep -o 'nexus-[a-z-]*' | sort -u
# oczekiwane: nexus-server-header-version
```

### Przepis 8: wynik JSON do dalszego przetwarzania

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/env-exposure.yaml" -jsonl -o wynik.jsonl >/dev/null 2>&1
jq -r '."template-id"' wynik.jsonl | sort -u
# oczekiwane: nexus-env-exposure
```

### Przepis 9: kontrola negatywna

Szablon nie powinien dawać trafień na celu bez podatności.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" czysty -t "$SKILL_DIR/assets/env-exposure.yaml" 2>&1 | grep -o 'No results found'
# oczekiwane: No results found
```

### Przepis 10: ekstraktor wersji

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -t "$SKILL_DIR/assets/version-extractor.yaml" 2>&1 | grep -o '1.3.0-dev' | sort -u
# oczekiwane: 1.3.0-dev
```

### Przepis 11: aplikacja jednostronicowa, szablon naiwny

Szablon `assets/naiwny-status.yaml` dopasowuje sam kod statusu i na aplikacji z kodem 200 wszędzie daje
trzy fałszywe trafienia.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" spa -t "$SKILL_DIR/assets/naiwny-status.yaml" 2>&1 | grep -o '3 matches found'
# oczekiwane: 3 matches found
```

### Przepis 12: aplikacja jednostronicowa, szablon dopasowujący treść

Szablon `assets/env-odsloniety.yaml` wymaga składni pliku `.env` i wyklucza odpowiedź HTML.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" spa -t "$SKILL_DIR/assets/env-odsloniety.yaml" 2>&1 | grep -o '1 matches found'
# oczekiwane: 1 matches found
```

### Przepis 13: szablon społeczności po identyfikatorze

Cel próbny w trybie `klasyczny` odsłania `/.git/config`; szablon `git-config` pochodzi z katalogu
społeczności, bez opcji `-t`.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -id git-config -silent 2>&1 | grep -o 'git-config' | sort -u
# oczekiwane: git-config
```

### Przepis 14: wykaz szablonów społeczności według tagu

```bash przepis
nuclei -duc -tl -tags git 2>/dev/null > wykaz.txt
grep -x 'http/exposures/configs/git-config.yaml' wykaz.txt
# oczekiwane: http/exposures/configs/git-config.yaml
```

### Przepis 15: zestaw zawężony tagiem na celu próbnym

Tag `git` obejmuje 21 szablonów; na celu próbnym trafia tylko ujawniony `/.git/config`.

```bash przepis
sh "$SKILL_DIR/scripts/skan-na-celu-probnym.sh" klasyczny -tags git -silent -jsonl -o git.jsonl >/dev/null 2>&1
jq -r '."template-id"' git.jsonl | sort -u
# oczekiwane: git-config
```

### Przepis 16: skan witryny klienta

```bash przepis-bez-uruchomienia
# powód: wymaga adresu witryny klienta w zmiennej CEL oraz pisemnej zgody właściciela na skan
nuclei -duc -silent -rl 10 -c 5 -timeout 10 -u "$CEL" -t "$SKILL_DIR/assets/env-odsloniety.yaml" -jsonl -o wynik-klienta.jsonl
```

### Przepis 17: lista celów z pliku zakresu

```bash przepis-bez-uruchomienia
# powód: wymaga pliku zakres.txt z listą hostów objętych pisemną zgodą klienta
nuclei -duc -silent -rl 10 -l zakres.txt -t "$SKILL_DIR/assets/ujawnione-wersje.yaml" -jsonl -o wersje.jsonl
```

### Przepis 18: podgląd własnych szablonów

```bash przepis-bez-uruchomienia
# powód: lista szablonów w tej wersji wypisuje także nagłówek o katalogu szablonów społeczności, a wynik zależy od środowiska
nuclei -duc -tl -t "$SKILL_DIR/assets/env-exposure.yaml"
nuclei -duc -td -t "$SKILL_DIR/assets/env-exposure.yaml"
```

## Scenariusze zleceń

### A. Audyt witryny klienta po wdrożeniu

1. Uzyskaj pisemną zgodę i listę hostów oraz okno czasowe.
2. Sprawdź cel ręcznie `curl`em na losowej ścieżce. Kod 200 oznacza miękkie 404 i konieczność matcherów
   treści.
3. Zwaliduj szablony i uruchom skan z `-duc -rl 10 -c 5 -timeout 10`.
4. Zapisz wynik `-jsonl`, zweryfikuj ręcznie każde trafienie.
5. Przygotuj raport według wzoru z `references/metodyka-audytu.md`.

### B. Własny szablon na konkretny wyciek

1. Obejrzyj odpowiedź celu (`curl -v`).
2. Wybierz cechę charakterystyczną znaleziska i napisz matcher treści.
3. Dodaj matcher negatywny na odpowiedź-wypełniacz.
4. Zwaliduj, uruchom na celu pozytywnym z `-debug-req`, potem na negatywnym.
5. Dodaj szablon do zestawu klienta.

### C. Spis wersji technologii

1. Użyj szablonu z ekstraktorem, na przykład `assets/ujawnione-wersje.yaml`.
2. Zapisz wynik `-jsonl` i wyciągnij pole `extracted-results`.
3. Porównaj wersje z bazą CVE (`osv-scanner`, `grype`) i oceń, które są poza wsparciem.

### D. Kontrola przed wdrożeniem

1. Uruchom własny zestaw szablonów na środowisku staging.
2. Przeczytaj wynik `-jsonl`; kod wyjścia nie wystarczy.
3. Zatrzymaj wdrożenie, jeśli są trafienia o wadze `high` lub `critical`.

### E. Szablon nie zgłasza trafień

1. Uruchom `-validate`. Zepsuty szablon znika po cichu, zwłaszcza z `-silent`.
2. Sprawdź zapis tagów: przecinek w mapie płynnej YAML psuje szablon.
3. Uruchom z `-debug-req` i `-debug-resp` i porównaj odpowiedź z matcherem.
4. Sprawdź, czy cel nie zwraca innej odpowiedzi dla klienta bez przeglądarki.

## Jak czytać wynik

Trafienie ma postać `[id-szablonu] [protokół] [waga] adres`, na przykład
`[nexus-env-exposure] [http] [critical] http://127.0.0.1:PORT/.env`. Podsumowanie `Scan completed in ...
N matches found.` mówi o liczbie trafień, a `No results found` o ich braku. Ekstraktor dopisuje wartość
w nawiasach kwadratowych za adresem.

Waga z szablonu jest punktem wyjścia. Ostateczną ustala kontekst: odsłonięty `.env` z kluczem produkcyjnym
jest krytyczny niezależnie od `severity` w szablonie.

## Najczęstsze pułapki

1. **Brak `-duc`.** Program łączy się z siecią i próbuje aktualizować wspólne szablony.
2. **Szablon z samym statusem.** Aplikacje jednostronicowe zwracają 200 wszędzie, więc daje fałszywe
   trafienia (przepis 11). Dopasowuj treść.
3. **Zepsuty szablon znika po cichu.** Zawsze `-validate`, zwłaszcza przed `-silent`.
4. **Tagi z przecinkiem w mapie płynnej.** Zapisz tagi w cudzysłowie albo listą blokową.
5. **Kod wyjścia 0 mimo trafień.** Czytaj wynik z `-jsonl`.
6. **Skan bez zgody.** Zakres na piśmie, tylko własne zasoby lub za zgodą.
7. **Pełne tempo na produkcji.** Domyślne 150 żądań na sekundę może przeciążyć cel; ustaw `-rl`.
8. **Walidacja katalogu z innymi plikami.** Zawisła ponad dwie minuty; podawaj pliki wprost.
9. **Port metryk przy `-v`.** Ustaw `-mp PORT_Z_PULI`.
10. **Nagłówek o katalogu szablonów przy `-tl`.** To stały tekst, nie dowód pobrania szablonów.
11. **Pełne sekrety w raporcie.** Maskuj wartości znalezione w odpowiedziach.
12. **Matcher `size`.** Jest kruchy i psuje się przy drobnej zmianie strony.

## Weryfikacja wyniku

1. Potwierdź, że szablony przeszły `-validate`.
2. Sprawdź, że skan zakończył się komunikatem `Scan completed`.
3. Przeczytaj wynik z `-jsonl`: pola `template-id`, `info.severity`, `matched-at`.
4. Każde trafienie zweryfikuj `curl`em na adresie z pola `matched-at`.
5. Uruchom szablon na celu negatywnym i sprawdź `No results found`.
6. Zachowaj plik `-jsonl` jako dowód stanu z daty audytu.

## Łączenie z innymi programami

1. `nuclei -jsonl` → własny skrypt raportu (grupowanie po `severity`, liczenie trafień) bez parsowania
   tekstu konsoli.
2. `curl` → przygotowanie celu i podgląd odpowiedzi, `nuclei` → weryfikacja szablonem.
3. `osv-scanner`, `grype` → porównanie wersji z ekstraktora z bazą CVE.
4. `testssl.sh` → szczegółowy audyt TLS tego samego hosta.
5. `zap` → szerszy test aplikacji z interfejsem.
6. Hooki Git i potok CI → kontrola przed wdrożeniem oparta na wyniku `-jsonl`.

## Listy kontrolne

### Przed skanem

- [ ] Pisemna zgoda właściciela i lista hostów.
- [ ] Okno czasowe i kontakt uzgodnione.
- [ ] Polecenie zaczyna się od `nuclei -duc`.
- [ ] Szablony zwalidowane.
- [ ] Ustawione `-rl`, `-c` i `-timeout`.
- [ ] Wiadomo, gdzie zapisać wynik `-jsonl`.

### Po skanie

- [ ] Wynik `-jsonl` zapisany w katalogu projektu.
- [ ] Każde trafienie zweryfikowane ręcznie.
- [ ] Sekrety zamaskowane w raporcie.
- [ ] Szablon sprawdzony na celu negatywnym.
- [ ] Raport zawiera termin ponownego testu.

## Słownik pojęć

- **Szablon:** plik YAML z regułą sprawdzenia.
- **Matcher:** warunek, który rozpoznaje trafienie w odpowiedzi.
- **Ekstraktor:** reguła wyciągająca wartość z odpowiedzi.
- **Miękkie 404:** odpowiedź z kodem 200 zamiast 404 dla nieistniejących ścieżek.
- **SPA:** aplikacja jednostronicowa, zwykle zwracająca tę samą stronę dla każdej ścieżki.
- **CVE:** publiczny identyfikator znanej podatności.
- **Wskaźnik wagi:** `info`, `low`, `medium`, `high`, `critical` lub `unknown`.

## Najczęstsze pytania

**Czy mogę użyć szablonów społeczności?**
Tak. Leżą w `/danaco-nexus/danaco-cache/packages/nuclei-templates` i są widoczne bez `-t`. Zawężaj je `-tags`,
`-severity` albo `-id`, bo pełny zestaw to tysiące żądań do celu.

**Dlaczego skan nie zgłasza nic, a wiem, że plik jest dostępny?**
Najczęściej szablon się nie wczytał (zepsuta składnia, np. tagi z przecinkiem) albo matcher nie pasuje
do odpowiedzi. Uruchom `-validate`, potem `-debug-req` i `-debug-resp` i porównaj odpowiedź z matcherem.

**Czy nuclei zmienia coś na skanowanym serwerze?**
Szablony w tym skillu wysyłają żądania odczytujące (`GET`). Szablony z innymi metodami sprawdź przed
użyciem, bo mogą zostawić ślad lub zmienić stan celu.

**Jak sprawdzić wiele hostów?**
Zapisz je w pliku, jeden w wierszu, i użyj `-l plik`, z limitem `-rl`.

**Jak zachować dowód stanu?**
Zapisz wynik `-jsonl` w katalogu projektu razem z datą skanu i listą użytych szablonów.

**Czy kod wyjścia mówi, że coś znaleziono?**
Nie. Kod wynosi 0 przy poprawnym zakończeniu. Wynik czytaj z `-jsonl`.

## Granice zastosowania

Skan szablonami jest pierwszą linią kontroli. Znajduje znane wzorce, ale nie zastępuje testu
penetracyjnego ani przeglądu konfiguracji serwera. Dla znalezisk o wysokiej wadze potwierdź ręcznie
wpływ i powtórz test po poprawce. Jeżeli zlecenie wymaga pewności, że cel jest wolny od podatności,
zgłoś zamawiającemu, że szablonowy skan takiej pewności nie daje, i wskaż dodatkowe kroki (przegląd
konfiguracji, test aplikacji skanerem `zap`, audyt TLS `testssl.sh`).

## Pliki paczki

- `references/szablony-i-matchery.md`: sięgnij po nią, gdy piszesz lub poprawiasz szablon, wybierasz typ
  matchera, dodajesz ekstraktor albo szablon nie zgłasza trafień.
- `references/metodyka-audytu.md`: sięgnij po nią przed skanem witryny klienta, przy fałszywych
  trafieniach na aplikacjach jednostronicowych, przy ustalaniu tempa i przy raporcie.
- `references/opcje-i-konfiguracja.md`: sięgnij po nią, gdy układasz wywołanie, program coś pobiera,
  szukasz pola w wyniku `-jsonl` albo diagnozujesz konfigurację.
- `scripts/cel-probny.py`: uruchamiany przez skrypt skanu; sięgnij po niego, gdy potrzebny jest lokalny
  cel próbny w trybie `klasyczny`, `spa` lub `czysty`.
- `scripts/skan-na-celu-probnym.sh`: uruchom go, żeby wystartować cel próbny, wywołać `nuclei -duc` na jego
  adresie i zamknąć serwer.
- `assets/env-exposure.yaml`: szablon wykrywający odsłonięty `.env` po obecności dwóch nazw zmiennych.
- `assets/server-header.yaml`: szablon wykrywający ujawnioną wersję w nagłówku `Server`.
- `assets/version-extractor.yaml`: szablon z ekstraktorem wersji z odpowiedzi JSON.
- `assets/env-odsloniety.yaml`: szablon odporny na aplikacje jednostronicowe, z matcherem treści i
  negatywnym matcherem HTML.
- `assets/ujawnione-wersje.yaml`: szablon wyciągający wersje z nagłówków `Server` i `X-Powered-By`.
- `assets/naiwny-status.yaml`: przykład złego szablonu do porównania z odpornym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nuclei` · danaco-id-0076 · plik `SKILL.md`
