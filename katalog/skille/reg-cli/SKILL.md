---
name: reg-cli
description: "reg-cli 0.19 porównuje dwa katalogi zrzutów (aktualny i oczekiwany) i zapisuje obrazy różnic, raport HTML, JSON i JUnit; kod wyjścia 1 przy zmianie. Sięgaj po ten skill przy regresji wizualnej całego serwisu: po zmianie CSS, motywu lub szablonu, przy przeglądzie zmian wyglądu przed scaleniem, przy porównaniu wydruków PDF zrenderowanych do PNG albo zrzutów z dowolnego źródła, także gdy użytkownik nie wymienia reg-cli. Dwa pojedyncze obrazy porównuje odiff, zrzuty stron w wielu szerokościach od zera robi backstop, a zrzuty z testów robi playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1052
  program: reg-cli
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.19.0-rc3"
---

# reg-cli

Reg-cli nie robi zrzutów: bierze dwa katalogi obrazów o tych samych nazwach plików i mówi, co się zmieniło. Dlatego jakość wyniku zależy od stabilności zrzutów, a nie od progu. Zrzuty robi `playwright`, `shot-scraper`, `chrome` albo render PDF.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `reg-cli` → `/danaco-nexus/danaco-programs/bin/reg-cli` (globalny pakiet Node) |
| wersja | 0.19.0-rc3 |
| składnia | `reg-cli AKTUALNE OCZEKIWANE DIFF`: trzy argumenty w tej kolejności |
| 1 plik PNG 320x200 | porównanie poniżej 1 s; równoległość `-C` (domyślnie 4) |

## Przepływ pracy

1. Ustal konwencję nazw katalogów raz i trzymaj ją: `aktualne/`, `oczekiwane/`, `diff/`. Opcja `-U` nadpisuje drugi katalog, więc pomyłka w kolejności kasuje prawdziwy wzorzec.
2. Zrób zrzuty stabilnie (`references/stabilizacja-zrzutow.md`): bez tego próg tylko ukrywa szum.
3. Uruchom `scripts/porownaj-zrzuty.sh aktualne oczekiwane wyniki`: zapisuje `diff/`, `reg.json`, `junit.xml`, `raport.html` i drukuje podsumowanie. Kod wyjścia 1 oznacza zmianę, nie awarię programu.
4. Obejrzyj obrazy z `diff/` narzędziem Read. Zmiana celowa: zatwierdź zbiorczo i opisz. Niecelowa: popraw kod i powtórz.
5. Zatwierdzenie: `reg-cli aktualne oczekiwane diff -U` kopiuje aktualne zrzuty do `oczekiwane/` dla wszystkich zmienionych plików i kończy się kodem 0.

## Przepisy

### Zmiana, nowy i usunięty plik

```bash przepis
bash "$SKILL_DIR/scripts/zrzuty-probne.sh" > /dev/null
bash "$SKILL_DIR/scripts/porownaj-zrzuty.sh" aktualne oczekiwane wyniki || echo "kod=$?"
jq -c '[.failedItems, .newItems, .deletedItems]' wyniki/reg.json
# oczekiwane: zmienione: 2, nowe: 1, usunięte: 1, bez zmian: 1
# oczekiwane: kod=1
# oczekiwane: [["b.png","s.png"],["nowy.png"],["usuniety.png"]]
```

W `reg.json` `failedItems` to zmienione obrazy, `newItems` plik tylko w aktualnych, `deletedItems` plik tylko w oczekiwanych. Dla obrazów zmienionych powstaje `diff/<nazwa>.png`.

### Tolerancja: odsetek i liczba pikseli

```bash przepis
bash "$SKILL_DIR/scripts/zrzuty-probne.sh" > /dev/null
mkdir -p mala/akt mala/ocz && cp aktualne/s.png mala/akt/ && cp oczekiwane/s.png mala/ocz/
reg-cli mala/akt mala/ocz mala/diff -T 0.01 > /dev/null || echo "T 0.01: zmiana"
reg-cli mala/akt mala/ocz mala/diff -T 0.05 > /dev/null && echo "T 0.05: przeszło"
reg-cli mala/akt mala/ocz mala/diff -S 300 > /dev/null || echo "S 300: zmiana"
reg-cli mala/akt mala/ocz mala/diff -S 500 > /dev/null && echo "S 500: przeszło"
# oczekiwane: T 0.01: zmiana
# oczekiwane: T 0.05: przeszło
# oczekiwane: S 300: zmiana
# oczekiwane: S 500: przeszło
```

Czarny kwadrat 20x20 px na obrazie 200x100 to 400 pikseli (2%). `-T` jest odsetkiem pikseli (0 do 1), `-S` bezwzględną liczbą pikseli, a `-M` czułością koloru pojedynczego piksela (YIQ). Czarno-biała różnica jest powyżej każdego `-M`, więc `-M` nie ratuje takiego przypadku.

