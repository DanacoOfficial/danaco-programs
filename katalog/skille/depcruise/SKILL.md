---
name: depcruise
description: "depcruise (dependency-cruiser 18.3.1): analizuje importy JS, TS, MJS i CJS (TypeScript przez dołączony typescript 6.0.3, bez Vue i Svelte) i sprawdza reguły architektury z .dependency-cruiser.js: zakazane zależności między warstwami, cykle, osierocone moduły; metryki i grafy (dot, mermaid, archi). Kod wyjścia równa się liczbie błędów, więc działa jako bramka CI. Sięgaj po depcruise przy „sprawdź granice warstw architektury w projekcie TS/JS”, „wykryj cykliczne importy i osierocone moduły”, „UI nie może importować bazy danych”, „graf zależności modułów”, „wprowadź reguły w starym projekcie” (linia bazowa i --ignore-known). Bez pliku konfiguracji tylko wypisuje zależności; konfigurację zakłada depcruise --init oneshot. Nieużywane pliki i eksporty wskaże knip, same cykle madge."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dependency-cruiser: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0684
  program: depcruise
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.3.1"
---

# depcruise — reguły zależności w projektach JS i TS

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`depcruise` (dependency-cruiser 18.3.1) analizuje importy w plikach JS, TS, MJS i CJS.
Sprawdza reguły architektury zapisane w pliku `.dependency-cruiser.js`:

- zakazane zależności między warstwami i pakietami;
- cykle importów;
- moduły osierocone;
- zależności od zakazanych pakietów.

Rysuje też grafy i liczy metryki.
Kod wyjścia równa się liczbie naruszeń o poziomie `error`, więc narzędzie nadaje się wprost do bramki CI.

Pakiet obejmuje trzy polecenia: `depcruise`, `depcruise-baseline` i `depcruise-fmt`.
Dwa ostatnie mają własne skille.

### Kiedy użyć `depcruise`

- sprawdzenie granic warstw architektury w projekcie TS lub JS;
- wykrycie cyklicznych importów i osieroconych modułów;
- graf zależności modułów do przeglądu (dot, mermaid, archi);
- reguły zależności w bramce CI;
- wprowadzenie reguł w starym projekcie z istniejącymi naruszeniami (linia bazowa).

### Kiedy nie używać

- Nieużywane pliki, eksporty i zależności `package.json`: `knip`.
- Same cykle i szybki graf bez konfiguracji: `madge`.
- Graf modułów Rust: `cargo-modules`.
- Pliki Vue i Svelte: program ich nie analizuje.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| nieużywane pliki, eksporty, zależności npm | `knip` | dokładniej niż „sieroty” |
| szybkie rozpoznanie cykli bez reguł | `madge` | domyślnie tylko `.js` |
| graf modułów Rust | `cargo-modules` | inny język |
| zapisanie obecnych naruszeń jako znanych | `depcruise-baseline` | wycofywany alias |
| raport lub graf z zapisanego wyniku | `depcruise-fmt` | bez ponownej analizy kodu |
| rysowanie grafu | `dot` (Graphviz) | `depcruise` sam nie tworzy obrazów |
| cykle i warstwy w innych językach | `import-linter` (Python), ArchUnit (Java) | poza tym pakietem |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/depcruise` |
| Wersja | 18.3.1 |
| TypeScript | własny `typescript` 6.0.3 dołączony do programu |
| Aliasy | `depcruise-wrap-stream-in-html`, `dependency-cruise`, `dependency-cruiser` |
| Opis w rejestrze | `danaco-id-0684`, dział `kod` |
| Projekt próbny paczki | `/danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Wypisuje ostrzeżenie o globalnej instalacji; nie wpływa ono na wynik.
- Analizę uruchamiaj z korzenia projektu, bo reguły dopasowują ścieżki względem katalogu uruchomienia.
- Grafy w formacie `dot` wymagają Graphviz (`dot -T svg`).

## 4. Opcje i wzorce wywołań

```
depcruise [OPCJE] KATALOG|PLIK …
```

