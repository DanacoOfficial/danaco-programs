---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/jezyki-interpretowane.md
temat: "Python (-X perf), Node (--perf-basic-prof) i profilery py-spy, austin: widoczność funkcji programu w perf"
---

# Python i Node w perf

## Kiedy czytać ten plik

Gdy profilujesz skrypt Pythona lub Node. Bez wsparcia interpretera `perf` pokazuje tylko wnętrze
interpretera (`_PyEval_EvalFrameDefault`), a nie twoje funkcje.

## Python 3.12 i nowszy: `-X perf`

```bash
python3 -X perf skrypt.py                      # mapa symboli /tmp/perf-PID.map
bash "$SKILL_DIR/scripts/profil.sh" -F 4999 -g 'py::|PyUnicode' "$TMPDIR/k4-py" -- "$(command -v python3)" -X perf skrypt.py
```

Ramki Pythona mają postać `py::funkcja:/pełna/ścieżka/plik.py`. Zasady wyuczone w próbach:

1. **Pełna ścieżka interpretera.** `sudo` ma własny `PATH`: `sudo perf record -- python3` uruchomił
   `python3.14`, a konto ma `python3.13`. Podawaj `"$(command -v python3)"`.
2. **Plik mapy ma prawa 0600 i należy do roota** (interpreter działa pod `sudo perf`), więc raport
   czytasz przez `sudo perf report`, dopóki `perf.data` należy do roota. Bez tego zamiast `py::` widać
   `[perf-PID.map]`. Plik mapy (kilkadziesiąt KB) zostaje w `/tmp` (pamięć, nie dysk systemowy).
3. **Dwa poziomy czytania.** Łączny czas wskazuje funkcję Pythona (`py::unikalne_klienci` 98,5%), własny
   — co robi interpreter pod spodem (`PyUnicode_RichCompare` 48,7%): to znaczy porównania napisów w
   liniowym `in` na liście.
4. Krótkie skrypty: `-F 4999`, inaczej za mało próbek.

Wynik próby: zamiana `if x not in lista` na `dict.fromkeys` obniżyła czas procesora z 1451 do
27 ms (53x), instrukcje 23,1 mld → 0,18 mld (125x). IPC **spadło** z 3,74 do 1,63: po usunięciu
ciasnej pętli porównań zostaje praca o niższej regularności. **IPC nie jest miarą jakości** — oceniaj
zysk po cyklach i instrukcjach.

## Node: `--perf-basic-prof`

```bash
node --perf-basic-prof skrypt.js
bash "$SKILL_DIR/scripts/profil.sh" -g 'JS:' "$TMPDIR/k4-node" -- "$(command -v node)" --perf-basic-prof skrypt.js
```

Ramki mają postać `JS:*funkcja plik:wiersz` (gwiazdka: kod zoptymalizowany). W próbie: `JS:o*wolny`
91,6% łącznie, a własny czas to `Builtins_ArrayIncludesSmiOrObject` 88,7% — wbudowana funkcja
`Array.prototype.includes`, wołana w pętli po tysiącach elementów. Poprawka: `new Set` (0,91 s → 0,05 s
zegarowo). Mapa Node ma prawa 0644 i czyta się bez `sudo`.

## Kiedy py-spy i austin zamiast perf

| Potrzeba | Wybór |
|---|---|
| szybki wykres Pythona bez sudo | `py-spy record -o profil.svg -- python3 skrypt.py` |
| profil Pythona z numerami wierszy, pula procesów | `austin` (uwaga: zalew dziennika, `references/integracje.md`) |
| Python z rozszerzeniem C, natywne ramki | `perf` z `-X perf` i `-d` |
| JVM | `asprof` |
| pamięć i alokacje | `memray`, `heaptrack` |

Gdy `py-spy` (bez sudo) wystarcza, nie sięgaj po `perf`: nie ma potrzeby. `perf` wybierasz, gdy
potrzebny jest widok razem z kodem natywnym, jądrem lub liczniki sprzętowe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/jezyki-interpretowane.md`