### Nowe i usunięte pliki nie psują przebiegu, dopóki nie wymusisz

```bash przepis
mkdir -p t/akt t/ocz
magick -size 80x40 xc:white t/ocz/a.png && cp t/ocz/a.png t/akt/a.png
magick -size 80x40 xc:red t/akt/nowy.png
reg-cli t/akt t/ocz t/diff > /dev/null && echo "bez -E: kod 0"
reg-cli t/akt t/ocz t/diff -E > /dev/null || echo "z -E: kod=$?"
# oczekiwane: bez -E: kod 0
# oczekiwane: z -E: kod=1
```

W potoku, w którym brak albo nadmiar zrzutu ma oznaczać błąd (zmiana listy stron), dodaj `-E`.

### Zatwierdzenie nowego wzorca

```bash przepis
bash "$SKILL_DIR/scripts/zrzuty-probne.sh" > /dev/null
reg-cli aktualne oczekiwane diff -U | grep "expected images are updated"
cmp aktualne/b.png oczekiwane/b.png && echo "b.png zatwierdzony"
reg-cli aktualne oczekiwane diff2 > /dev/null; echo "po zatwierdzeniu kod=$?"
# oczekiwane: expected images are updated
# oczekiwane: b.png zatwierdzony
# oczekiwane: po zatwierdzeniu kod=0
```

### Raport JUnit i raport HTML w jednym pliku

```bash przepis
bash "$SKILL_DIR/scripts/zrzuty-probne.sh" > /dev/null
reg-cli aktualne oczekiwane diff --junit junit.xml -R raport.html > /dev/null || true
grep -c "<testcase" junit.xml
grep -c "<failure" junit.xml
test -s raport.html && echo "raport.html zapisany"
# oczekiwane: 5
# oczekiwane: 2
# oczekiwane: raport.html zapisany
```

Raport HTML ma osadzone podglądy, więc jest jednym plikiem do dołączenia do zgłoszenia. JUnit ma ten sam format co backstop i inne narzędzia jakości, więc jeden parser CI obsłuży wszystkie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zatwierdzenie `-U` skasowało prawdziwy wzorzec | odwrócona kolejność katalogów | stała konwencja nazw, `scripts/porownaj-zrzuty.sh` blokuje `-U` |
| test czerwony bez zmian w kodzie | niestabilne zrzuty: czas, animacje, fonty, treści losowe | stabilizacja przed progiem (`references/stabilizacja-zrzutow.md`) |
| `-M` nie zmienia wyniku | `-M` dotyczy koloru piksela, nie liczby pikseli | `-T` albo `-S` dla tolerancji obszaru |
| brak obrazu w `diff/` | plik jest nowy lub usunięty albo przeszedł | obraz różnicy powstaje tylko dla zmienionych |
| kod 0 mimo brakujących zrzutów | nowe i usunięte pliki nie są błędem | `-E` |
| różne rozmiary obrazów | zmiana wymiarów strony | traktuj jako zmianę, sprawdź `diff/` i wymiary `magick identify` |
| kod 1 w potoku mylony z awarią | 1 oznacza zmianę | czytaj `reg.json`; kod 0 wymusza `-I` tylko dla raportu informacyjnego |

## Pliki paczki

- `references/opcje-i-wynik.md` — pełna lista opcji, pola `reg.json`, kody wyjścia; sięgnij, gdy potrzebujesz opcji spoza przepisów albo parsujesz wynik w potoku.
- `references/stabilizacja-zrzutow.md` — jak zrobić zrzuty, które nie migają: czas, animacje, fonty, maski, ten sam silnik; sięgnij, gdy raport pokazuje różnice bez zmian w kodzie.
- `references/przeglad-roznic.md` — jak ocenić obraz różnicy, rozróżnić zmianę celową od błędu i zatwierdzić wzorzec; sięgnij po otrzymaniu raportu.
- `scripts/zrzuty-probne.sh` — zestaw próbny: oczekiwane i aktualne z każdym rodzajem różnicy.
- `scripts/porownaj-zrzuty.sh` — porównanie ze stałą konwencją nazw, podsumowaniem i zablokowanym `-U`.
- `scripts/porownaj-katalogi.sh` — porównanie dwóch katalogów z odiff: liczba i odsetek pikseli, wiersze zmiany, rodzaj różnicy (realna albo samo wygładzanie), tryb ścisły; użycie: WZORZEC AKTUALNE [--wyniki W] [--prog-procent P] [--prog-piksela T] [--scisle].
- `references/miary-i-wygladzanie.md` — gdy potrzebna jest liczba różnicy albo drobna zmiana kształtu umknęła reg-cli (wygładzanie krawędzi).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reg-cli` · danaco-id-1052 · plik `SKILL.md`
