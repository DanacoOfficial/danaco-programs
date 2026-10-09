---
name: depcruise-baseline
description: "depcruise-baseline (wycofywany alias dependency-cruiser --baseline 18.3.1): zapisuje obecne naruszenia reguł z .dependency-cruiser.js do pliku .dependency-cruiser-known-violations.json w bieżącym katalogu, żeby potem zgłaszać tylko nowe naruszenia (depcruise --ignore-known). Sięgaj po depcruise-baseline przy „zamroź istniejące naruszenia reguł zależności przed refaktoryzacją”, „bramka CI zgłaszająca tylko nowe naruszenia architektury”, „wprowadź reguły w starym projekcie”. Uruchamiaj w korzeniu projektu, plik dołącz do repozytorium, po zapisie sprawdź, czy nie jest pusty (pomiar z 02.10.2026: alias zapisał pusty plik; wtedy użyj depcruise --output-type baseline), a w CI dodaj --ignore-known. Zwykłą kontrolę reguł bez linii bazowej robi depcruise."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dependency-cruiser: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0685
  program: depcruise-baseline
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.3.1"
---

# depcruise-baseline — linia bazowa znanych naruszeń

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

`depcruise-baseline` jest wycofywanym aliasem polecenia `dependency-cruiser --baseline` (wersja 18.3.1).
Zapisuje obecne naruszenia reguł z `.dependency-cruiser.js` do pliku `.dependency-cruiser-known-violations.json`.
Potem `depcruise --ignore-known` zgłasza tylko naruszenia nowe.

Stary projekt ma zwykle dziesiątki naruszeń i nie naprawisz ich naraz.
Linia bazowa pozwala zablokować pogorszenie, a naprawiać projekt stopniowo.

Program należy do pakietu `depcruise`.
Pozostałe polecenia pakietu to `depcruise` i `depcruise-fmt`.

### Kiedy użyć `depcruise-baseline`

- zamrożenie istniejących naruszeń reguł zależności przed refaktoryzacją;
- bramka CI zgłaszająca tylko nowe naruszenia architektury;
- wprowadzenie reguł w starym projekcie bez zatrzymywania pracy zespołu.

### Kiedy nie używać

- Zwykła kontrola reguł bez linii bazowej: `depcruise`.
- Projekt bez naruszeń: linia bazowa jest zbędna.
- Raport lub graf z zapisanego wyniku: `depcruise-fmt`.
- Nowe skrypty: rejestr zaleca `depcruise --baseline` z tym samym plikiem konfiguracji; sprawdzonym wariantem jest też `depcruise --output-type baseline`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| kontrola reguł, w tym `--ignore-known` | `depcruise` | polecenie główne pakietu |
| raport HTML lub graf z zapisanego JSON | `depcruise-fmt` | bez ponownej analizy |
| nieużywane pliki i eksporty | `knip` | inny cel |
| szybkie rozpoznanie cykli | `madge` | bez reguł |
| uruchamianie kontroli przed commitem | `lefthook` | z `--ignore-known` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/depcruise-baseline` |
| Wersja | dependency-cruiser 18.3.1 |
| Plik wynikowy | `.dependency-cruiser-known-violations.json` w bieżącym katalogu |
| Opis w rejestrze | `danaco-id-0685`, dział `kod` |
| Projekt próbny pakietu | `/danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Plik powstaje w bieżącym katalogu, więc uruchamiaj polecenie w korzeniu projektu.
- Projekt próbny pakietu jest tylko do odczytu; do przepisów kopiuj go do katalogu roboczego.

## 4. Opcje i wzorce wywołań

```
depcruise-baseline KATALOG --config PLIK_REGUŁ
depcruise KATALOG --config PLIK_REGUŁ --ignore-known
```

| Element | Znaczenie |
|---|---|
| `KATALOG` | katalog z kodem do analizy, np. `src` |
| `--config PLIK` | plik reguł, np. `.dependency-cruiser.js` |
| `--version` | wersja programu |
| `depcruise --ignore-known` | pomija naruszenia zapisane w linii bazowej |
| `depcruise --output-type baseline` | zapis linii bazowej na standardowe wyjście |

Linia bazowa i `--ignore-known`: `references/linia-bazowa-i-ignore-known.md`.
Bramka CI, błędy i powiązania: `references/ci-pulapki-i-powiazania.md`.

### Wzorce wywołań

Zapisanie linii bazowej:

```
depcruise-baseline src --config .dependency-cruiser.js
```

Wariant sprawdzony na serwerze:

```
depcruise src --config .dependency-cruiser.js --output-type baseline > .dependency-cruiser-known-violations.json
```

Kontrola z linią bazową:

```
depcruise src --config .dependency-cruiser.js --ignore-known
```

### Kody wyjścia kontroli

