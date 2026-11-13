---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/diagnosis.md
temat: "Objaw, przyczyna, naprawa przy BackstopJS na serwerze"
---

# Diagnoza

## Kiedy czytać ten plik

Gdy `backstop` kończy się błędem, wisi, zwraca zielone tam, gdzie powinno być czerwone, albo czerwone bez zmiany kodu.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zawieszenie bez wyniku | `report: ["browser"]` albo zmienna `DISPLAY` | `report: ["CI", "json"]`, `env -u DISPLAY backstop …` |
| `Test file not found`, kod 1 | zrzut testu nie powstał (strona nie otworzyła się, selektor nie istnieje) | otworzyć adres w `playwright`, sprawdzić selektor; log testu pokazuje scenariusz |
| kod 1 i brak wzorców | nie było `reference` | `reference`, obejrzeć wzorce |
| czerwone przy każdym teście, inne piksele | animacja, losowa treść, data | hak `onBefore` i `onReady` z paczki, `stabilnosc.sh` |
| różnice w całym tekście | wzorzec z innego środowiska lub font z CDN | wzorce w środowisku testu, fonty lokalne |
| zielone przy zmianie komponentu | tylko zrzut całej strony albo próg za duży | scenariusz sekcji, próg 0, `usePreciseMatching` |
| stan hover niewidoczny | własny `onReadyScript` bez obsługi hover | hak z `assets/`; obejrzeć wzorzec |
| `Expect N images … but actually M` | zmieniła się liczba elementów w selektorze (pole `expect`) | zamierzone: zaktualizować `expect` i zatwierdzić; niezamierzone: usterka |
| `WYMIARY INNE` w podsumowaniu kontroli | wysokość strony inna niż we wzorcu | zmiana układu: obejrzeć trójpanel |
| `init` zamazał config | `init` nadpisuje | pusty katalog, config z generatora |
| `ERR_FILE_NOT_FOUND` przy `file://` | adres względny lub zła ścieżka | adres bezwzględny `file:///…` |
| puste miejsca na zdjęciach | `loading=lazy` | hak `onReady` przewija stronę; `readySelector` |
| `Failed to launch` | brak Chrome lub sandbox | nakładka ustawia przeglądarkę; `--no-sandbox` w `engineOptions.args` |
| wolno, ponad 5 s na zrzut | obciążony serwer, za dużo równoległych | `nice -n 10`, `asyncCaptureLimit: 2`, `--filter` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/diagnosis.md`
