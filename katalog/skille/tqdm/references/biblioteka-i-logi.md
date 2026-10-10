---
skill: tqdm
danaco-id: danaco-id-0898
program: tqdm
plik: references/biblioteka-i-logi.md
temat: "Biblioteka tqdm w Pythonie: pasek wokół pętli, wyłączanie poza terminalem, mininterval, TQDM_DISABLE, zachowanie w logach plikowych"
---

# Biblioteka tqdm w Pythonie i zachowanie w logach

**Kiedy czytać ten plik.** Sięgnij po niego, gdy owijasz pętlę w skrypcie paskiem postępu, gdy pasek zaśmieca plik logu albo gdy chcesz go wyłączyć bez zmiany kodu. Wyniki z prób z 28.09 i 02.10.2026 (tqdm 4.70.1).

## Pasek wokół pętli

```python
from tqdm import tqdm
import time
suma = 0
for i in tqdm(range(5), desc='petla'):
    suma += i
    time.sleep(0.05)
print('suma:', suma)
```

- Wynik: pasek z ETA (`petla: 80%|████████ | 4/5 [00:00<00:00, 19.92it/s]`) i końcowe `suma: 10`.
- To standardowy wzorzec do owinięcia dowolnej, potencjalnie długiej pętli przetwarzania plików lub rekordów.
- Biblioteka jest dostępna w środowisku `python-wiedza` (komenda `python-wiedza`) i w `python-jakosc`; w projekcie dodaj ją do zależności przez `uv`.

## Zachowanie w logach

Gdy stderr nie jest terminalem, pasek i tak jest pisany jako seria nadpisań `\r`.

- Pętla 300 iteracji (1,5 s) dała w pliku logu 18 klatek paska (1162 B, około 10 aktualizacji na sekundę przy domyślnym `mininterval=0.1`).
- Zadanie godzinne to dziesiątki tysięcy wpisów.

### Trzy sposoby ograniczenia

| Sposób | Efekt |
|---|---|
| `tqdm(…, disable=None)` | sam się wyłącza poza terminalem; w logu tylko właściwe wyjście (7 B) |
| `tqdm(…, mininterval=1.0)` | rzadsze odświeżanie; 4 wpisy zamiast 18 |
| `TQDM_DISABLE=1` w środowisku | wyłącza wszystkie paski bez zmiany kodu |

W zadaniach wsadowych agenta loguj postęp zwykłym `logging` co N elementów, a `tqdm` zostaw do pracy interaktywnej.

## Dobre praktyki w skryptach

- Nadaj każdemu paskowi etykietę (`desc`), żeby przy kilku etapach było widać, który pasek dotyczy którego etapu.
- Owijaj tylko pętlę, która naprawdę trwa; krótkie pętle nie potrzebują paska.
- Jeśli wynik skryptu trafia do pliku lub potoku, pasek nie przeszkadza, bo idzie na stderr; wynik pozostaje czysty.
- W środowiskach bez terminala (zadania w tle, harmonogram) ustaw `disable=None` albo `TQDM_DISABLE=1`.
- Po zakończeniu pętli pasek zostaje w ostatnim stanie; zamknij go, kończąc pętlę normalnie.
- Dla wielu elementów o nierównym czasie przetwarzania ETA jest przybliżone i może się zmieniać.

## Kiedy nie używać `tqdm`

- Gdy kod loguje strukturalnie (JSON w wierszu) do pliku: `tqdm` pisze do stderr z nadpisywaniem linii i miesza się z logiem. Użyj okresowego `logging`.
- Gdy zależy Ci na postępie strumienia w potoku powłoki z limitem przepustowości: `pv`.

## Środowisko

- Polecenie `tqdm` w `PATH` to skrypt pakietu ze środowiska `python-wiedza`, zależność bibliotek ML, a nie celowo zainstalowane narzędzie. Może zniknąć przy przebudowie środowiska.
- Dla trwałych rozwiązań instaluj `tqdm` w środowisku projektu.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik logu pełen `\r` i klatek paska | pasek pisany poza terminalem | `disable=None` albo `TQDM_DISABLE=1` |
| pasek miesza się z logiem JSON | wspólny strumień stderr | okresowy `logging` zamiast `tqdm` |
| `ModuleNotFoundError: tqdm` | interpreter spoza środowiska z biblioteką | `python-wiedza` albo dodaj `tqdm` do projektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tqdm` · danaco-id-0898 · plik `references/biblioteka-i-logi.md`