| Sytuacja | Kod |
|---|---|
| tylko znane naruszenia, z `--ignore-known` | 0 |
| nowe naruszenie typu `error`, z `--ignore-known` | liczba nowych błędów |
| znane naruszenia, bez `--ignore-known` | liczba błędów z linii bazowej |

## 5. Zasady pracy

- **Uruchamiaj w korzeniu projektu.** Plik powstaje w bieżącym katalogu.
- **Dołącz plik do repozytorium.** CI musi mieć te same znane naruszenia.
- **Po zapisie sprawdź plik.** Pusty plik psuje `--ignore-known` (`test -s`).
- **W CI zawsze `--ignore-known`.** Bez niego znane naruszenia nadal są zgłaszane.
- **Zmniejszaj linię bazową.** Po naprawie wygeneruj ją ponownie i zatwierdź mniejszy plik.
- **Zapisuj ją po dodaniu reguł.** Nowe reguły nie są objęte starą linią bazową.
- **W nowych skryptach nie używaj aliasu.** Preferuj `depcruise --baseline` lub `--output-type baseline`.
- **Nie ukrywaj naruszeń na stałe.** Linia bazowa to plan naprawy, a nie zgoda na łamanie reguł.

### Jak działa program

1. Program analizuje podany katalog zgodnie z regułami z pliku konfiguracji.
2. Zbiera wykryte naruszenia reguł.
3. Zapisuje je w pliku `.dependency-cruiser-known-violations.json` w bieżącym katalogu.
4. `depcruise --ignore-known` porównuje nowe wyniki z plikiem i pomija znane naruszenia.

### Zawartość pliku

| Pole | Znaczenie |
|---|---|
| `type` | rodzaj wpisu, np. `dependency` |
| `from` | moduł źródłowy |
| `to` | moduł docelowy |
| `dependencyTypes` | typy zależności, np. `local`, `import` |
| `rule` | nazwa i poziom naruszonej reguły |

## 6. Przepisy

Przepisy kopiują projekt próbny do katalogu roboczego i pracują na kopii.
Projekt próbny zawiera jedno naruszenie warstwy, jeden cykl i jedną sierotę.

### 6.1. Próba działania z rejestru

```bash przepis
depcruise-baseline --version > /dev/null 2>&1 && echo baseline-dziala
# oczekiwane: baseline-dziala
```

### 6.2. Alias zapisuje plik linii bazowej

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise-baseline src --config .dependency-cruiser.cjs) > /dev/null 2>&1
test -f proj/.dependency-cruiser-known-violations.json && echo plik-zapisany
# oczekiwane: plik-zapisany
```

### 6.3. Linia bazowa z wariantem output-type zawiera naruszenie

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > baza.json
awk '/ui-nie-do-danych/ {print "baza-z-naruszeniem"; exit}' baza.json
# oczekiwane: baza-z-naruszeniem
```

### 6.4. Bez linii bazowej błędy są zgłaszane

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs) > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.5. Znane naruszenia są pomijane

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > proj/.dependency-cruiser-known-violations.json
(cd proj && depcruise src --config .dependency-cruiser.cjs --ignore-known) > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 0
```

### 6.6. Bez ignore-known znane naruszenia nadal są zgłaszane

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > proj/.dependency-cruiser-known-violations.json
(cd proj && depcruise src --config .dependency-cruiser.cjs) > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.7. Nowe naruszenie przebija linię bazową

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > proj/.dependency-cruiser-known-violations.json
printf '%s\n' 'import { zapiszFakture } from "../dane/repo.js";' 'export const nowy = zapiszFakture;' > proj/src/ui/nowy.js
(cd proj && depcruise src --config .dependency-cruiser.cjs --ignore-known) > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 1
```

### 6.8. Plik linii bazowej nie jest pusty

```bash przepis
cp -r /danaco-nexus/danaco-programs/katalog/skille/depcruise-baseline/assets/projekt-probny proj
(cd proj && depcruise src --config .dependency-cruiser.cjs --output-type baseline) 2>/dev/null > proj/.dependency-cruiser-known-violations.json
test -s proj/.dependency-cruiser-known-violations.json && echo plik-niepusty
# oczekiwane: plik-niepusty
```

### 6.9. Linia bazowa w projekcie klienta