| Opcja | Znaczenie |
|---|---|
| `--config PLIK` | plik reguł, np. `.dependency-cruiser.js` |
| `--no-config` | analiza bez reguł |
| `--init oneshot` | zakłada plik konfiguracji z zestawem reguł domyślnych |
| `-T`, `--output-type` | format wyniku: `err`, `json`, `dot`, `archi`, `mermaid`, `baseline` |
| `-f PLIK` | zapis wyniku do pliku |
| `--ignore-known` | pomija naruszenia zapisane w pliku linii bazowej |
| `--include-only WZORZEC` | ogranicza analizę do modułów pasujących do wzorca |
| `--collapse WZORZEC` | zwija moduły do katalogów |
| `--version` | wersja programu |

Wzorce reguł: `references/wzorce-regul-architektury.md`.
Grafy, linia bazowa i CI: `references/grafy-baseline-i-ci.md`.

### Wzorce wywołań

Sprawdzenie reguł:

```
depcruise src --config .dependency-cruiser.js
```

Założenie konfiguracji z zestawem reguł domyślnych:

```
depcruise --init oneshot
```

Graf zależności:

```
depcruise src --include-only '^src' --output-type dot | dot -Tsvg -o graf.svg
```

Wynik do dalszej obróbki:

```
depcruise src --config .dependency-cruiser.js --output-type json > wynik.json
```

### Czytanie wyniku

| Element | Znaczenie |
|---|---|
| `error NAZWA: A → B` | naruszenie reguły o poziomie `error` |
| `warn NAZWA: A` | ostrzeżenie |
| `x N dependency violations (E errors, W warnings)` | podsumowanie |
| `M modules, D dependencies cruised` | liczba przeanalizowanych modułów i zależności |

## 5. Zasady pracy

- **Reguły wymagają pliku konfiguracji.** Bez `.dependency-cruiser.js` program tylko wypisuje zależności.
- **Uruchamiaj z korzenia projektu.** Wzorce `path` są wyrażeniami regularnymi względem tego katalogu.
- **Komentarz w każdej regule.** Wyjaśnia, dlaczego zależność jest zakazana; trafia do autora zmiany.
- **`error` tylko dla reguł respektowanych.** Nowe reguły zaczynaj od `warn`.
- **Stary projekt: linia bazowa.** Zapisz obecne naruszenia, potem zgłaszaj tylko nowe.
- **TypeScript wymaga `tsConfig`.** Bez niego i bez aliasów ścieżek moduły bywają nierozwiązane.
- **Duże grafy ograniczaj.** `--include-only`, `--collapse`, format `archi`.
- **Wynik zapisuj do katalogu projektu.** Katalog domowy jest zamknięty do zapisu.

### Jak działa program

1. Program wczytuje konfigurację (`.dependency-cruiser.js` albo plik wskazany przez `--config`).
2. Śledzi importy od podanych katalogów i plików, pomijając `node_modules`.
3. Buduje graf zależności i stosuje do niego reguły.
4. Wypisuje naruszenia w wybranym formacie.
5. Kończy się kodem równym liczbie błędów.

### Reguły typowe dla projektu

| Reguła | Cel |
|---|---|
| warstwy | UI sięga do domeny, nigdy do danych na skróty |
| brak cykli | cykle utrudniają testy i powodują błędy inicjalizacji |
| granice funkcji | moduły funkcji nie sięgają do wnętrza innych funkcji |
| kod testowy | produkcja nie importuje testów |
| zakazane pakiety | np. przestarzałe biblioteki |
| zależności deweloperskie | brak `devDependencies` w kodzie wydawanym |

## 6. Przepisy

Przepisy korzystają z projektu próbnego paczki (`assets/projekt-probny`): warstwy `ui`, `domena`, `dane`, cykl `domena` ↔ `dane`, import `ui` → `dane` oraz moduł osierocony.
Analiza nie zapisuje nic w katalogu projektu; wyniki trafiają do katalogu roboczego uruchomienia.

### 6.1. Próba działania z rejestru

