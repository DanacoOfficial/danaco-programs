---
name: maestro
description: "Maestro 2.10.0 wykonuje testy interfejsu aplikacji Android i iOS z prostych plików YAML (przepływy Flow): stuknięcia, wpisywanie, asercje widoczności, przewijanie, zrzuty ekranu, nagranie wideo, raporty JUnit i HTML; check-syntax sprawdza składnię bez urządzenia. Używaj zawsze, gdy trzeba napisać lub zwalidować test E2E aplikacji mobilnej bez kodu, sprawdzić przepływ logowania, ustawić selektory przez hierarchię widoków albo wpiąć testy w CI. Wykonanie wymaga telefonu lub emulatora w adb devices. Testy w kodzie to appium, strony w przeglądarce to playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1037
  program: maestro
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.10.0"
---

# maestro

Maestro opisuje test interfejsu jako plik YAML: nagłówek z identyfikatorem aplikacji, separator `---` i lista
kroków. Nie wymaga kodu ani instrumentacji aplikacji. Na tym serwerze nie ma telefonu ani emulatora, więc test
można napisać i zwalidować (`check-syntax`), ale nie wykonać. Ten plik uczy pisać przepływy, które po
podłączeniu urządzenia działają od pierwszego uruchomienia, i rozpoznawać granice środowiska.

## Na tym serwerze

| Element | Stan (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `maestro` 2.10.0 → `/danaco-nexus/danaco-programs/bin/maestro` (JVM, start ok. 1,5 s) |
| dane | `$XDG_CACHE_HOME/maestro`; nakładka ustawia `user.home` Javy poza `~` |
| `check-syntax` | działa bez urządzenia; kod 0 dla poprawnego pliku, 1 z komunikatem `Invalid Command` lub `Unknown Property` |
| `list-devices` | wypisuje tylko `Web: chromium default`; brak sekcji Android i iOS |
| `test` bez urządzenia | `You have 0 devices connected …`, kod 1 po ok. 2,5 s |
| `test -p web --headless` | także `Not enough devices connected (0)`, kod 1; testy stron robi playwright |
| `hierarchy` bez urządzenia | czeka bez końca — uruchamiaj z `timeout` |
| iOS | wymaga macOS i symulatora; niedostępny |

## Droga pracy

1. Ustal `appId` aplikacji (`aapt2 dump badging aplikacja.apk | grep package`).
2. Przy urządzeniu odczytaj hierarchię (`timeout 30 maestro hierarchy`), żeby użyć identyfikatorów zamiast tekstu.
3. Napisz przepływ według `references/skladnia-flow.md`; wspólne kroki (logowanie) wydziel do podprzepływu (`runFlow`).
4. Sprawdź składnię: `scripts/sprawdz-przeplywy.sh KATALOG` (wszystkie pliki naraz, kod 1 przy błędzie).
5. Uruchom na urządzeniu: `maestro test --format=JUNIT --output=raport.xml przeplywy/`, zbierz zrzuty (`--test-output-dir`).
6. Po pracy `adb kill-server`, jeśli to maestro uruchomił demona i nikt inny z niego nie korzysta.

## Przepisy

### Wersja

```bash przepis
maestro --version
# oczekiwane: 2.10.0
```

### Walidacja przepływu bez urządzenia

```bash przepis
cp "$SKILL_DIR/assets/logowanie.yaml" logowanie.yaml
cp "$SKILL_DIR/assets/podprzeplyw-logowania.yaml" podprzeplyw-logowania.yaml
maestro check-syntax logowanie.yaml
# oczekiwane: OK
```

### Błąd składni daje kod 1 i wskazuje wiersz

```bash przepis
printf 'appId: pl.firma.app\n---\n- launchApp\n- tapOnn: "Zaloguj"\n' > zly.yaml
maestro check-syntax zly.yaml || echo "kod=$?"
printf 'appId: pl.firma.app\n---\n- assertVisible:\n    text: "Panel"\n    timeout: 5000\n' > timeout.yaml
maestro check-syntax timeout.yaml || echo "kod=$?"
# oczekiwane: Invalid Command: tapOnn
# oczekiwane: Unknown Property: timeout
# oczekiwane: kod=1
```

`timeout` należy do `extendedWaitUntil`, nie do `assertVisible`.

### Walidacja katalogu przepływów

```bash przepis
mkdir przeplywy
cp "$SKILL_DIR/assets/logowanie.yaml" przeplywy/
cp "$SKILL_DIR/assets/podprzeplyw-logowania.yaml" przeplywy/
printf 'appId: pl.firma.app\n---\n- launchApp\n- zlaKomenda\n' > przeplywy/zly.yaml
bash "$SKILL_DIR/scripts/sprawdz-przeplywy.sh" przeplywy || echo "kod=$?"
# oczekiwane: OK  przeplywy/logowanie.yaml
# oczekiwane: BLAD przeplywy/zly.yaml
# oczekiwane: kod=1
```

### Test bez urządzenia kończy się szybkim błędem

```bash przepis
cp "$SKILL_DIR/assets/logowanie.yaml" logowanie.yaml
cp "$SKILL_DIR/assets/podprzeplyw-logowania.yaml" podprzeplyw-logowania.yaml
maestro test logowanie.yaml > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'You have 0 devices connected' wynik.txt
maestro list-devices 2>&1 | grep -c -E 'chromium|Android|iOS'
# oczekiwane: kod=1
# oczekiwane: You have 0 devices connected
# oczekiwane: 1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Not enough devices connected (0)` | brak telefonu lub emulatora w `adb devices` | podłącz urządzenie; bez niego kończ na `check-syntax` |
| `Invalid File Path` przy `maestro test` | brak pliku podprzepływu z `runFlow` obok przepływu | trzymaj podprzepływy w ścieżkach względnych do pliku głównego |
| `maestro hierarchy` wisi | czeka na urządzenie | `timeout 30` |
| `Unknown Property: timeout` | `timeout` przy `assertVisible` | `extendedWaitUntil` z `visible` i `timeout` |
| `start-device` kończy się kodem 0 mimo błędu | błąd wypisany, kod nie odzwierciedla go | sprawdź efekt przez `list-devices` |
| test pada po zmianie języka aplikacji | selektor po tekście | `id:` (testTag, contentDescription) |
| demon `adb` zostaje po pracy | uruchomił go maestro | `adb kill-server`, gdy nikt inny z niego nie korzysta |
| `maestro cloud`, `login`, `--analyze` | wymagają konta w chmurze Maestro | poza zakresem; testy lokalne konta nie wymagają |
| dane i ustawienia w `~` | zmieniony `MAESTRO_OPTS` | nie podmieniaj `MAESTRO_OPTS`; nakładka kieruje dane do pamięci konta |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skladnia-flow.md` | pełny wykaz poleceń przepływu z przykładami, selektory, zmienne, warunki, podprzepływy |
| `references/uruchamianie-i-ci.md` | opcje `maestro test`, raporty JUnit i HTML, tagi, fragmenty, urządzenie, nagranie, diagnoza |
| `scripts/sprawdz-przeplywy.sh` | `check-syntax` dla wszystkich plików YAML w katalogu z podsumowaniem i kodem wyjścia |
| `assets/logowanie.yaml` | wzorzec przepływu logowania z zmiennymi i oczekiwaniem na ekran |
| `assets/podprzeplyw-logowania.yaml` | podprzepływ wywoływany przez `runFlow` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maestro` · danaco-id-1037 · plik `SKILL.md`
