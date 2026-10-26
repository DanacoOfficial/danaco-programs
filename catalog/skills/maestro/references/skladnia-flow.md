---
skill: maestro
danaco-id: danaco-id-1037
program: maestro
plik: references/skladnia-flow.md
temat: "Składnia przepływów Maestro: nagłówek, polecenia, selektory, zmienne, warunki i podprzepływy"
---
# Składnia przepływów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz lub poprawiasz przepływ Maestro. Wszystkie polecenia z wykazu poniżej przeszły
`maestro check-syntax` w wersji 2.10.0 na tym serwerze (składnia), ale nie były wykonane na urządzeniu.

## Nagłówek

```yaml
appId: pl.firma.aplikacja     # pakiet Androida
name: Logowanie               # nazwa w raporcie
tags: [dym, logowanie]        # do --include-tags i --exclude-tags
env:
  LOGIN: demo                 # wartości domyślne zmiennych
onFlowStart:
  - runScript: przygotuj.js
---
- launchApp
```

Separator `---` oddziela konfigurację od kroków. Wszystko przed nim to nagłówek; kroki są listą YAML.

## Polecenia

| Grupa | Polecenia |
|---|---|
| uruchamianie | `launchApp` (opcje `clearState`, `permissions`), `stopApp`, `clearState`, `openLink: URL` |
| dotyk | `tapOn`, `longPressOn`, `doubleTapOn`, `tapOn: {point: "50%,90%"}` |
| tekst | `inputText`, `eraseText: N`, `hideKeyboard`, `pressKey: Enter`, `copyTextFrom`, `pasteText` |
| ruch | `scroll`, `scrollUntilVisible: {element, direction, timeout}`, `swipe: {direction: LEFT}`, `back` |
| asercje | `assertVisible`, `assertNotVisible`, `assertTrue: ${wyrażenie}` |
| czekanie | `extendedWaitUntil: {visible, timeout}`, `waitForAnimationToEnd` |
| wynik | `takeScreenshot: nazwa`, `startRecording: nazwa`, `stopRecording` |
| sterowanie | `runFlow`, `repeat: {times, commands}`, `evalScript: ${…}`, `runScript: plik.js` |
| urządzenie | `setLocation: {latitude, longitude}` |

`timeout` jest właściwością `extendedWaitUntil` i `scrollUntilVisible`, nie `assertVisible` (błąd `Unknown Property: timeout`).

## Selektory

| Zapis | Dopasowanie |
|---|---|
| `tapOn: "Zaloguj"` | widoczny tekst (wyrażenie regularne, całe dopasowanie) |
| `tapOn: {id: "pole-login"}` | identyfikator zasobu lub accessibility; odporniejszy na zmianę języka |
| `tapOn: {text: ".*Wynik.*"}` | tekst jako wyrażenie regularne |
| `tapOn: {point: "50%,90%"}` | współrzędne względne; ostateczność |
| `tapOn: {text: "Dalej", index: 1}` | wybór jednego z kilku pasujących |

Identyfikatory odczytasz z hierarchii widoków: `timeout 30 maestro hierarchy` (wymaga urządzenia).

## Zmienne i skrypty

- `${NAZWA}` w tekście i parametrach; wartości z `env` w nagłówku, z `-e NAZWA=wartość` w wierszu poleceń lub z `runFlow: {env: …}`.
- `evalScript: ${output.liczba = 1}` zapisuje wartości do obiektu `output`, odczytywanego w kolejnych krokach.
- `runScript: plik.js` uruchamia skrypt JavaScript z dostępem do `output` i `http`.
- Hasła podawaj przez `-e HASLO=…` z pliku lub zmiennej środowiskowej CI, nie zapisuj ich w repozytorium.

## Podprzepływy i warunki

```yaml
- runFlow:
    file: podprzeplyw-logowania.yaml
    env:
      LOGIN: ${LOGIN}
- runFlow:
    when:
      visible: "Zgoda"
    commands:
      - tapOn: "Akceptuję"
- repeat:
    times: 3
    commands:
      - tapOn: "Dalej"
```

`runFlow` z `when` wykonuje kroki tylko wtedy, gdy warunek jest prawdziwy (okno zgody, baner). Wspólne kroki (logowanie,
wybór języka) trzymaj w osobnych plikach i wywołuj z `runFlow`; wzór: `assets/logowanie.yaml`.

## Dobre praktyki

1. Jedna ścieżka użytkownika na plik; krótkie przepływy łatwiej diagnozować.
2. Identyfikatory zamiast tekstu; w aplikacji dodaj `contentDescription` lub `testTag` pod testy.
3. `extendedWaitUntil` zamiast stałych pauz; kończ przepływ asercją wyniku, nie samym kliknięciem.
4. `takeScreenshot` w punktach decyzyjnych, aby raport pokazywał stan ekranu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maestro` · danaco-id-1037 · plik `references/skladnia-flow.md`
