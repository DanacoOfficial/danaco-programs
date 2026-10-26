---
skill: maestro
danaco-id: danaco-id-1037
program: maestro
plik: references/uruchamianie-i-ci.md
temat: "Opcje maestro test, raporty JUnit i HTML, tagi, wiele urządzeń, nagrywanie i diagnoza uruchomienia"
---
# Uruchamianie i CI

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy przepływy mają być wykonane na urządzeniu, w CI albo gdy test kończy się błędem środowiska.
Opcje pochodzą z `maestro test --help` (2.10.0); na tym serwerze nie wykonano ich z urządzeniem.

## Opcje `maestro test`

| Opcja | Działanie |
|---|---|
| `-e KLUCZ=WARTOŚĆ` | zmienna dostępna w przepływie jako `${KLUCZ}` |
| `--format=JUNIT\|HTML\|HTML-DETAILED\|NOOP` | format raportu; z `--output=PLIK` |
| `--include-tags`, `--exclude-tags` | wybór przepływów po tagach z nagłówka |
| `--test-output-dir=KATALOG` | artefakty: zrzuty, `commands.json`, nagrania |
| `--debug-output=KATALOG`, `--flatten-debug-output` | logi diagnostyczne, spłaszczone dla CI |
| `-c`, `--continuous` | ponowne uruchomienie po zmianie pliku |
| `--udid ID1,ID2` | wybór urządzeń |
| `--shard-all=N`, `--shard-split=N` | uruchomienie na N urządzeniach: wszystkie przepływy na każdym albo podział |
| `--screen-size`, `--headless` | rozmiar ekranu i tryb bez okna (tylko web) |
| `-p android\|ios\|web` | platforma |

Kod wyjścia: 0 wszystkie przepływy przeszły, 1 błąd testu lub środowiska. Katalog z wieloma plikami jest uruchamiany w całości
i sumowany do jednego raportu.

## Kolejność w CI

1. `scripts/sprawdz-przeplywy.sh przeplywy/` — tania kontrola składni.
2. `adb devices` — niepusta lista; inaczej przerwij z czytelnym komunikatem.
3. `maestro test --format=JUNIT --output=raport.xml --test-output-dir=wyniki przeplywy/`.
4. Zapisz `raport.xml` i `wyniki/` jako artefakty; plik JUnit czyta każdy system CI.
5. `adb kill-server`, jeśli demon został uruchomiony na czas zadania.

## Nagranie i podgląd

`maestro record przepływ.yaml nagranie.mp4` renderuje wideo z przebiegu (do raportu dla klienta). `startRecording` i `stopRecording`
nagrywają fragment w samym przepływie. Zrzuty z `takeScreenshot` trafiają do katalogu wyników.

## Diagnoza

| Objaw | Sprawdzenie |
|---|---|
| `You have 0 devices connected` | `adb devices -l`; stan `unauthorized` oznacza niezaakceptowany klucz na telefonie |
| przepływ nie widzi elementu | `timeout 30 maestro hierarchy`, porównaj `id` i tekst; ekran może ładować się dłużej (`extendedWaitUntil`) |
| przepływ działa lokalnie, a nie w CI | inny język lub rozmiar ekranu; użyj `id` i stałej konfiguracji urządzenia |
| aplikacja zostaje w złym stanie | `launchApp: {clearState: true}` na początku |
| wolne uruchomienie | JVM startuje ok. 1,5 s na polecenie; przepływy grupuj w jednym wywołaniu `maestro test KATALOG` |

## Funkcje chmurowe

`maestro cloud`, `login`, `list-cloud-devices` i `--analyze` wymagają konta i klucza usługi Maestro Cloud klienta. Bez
nich pozostają testy lokalne. `maestro mcp` uruchamia serwer MCP z poleceniami urządzenia dla innych agentów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maestro` · danaco-id-1037 · plik `references/uruchamianie-i-ci.md`