```bash przepis
depcruise --version > /dev/null 2>&1 && echo depcruise-dziala
# oczekiwane: depcruise-dziala
```

### 6.2. Wersja programu

```bash przepis
depcruise --version 2>&1 | awk '/18\.3\.1/ {print "wersja-18.3.1"; exit}'
# oczekiwane: wersja-18.3.1
```

### 6.3. Podsumowanie naruszeń

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs) 2>&1 | awk '/\(2 errors, 1 warnings\)/ {print "dwa-bledy-jedno-ostrzezenie"}'
# oczekiwane: dwa-bledy-jedno-ostrzezenie
```

### 6.4. Kod wyjścia równa się liczbie błędów

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs) > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.5. Reguła warstw wskazuje import UI do danych

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs) 2>&1 | awk '/ui-nie-do-danych/ {print "warstwa-naruszona"; exit}'
# oczekiwane: warstwa-naruszona
```

### 6.6. Cykl jest wykryty

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs) 2>&1 | awk '/no-circular/ {print "cykl-wykryty"; exit}'
# oczekiwane: cykl-wykryty
```

### 6.7. Moduł osierocony jest ostrzeżeniem

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs) 2>&1 | awk '/no-orphans/ {print "sierota-wykryta"; exit}'
# oczekiwane: sierota-wykryta
```

### 6.8. Wynik w formacie JSON

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs --output-type json) 2>/dev/null | awk '/ui-nie-do-danych/ {print "json-z-regula"; exit}'
# oczekiwane: json-z-regula
```

### 6.9. Linia bazowa zawiera znane naruszenie

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > baza.json
awk '/ui-nie-do-danych/ {print "baza-z-naruszeniem"; exit}' baza.json
# oczekiwane: baza-z-naruszeniem
```

### 6.10. Graf w formacie dot

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs --output-type dot) 2>/dev/null | awk '/digraph/ {print "graf-dot"; exit}'
# oczekiwane: graf-dot
```

### 6.11. Pominięcie znanych naruszeń

```bash przepis-bez-uruchomienia
# powód: wymaga zapisu pliku .dependency-cruiser-known-violations.json w katalogu projektu
depcruise src --config .dependency-cruiser.cjs --output-type baseline > .dependency-cruiser-known-violations.json
depcruise src --config .dependency-cruiser.cjs --ignore-known
```

### 6.12. Zakładanie konfiguracji w nowym projekcie

```bash przepis-bez-uruchomienia
# powód: zapisuje plik .dependency-cruiser.js w katalogu projektu
depcruise --init oneshot
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program tylko wypisuje zależności | brak pliku konfiguracji | `depcruise --init oneshot` albo `--config` |
| reguła nie łapie importu | `path` względem katalogu uruchomienia | `^src/…`, uruchom z korzenia projektu |
| moduły TypeScript nierozwiązane (`unresolvable`) | brak `tsConfig` albo aliasy ścieżek | `options.tsConfig.fileName` lub `--ts-config` |
| CI przechodzi mimo naruszeń | `severity: 'warn'` | `error` dla obowiązujących reguł |
| pliki Vue i Svelte pominięte | program ich nie analizuje | inne narzędzie dla tych plików |
| graf nieczytelny | za dużo modułów | `--include-only`, `--collapse`, `archi` |
| brak obrazu | `depcruise` nie rysuje | potok do `dot -T svg` |
| znane naruszenia dalej zgłaszane | brak `--ignore-known` | dodaj `--ignore-known` |
| plik linii bazowej pusty | użyto aliasu `depcruise-baseline` | `--output-type baseline` |

## 8. Weryfikacja wyniku

- Kod wyjścia równa się oczekiwanej liczbie błędów.
- Podsumowanie wskazuje poprawną liczbę modułów i zależności.
- Każda reguła ma komentarz i właściwy poziom.
- Moduły nierozwiązane (`unresolvable`) sprawdzono.
- Plik linii bazowej nie jest pusty (`test -s`).
- Graf przeznaczony do dokumentacji jest czytelny.
- Plik konfiguracji i linia bazowa leżą w repozytorium.
- Bramka CI kończy się niezerowym kodem przy nowym naruszeniu.

