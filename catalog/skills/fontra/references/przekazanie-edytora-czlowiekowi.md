---
skill: fontra
danaco-id: danaco-id-0559
program: fontra
plik: references/przekazanie-edytora-czlowiekowi.md
temat: "Przekazanie edytora Fontra człowiekowi: tunel, bezpieczeństwo źródeł, zakończenie"
---

# Przekazanie edytora Fontra człowiekowi: tunel, bezpieczeństwo źródeł, zakończenie

## Kiedy czytać ten plik

Czytaj go, gdy projektant ma ręcznie poprawić glify znaku firmowego albo kroju marki, a Ty musisz udostępnić mu edytor z serwera: wybór portu, tunel SSH, tryb tylko do odczytu, kopia robocza źródeł,
zatrzymanie procesu i przygotowanie źródeł z gotowego fontu binarnego. Agent sam nie edytuje w przeglądarce: te same zmiany robi skryptem (`fontparts`, `fontra-workflow`).

## Spis treści

- Opcje programu
- Przygotowanie źródeł
- Uruchomienie i tunel
- Tryb tylko do odczytu
- Zakończenie pracy

## Opcje programu

| Opcja | Znaczenie |
|---|---|
| `--host 127.0.0.1` | nasłuch tylko lokalnie; dostęp przez tunel SSH |
| `--http-port N` | port HTTP; bez niego Fontra szuka wolnego portu od 8000, co na wspólnym serwerze zajmuje cudzy zakres, więc podawaj port powyżej 20000 |
| `filesystem ŚCIEŻKA` | serwuje katalog z plikami krojów albo pojedynczy plik; `-` omija stronę startową i wymaga pełnej ścieżki w adresie |
| `--read-only` (po `filesystem`) | przegląd bez zapisu zmian do źródeł |
| `--max-folder-depth N` | głębokość przeszukiwania katalogu |
| `--launch`, `--dev`, `--content-root` | otwarcie przeglądarki, tryb deweloperski, własny korzeń zasobów (zwykle zbędne) |
| `new` | podpolecenie tworzenia nowego kroju |

Wersja: `fontra --version` → `2026.9.1.dev45+g9cd89bcb1` (kompilacja rozwojowa z 24.09.2026). Obsługiwane źródła: `.ufo`, `.designspace`, `.fontra`; binarki najpierw zamień na źródła programem `fontra-workflow`.

## Przygotowanie źródeł

```bash
mkdir zrodla
fontra-workflow $SKILL_DIR/assets/zrodlo-z-binarki.yaml --output-dir zrodla --substitute "ZRODLO:/ścieżka/kroj.ttf" --substitute "GLIFY:[A,B,C,a,b,c,space]" --substitute CEL:probny.fontra
```

Zamiana podzbioru Figtree z TTF na `.fontra` trwa około 0,6 s. Binarny krój traci przy tym hinting i część tabel OpenType, więc po edycji kompiluj `fontc` ze źródeł, a nie z powrotem z binarki.

## Uruchomienie i tunel

`scripts/serwer-fontra.sh start KATALOG` wybiera wolny port z zakresu 20000–29999, uruchamia `fontra --host 127.0.0.1` w tle, czeka na odpowiedź HTTP 200 (około 1 s) i wypisuje adres oraz polecenie tunelu
`ssh -L PORT:127.0.0.1:PORT konto@danaco-nexus`. Projektant otwiera `http://127.0.0.1:PORT/` na swoim komputerze po zestawieniu tunelu. PID i log leżą w `$TMPDIR/fontra-serwery/PORT.pid` i `PORT.log`.

## Tryb tylko do odczytu

Do przeglądu źródeł dodaj `--read-only`: strona działa, a zmiany nie trafiają do plików (`dummyEditor`). Przed edycją produkcyjną źródeł zrób kopię roboczą w katalogu projektu i serwuj ją; oryginały
w repozytorium zostają nietknięte do przeglądu zmian.

## Zakończenie pracy

Serwer działa do zatrzymania i nie ma jednostki systemd. Zakończ go `scripts/serwer-fontra.sh stop PORT` (albo `kill PID`); `pkill -f` ze wzorcem zawierającym polecenie potrafi zabić też własną powłokę wywołującą.
`scripts/serwer-fontra.sh stan` wypisuje działające serwery. Po edycji sprawdź zmiany (`git diff` w katalogu źródeł) i zbuduj krój `fontc`, potem `fontspector` i `hb-view`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontra` · danaco-id-0559 · plik `references/przekazanie-edytora-czlowiekowi.md`