```bash przepis-bez-uruchomienia
# powód: zapisuje plik w korzeniu projektu klienta, który powinien trafić do repozytorium
depcruise-baseline src --config .dependency-cruiser.js
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| znane naruszenia nadal zgłaszane | brak `--ignore-known` | dodaj `--ignore-known` do `depcruise` |
| `known-violations … should be valid json` | pusty plik zapisany aliasem | zapisz z `--output-type baseline` |
| plik w złym katalogu | polecenie uruchomione poza korzeniem | uruchom w korzeniu, przenieś plik |
| polecenie nie znajduje reguł | brak `--config` albo pliku konfiguracji | `--config .dependency-cruiser.js` |
| nowe reguły nie są objęte linią bazową | reguły dodano po zapisie | zapisz linię bazową ponownie |
| CI nie zatrzymuje nowych naruszeń | reguły mają poziom `warn` | `error` dla obowiązujących reguł |
| przestarzały alias w skryptach | wycofywany wariant | `depcruise --baseline` lub `--output-type baseline` |
| plik niewidoczny w repozytorium | nie dodano go do kontroli wersji | dodaj plik i zatwierdź |

## 8. Weryfikacja wyniku

- Plik `.dependency-cruiser-known-violations.json` istnieje w korzeniu projektu.
- Plik nie jest pusty i zawiera nazwy oczekiwanych reguł.
- `depcruise … --ignore-known` kończy się kodem 0 na niezmienionym projekcie.
- Dodanie zakazanego importu daje kod większy od 0.
- Plik jest zatwierdzony w repozytorium.
- Bramka CI używa `--ignore-known`.
- Poziomy reguł są zgodne z założeniami zespołu.
- Plan zmniejszania linii bazowej jest zapisany.

## 9. Licencja programu

`dependency-cruiser` jest udostępniany na licencji MIT.
Licencja zezwala na dowolne użycie, w tym komercyjne.

Program nie zawiera modeli ani danych z osobną licencją.
Plik linii bazowej opisuje kod projektu, więc dziedziczy jego poufność.

## 10. Procedury krok po kroku

### 10.1. Wprowadzenie reguł w starym projekcie

1. Zapisz reguły w pliku `.dependency-cruiser.js`.
2. Uruchom `depcruise src` i obejrzyj liczbę naruszeń.
3. Zapisz linię bazową w korzeniu projektu.
4. Sprawdź, że plik nie jest pusty.
5. Zatwierdź plik w repozytorium.

### 10.2. Bramka CI bez nowych naruszeń

1. Dodaj do potoku krok `depcruise src --ignore-known`.
2. Przerwij proces przy kodzie wyjścia innym niż 0.
3. Zapisz wynik JSON jako artefakt, jeśli potrzebny jest raport.
4. Raport HTML przygotuj poleceniem `depcruise-fmt`.

### 10.3. Zmniejszanie linii bazowej

1. Wybierz kilka znanych naruszeń i napraw je w kodzie.
2. Wygeneruj linię bazową ponownie.
3. Porównaj nowy plik z poprzednim: powinien być krótszy.
4. Zatwierdź mniejszy plik.
5. Powtarzaj, aż plik będzie pusty lub zbędny.

### 10.4. Dodanie nowej reguły

1. Dodaj regułę z poziomem `warn`.
2. Sprawdź, ile naruszeń zgłasza.
3. Zapisz linię bazową ponownie, jeśli ma objąć nowe naruszenia.
4. Podnieś poziom do `error` po uzgodnieniu z zespołem.

### 10.5. Diagnoza błędu po zapisie

1. Sprawdź rozmiar pliku (`test -s`).
2. Jeśli plik jest pusty, zapisz go wariantem `--output-type baseline`.
3. Sprawdź, czy plik zawiera nazwy reguł.
4. Powtórz kontrolę z `--ignore-known`.

### 10.6. Przeniesienie z aliasu na nowe polecenie

1. Znajdź w skryptach wywołania `depcruise-baseline`.
2. Zastąp je wywołaniem `depcruise … --output-type baseline > plik`.
3. Uruchom skrypt i porównaj plik z poprzednim.
4. Zachowaj tę samą nazwę pliku.

### 10.7. Przed refaktoryzacją

1. Zapisz linię bazową na gałęzi głównej.
2. Wykonaj refaktoryzację.
3. Uruchom `depcruise src --ignore-known`.
4. Popraw każde nowe naruszenie.

### 10.8. Przegląd zmian w linii bazowej

1. Porównaj plik przed i po zmianie w różnicach repozytorium.
2. Sprawdź, czy lista się skraca.
3. Zakwestionuj każde nowe wpisy: to pogorszenie, a nie postęp.

### 10.9. Kontrola przed oddaniem

1. Uruchom kontrolę z `--ignore-known`.
2. Sprawdź kod wyjścia i podsumowanie.
3. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń kopie projektu próbnego z katalogu roboczego poleceniem `rm`.
2. Plik linii bazowej zostaw w projekcie.

### 10.11. Linia bazowa w monorepo

1. Zapisz osobną linię bazową w korzeniu każdego pakietu, który ma własny plik reguł.
2. Uruchamiaj polecenie w katalogu pakietu.
3. W CI wywołuj `--ignore-known` osobno dla każdego pakietu.
4. Zatwierdź pliki linii bazowych razem z kodem pakietów.

### 10.12. Przekazanie projektu zespołowi

1. Opisz w dokumentacji projektu, czym jest plik linii bazowej.
2. Wskaż polecenie, które regeneruje plik po naprawach.
3. Ustal zasadę: wpisy do pliku dodaje tylko właściciel architektury.
4. Ustal termin przeglądu pliku, np. co wydanie.

### 10.13. Powrót do pełnej kontroli

1. Napraw wszystkie znane naruszenia.
2. Usuń plik linii bazowej z repozytorium.
3. Usuń `--ignore-known` z kroku CI.
4. Uruchom zwykłą kontrolę `depcruise src` i potwierdź kod 0.

### 10.14. Porównanie liczby naruszeń przed i po zmianie

1. Zapisz linię bazową na gałęzi głównej.
2. Na gałęzi ze zmianą uruchom `depcruise src --ignore-known`.
3. Odczytaj w podsumowaniu liczbę nowych naruszeń.
4. Zmianę z nowymi naruszeniami popraw przed scaleniem.
5. Zapisz wynik porównania w opisie zmiany.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| linia bazowa | zapisana lista znanych naruszeń reguł |
| naruszenie | zależność łamiąca regułę `forbidden` |
| `--ignore-known` | pomija naruszenia zapisane w linii bazowej |
| alias | polecenie zastępujące inne, tu wycofywane |
| bramka CI | kontrola przerywająca proces przy naruszeniu |
| `severity` | poziom reguły: `error`, `warn`, `info` |
| korzeń projektu | katalog z `src` i plikiem konfiguracji |
| refaktoryzacja | zmiana struktury kodu bez zmiany działania |

## 12. Najczęstsze pytania

**Co robi `depcruise-baseline`?**
Zapisuje obecne naruszenia reguł jako znane.

**Gdzie powstaje plik?**
W bieżącym katalogu jako `.dependency-cruiser-known-violations.json`.

**Jak używać linii bazowej?**
Uruchom `depcruise … --ignore-known`.

**Dlaczego znane naruszenia nadal są zgłaszane?**
Brakuje `--ignore-known`.

**Dlaczego plik jest pusty?**
Alias w pomiarze z 02.10.2026 zapisał pusty plik. Użyj `depcruise --output-type baseline`.

**Czy alias jest wycofywany?**
Tak. W nowych skryptach używaj `depcruise --baseline` albo `--output-type baseline`.

**Czy dołączać plik do repozytorium?**
Tak. CI musi mieć te same znane naruszenia.

**Co z nowymi regułami?**
Nie są objęte starą linią bazową; zapisz ją ponownie.

**Czy linia bazowa jest potrzebna w projekcie bez naruszeń?**
Nie. Wystarczy zwykła kontrola `depcruise`.

**Jak zmniejszać linię bazową?**
Napraw część naruszeń, wygeneruj plik ponownie i zatwierdź mniejszy.

**Czy działa dla Vue i Svelte?**
Nie. Program ich nie analizuje.

**Czy program wymaga sieci?**
Nie.

## 13. Lista kontrolna przed oddaniem

- [ ] Polecenie uruchomiono w korzeniu projektu.
- [ ] Plik linii bazowej nie jest pusty.
- [ ] Plik zawiera nazwy oczekiwanych reguł.
- [ ] Plik zatwierdzono w repozytorium.
- [ ] CI używa `--ignore-known`.
- [ ] Nowe naruszenie daje kod większy od 0.
- [ ] Plan zmniejszania linii bazowej zapisano.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Kopie próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/linia-bazowa-i-ignore-known.md](references/linia-bazowa-i-ignore-known.md) | gdy wprowadzasz reguły w starym projekcie, zapisujesz plik lub sprawdzasz zachowanie `--ignore-known` |
| [references/ci-pulapki-i-powiazania.md](references/ci-pulapki-i-powiazania.md) | gdy budujesz bramkę CI, diagnozujesz błąd po zapisie albo szukasz powiązanych programów |
| [assets/projekt-probny/.dependency-cruiser.cjs](assets/projekt-probny/.dependency-cruiser.cjs) | reguły projektu próbnego: warstwy, cykle, sieroty |
| [assets/projekt-probny/src/ui/widok.js](assets/projekt-probny/src/ui/widok.js) | moduł UI importujący warstwę danych na skróty |
| [assets/projekt-probny/src/domena/faktura.js](assets/projekt-probny/src/domena/faktura.js) | moduł domeny, część cyklu z warstwą danych |
| [assets/projekt-probny/src/dane/repo.js](assets/projekt-probny/src/dane/repo.js) | moduł danych, część cyklu z domeną |
| [assets/projekt-probny/src/sierota.js](assets/projekt-probny/src/sierota.js) | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-baseline` · danaco-id-0685 · plik `SKILL.md`