## 9. Licencja programu

`dependency-cruiser` jest udostępniany na licencji MIT.
Licencja zezwala na dowolne użycie, w tym komercyjne.

Program nie zawiera modeli ani danych z osobną licencją.
Wyniki to tekst diagnostyczny lub grafy, które wolno dołączać do dokumentacji projektu.

## 10. Procedury krok po kroku

### 10.1. Reguły warstw w nowym projekcie

1. Uruchom `depcruise --init oneshot` w korzeniu projektu.
2. Dopisz reguły warstw na początku sekcji `forbidden`.
3. Podnieś `no-circular` do poziomu `error`.
4. Uruchom `depcruise src` i przeczytaj naruszenia.
5. Popraw kod albo regułę, aż wynik będzie zgodny z założeniami.

### 10.2. Reguły w starym projekcie

1. Zapisz reguły w pliku konfiguracji.
2. Zapisz obecne naruszenia: `depcruise src --output-type baseline > .dependency-cruiser-known-violations.json`.
3. Dołącz plik do repozytorium.
4. W CI uruchamiaj `depcruise src --ignore-known`.
5. Po każdej naprawie wygeneruj linię bazową ponownie i zatwierdź mniejszy plik.

### 10.3. Bramka w CI

1. Uruchom `depcruise src --ignore-known` w korzeniu projektu.
2. Przerwij proces przy kodzie wyjścia innym niż 0.
3. Zapisz wynik JSON jako artefakt, jeśli potrzebny jest raport.
4. Raport HTML wygeneruj z zapisanego JSON poleceniem `depcruise-fmt`.

### 10.4. Graf do dokumentacji

1. Uruchom `depcruise src --output-type archi | dot -Tsvg -o warstwy.svg`.
2. Dla grafu szczegółowego użyj `--include-only` i `--output-type dot`.
3. Dołącz obraz do dokumentacji projektu.
4. Regeneruj obraz przy każdym wydaniu.

### 10.5. Zakaz importu pakietu

1. Dodaj regułę z `to: { path: '^node_modules/NAZWA' }`.
2. Wpisz w komentarzu zamiennik i powód.
3. Ustaw poziom `warn` na czas migracji.
4. Podnieś poziom do `error` po zakończeniu migracji.

### 10.6. Granice funkcji w projekcie

1. Zapisz regułę z odwołaniem do grupy w `from.path`.
2. Sprawdź regułę na projekcie z jednym znanym naruszeniem.
3. Dopiero potem ustaw poziom `error`.

### 10.7. Nierozwiązane moduły TypeScript

1. Znajdź zgłoszenia `unresolvable`.
2. Ustaw `options.tsConfig.fileName` na plik `tsconfig.json`.
3. Powtórz analizę.
4. Jeśli aliasy nadal nie działają, sprawdź ścieżki w `tsconfig.json`.

### 10.8. Przegląd cykli

1. Uruchom `depcruise src` z regułą `no-circular`.
2. Odczytaj ścieżkę cyklu w komunikacie.
3. Wydziel wspólny kod do osobnego modułu.
4. Powtórz analizę.

### 10.9. Przegląd sierot

1. Odczytaj ostrzeżenia `no-orphans`.
2. Sprawdź, czy moduł jest punktem wejścia (np. ładowanym przez router).
3. Dla nieużywanych plików uruchom `knip`.
4. Usuń martwy kod albo dodaj wyjątek w regule.

### 10.10. Kontrola przed oddaniem

1. Uruchom analizę z konfiguracją projektu.
2. Sprawdź kod wyjścia i podsumowanie.
3. Zapisz konfigurację i wynik w raporcie dostawy.

### 10.11. Sprzątanie

