---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/bledy-i-komunikaty.md
temat: "Komunikaty błędów i ostrzeżeń bpftrace oraz ich znaczenie; lista kontrolna skryptu przekazywanego dalej"
---

# Błędy i komunikaty bpftrace

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `bpftrace` wypisuje błąd lub ostrzeżenie, gdy sonda nic nie wypisuje albo gdy
przygotowujesz skrypt do przekazania innej osobie i chcesz go sprawdzić listą kontrolną.

## Spis treści

1. Komunikaty błędów i ich znaczenie
2. Sonda nic nie wypisuje
3. Lista kontrolna skryptu
4. Kontrola statyczna skryptem paczki
5. Skrypt nie powinien

## 1. Komunikaty błędów i ich znaczenie

| Komunikat | Znaczenie | Naprawa |
|---|---|---|
| `Permission denied` przy `/sys/kernel/tracing/available_events` | brak roota | `sudo` |
| `Missing CAP_DAC_READ_SEARCH capability` | brak roota | `sudo` |
| `Failed to attach kprobe` | funkcji nie ma w tej wersji jądra | tracepoint lub aktualna nazwa z `/proc/kallsyms` |
| `ERROR: syntax error, unexpected ...` | błąd składni (z `sudo` zgłaszany normalnie) | popraw składnię |
| `WARNING: Return value discarded` | `delete()` w 0.25 zwraca wartość | `$u = delete(@m, klucz);` |
| `WARNING: comparison of integers of different signs` | porównanie z nazwą typu enum | użyj liczby z komentarzem |
| `No such file or directory` przy `uprobe:<ścieżka>:<funkcja>` | zła ścieżka lub symbol nieeksportowany | `nm -D <binarka>` i szukanie nazwy funkcji |

Bez roota zamiast błędu składni widać błąd uprawnień, bo `bpftrace` najpierw czyta listę zdarzeń jądra.

## 2. Sonda nic nie wypisuje

1. Zdarzenie nie wystąpiło w oknie obserwacji: wywołaj je ręcznie w trakcie przebiegu.
2. Filtr jest za wąski: usuń go na próbę.
3. Zła nazwa procesu w `comm` (ucięta do 15 znaków): filtruj po ucięciu.
4. Sonda wpięta w inną funkcję niż myślisz: `sudo bpftrace -lv sonda`.
5. Przebieg ucięty zabiciem KILL: użyj `timeout -s INT`, żeby mapy zostały wypisane.

## 3. Lista kontrolna skryptu

1. Komentarz: cel, dokładne polecenie (`sudo timeout -s INT N bpftrace plik.bt [PID]`), jak czytać wynik.
2. Tracepoint zamiast kprobe, gdy istnieje; sprawdzone `bpftrace -l` na docelowym jądrze.
3. Filtr procesu lub PID przy częstych zdarzeniach; agregacja zamiast `printf`.
4. Mapy pomocnicze usuwane (`$u = delete(...)`) i czyszczone w `END`.
5. `sudo bpftrace --dry-run plik.bt` kończy się kodem 0, potem krótki przebieg z wywołanym zdarzeniem.
6. Bez `--unsafe` i bez `system()`.

## 4. Kontrola statyczna skryptem paczki

```
python3 $SKILL_DIR/scripts/sprawdz-skrypt-bt.py plik.bt
```

Skrypt nie uruchamia `bpftrace` i nie wymaga roota. Sprawdza:

| Kontrola | Poziom |
|---|---|
| komentarze `// Cel:`, `// Uruchom:`, `// Wynik:`, `// Narzut:` | błąd, gdy brak |
| wiersz `Uruchom:` zawiera `sudo`, `timeout`, `bpftrace` | błąd, gdy brak |
| `--unsafe` lub `system(` | błąd |
| `delete()` bez przypisania wyniku | błąd |
| mapa czasu (`@m[...] = nsecs`) bez `clear(@m)` | błąd |
| sonda na `sys_enter_`, `raw_syscalls`, `vfs_read`, `vfs_write` z `printf` i bez filtra | ostrzeżenie |

Wyjście: wiersz `<plik>: poprawny` albo `<plik>: BŁĄD` z listą, na końcu
`pliki: N, błędy: M, ostrzeżenia: W`. Kod wyjścia 1, gdy są błędy. Kontrola statyczna nie zastępuje
`--dry-run` z `sudo`: nie sprawdza, czy sondy dają się wpiąć w jądro.

## 5. Skrypt nie powinien

- wypisywać każdego częstego zdarzenia bez filtra;
- zostawiać map pomocniczych bez czyszczenia;
- używać funkcji jądra, których nie sprawdzono na docelowej wersji;
- zmieniać stanu systemu (`system()`, `--unsafe`);
- pracować bez ograniczenia czasu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/bledy-i-komunikaty.md`