1. Usuń pliki wynikowe próbne poleceniem `rm`.
2. Zostaw plik konfiguracji i linię bazową w projekcie.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| zależność | import jednego modułu przez drugi |
| reguła `forbidden` | zakaz określonej zależności |
| cykl | moduły importujące się wzajemnie, bezpośrednio lub przez inne |
| moduł osierocony | bez importów i bez importujących |
| linia bazowa | zapisana lista znanych naruszeń |
| `--ignore-known` | pomija naruszenia z linii bazowej |
| archi | graf zwinięty do katalogów |
| Graphviz | pakiet rysujący grafy z plików `dot` |
| `severity` | poziom reguły: `error`, `warn`, `info` |
| bramka CI | kontrola przerywająca proces przy naruszeniu |

## 12. Najczęstsze pytania

**Czy program sprawdza reguły bez pliku konfiguracji?**
Nie. Bez niego tylko wypisuje zależności.

**Jak założyć konfigurację?**
`depcruise --init oneshot`.

**Co oznacza kod wyjścia?**
Liczbę naruszeń o poziomie `error`. Ostrzeżenia go nie zmieniają.

**Czy program analizuje TypeScript?**
Tak, przez dołączony `typescript` 6.0.3. Pliki Vue i Svelte pomija.

**Jak wprowadzić reguły w starym projekcie?**
Zapisz linię bazową i uruchamiaj z `--ignore-known`.

**Jak narysować graf?**
`--output-type dot` w potoku do `dot -Tsvg`.

**Czy `depcruise` tworzy obrazy?**
Nie. Obraz tworzy Graphviz.

**Jak ograniczyć duży graf?**
`--include-only`, `--collapse` albo format `archi`.

**Czym różni się od `knip`?**
`knip` wskazuje nieużywane pliki, eksporty i zależności; `depcruise` pilnuje kierunków importów.

**Czym różni się od `madge`?**
`madge` szybko pokazuje cykle bez reguł; `depcruise` egzekwuje reguły.

**Gdzie zapisać wynik?**
W katalogu projektu, nie w katalogu domowym.

**Czy mogę uruchomić program poza korzeniem projektu?**
Tak, ale wzorce `path` w regułach odnoszą się do katalogu uruchomienia.

## 13. Lista kontrolna przed oddaniem

- [ ] Plik konfiguracji istnieje i jest w repozytorium.
- [ ] Każda reguła ma komentarz i właściwy poziom.
- [ ] Analizę uruchomiono z korzenia projektu.
- [ ] Kod wyjścia i podsumowanie zapisano w raporcie.
- [ ] Moduły nierozwiązane sprawdzono.
- [ ] Linia bazowa nie jest pusta i jest w repozytorium.
- [ ] Bramka CI używa `--ignore-known`, jeśli istnieje linia bazowa.
- [ ] Graf do dokumentacji jest czytelny.
- [ ] Pliki próbne usunięto poleceniem `rm`.
- [ ] Parametry zapisano w raporcie dostawy.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wzorce-regul-architektury.md](references/wzorce-regul-architektury.md) | gdy piszesz reguły warstw, funkcji, monorepo, zakazanych pakietów lub sierot |
| [references/grafy-baseline-i-ci.md](references/grafy-baseline-i-ci.md) | gdy rysujesz grafy, zapisujesz linię bazową, wpinasz kontrolę w CI lub diagnozujesz błędy |
| [assets/projekt-probny/.dependency-cruiser.cjs](assets/projekt-probny/.dependency-cruiser.cjs) | reguły projektu próbnego: warstwy, cykle, sieroty |
| [assets/projekt-probny/src/ui/widok.js](assets/projekt-probny/src/ui/widok.js) | moduł UI importujący warstwę danych na skróty |
| [assets/projekt-probny/src/domena/faktura.js](assets/projekt-probny/src/domena/faktura.js) | moduł domeny, część cyklu z warstwą danych |
| [assets/projekt-probny/src/dane/repo.js](assets/projekt-probny/src/dane/repo.js) | moduł danych, część cyklu z domeną |
| [assets/projekt-probny/src/sierota.js](assets/projekt-probny/src/sierota.js) | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `SKILL.md`
