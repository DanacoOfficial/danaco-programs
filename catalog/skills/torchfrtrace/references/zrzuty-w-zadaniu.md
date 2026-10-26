---
skill: torchfrtrace
danaco-id: danaco-id-0050
program: torchfrtrace
plik: references/zrzuty-w-zadaniu.md
temat: "Jak zebrać zrzuty Flight Recorder z prawdziwego zadania rozproszonego i jak czytać raport"
---

# Zrzuty Flight Recorder w prawdziwym zadaniu

## Kiedy czytać ten plik

Czytaj, gdy zadanie `torchrun` albo `accelerate` w kilku procesach wisi bez wyjątku, gdy trzeba
wpiąć zbieranie zrzutów do skryptu treningu albo gdy raport `torchfrtrace` trzeba przełożyć na
konkretną linię kodu do poprawy.

## Mechanizm

Flight Recorder to pierścieniowy bufor w każdym procesie, który zapamiętuje ostatnie operacje
zbiorcze (`all_reduce`, `broadcast`, `barrier`…) z numerem sekwencji, grupą, rozmiarami tensorów,
stanem i stosem wywołań. Zawieszenie zwykle wynika z tego, że jeden proces wywołał operację, której
inny nie wywołał (inna gałąź `if rank == 0`, inna liczba partii danych, wyjątek złapany w jednym
procesie). Porównanie zrzutów wszystkich procesów wskazuje pierwszą rozbieżną operację.

## Włączenie

| Zmienna | Znaczenie |
|---|---|
| `TORCH_FR_BUFFER_SIZE=2000` | rozmiar bufora (liczba wpisów); 0 wyłącza zapis; stara nazwa `TORCH_NCCL_TRACE_BUFFER_SIZE` działa z ostrzeżeniem |
| `TORCH_FR_DUMP_TEMP_FILE=$TMPDIR/fr/slad_` | przedrostek plików przy automatycznym zrzucie (backend NCCL po przekroczeniu czasu) |

Na tym serwerze jest tylko backend `gloo` (CPU) — automatycznego zrzutu po przekroczeniu czasu nie
ma, więc zrzut wywołuje sam skrypt:

```python
from torch._C._distributed_c10d import _dump_fr_trace
try:
    dist.barrier(timeout=datetime.timedelta(seconds=120))
except Exception:
    open(f"{katalog}/slad_{dist.get_rank()}", "wb").write(_dump_fr_trace())
    raise
```

Każdy proces zapisuje plik `<przedrostek><rank>`; katalog musi zawierać zrzuty wszystkich procesów
(albo użyj `--allow-incomplete-ranks`).

## Naprawa zrzutów z gloo

Zrzut z gloo (torch 2.14) ma w `pg_config` grupę o pustej nazwie, a wpisy odwołują się do grup po
numerze — `torchfrtrace` kończy się `KeyError: ('0', 0)` także w trybie `-j`. Skrypt
`scripts/uzupelnij-pg-config.py "[0, 1, …]" slad_*` dopisuje grupy na podstawie wpisów (lista
procesów w argumencie). Po nim analiza działa.

## Czytanie raportu

```
Not all ranks joining collective, sequence number: 4
group info: 1:trening
collective: gloo:all_reduce
missing ranks: {1}
collective state: scheduled
collective stack trace:
 … <module> at …/trening.py:10
```

- `sequence number` — numer operacji w grupie; wszystko przed nim było zgodne.
- `missing ranks` — procesy, które tej operacji nie wywołały; szukaj w kodzie warunku, który je
  pominął.
- `collective stack trace` — linia w skrypcie, która wywołała operację w procesie, który ją wywołał.
- `input sizes` różne między procesami oznaczają niezgodność kształtów (inna długość partii).
- Brak zgłoszeń oznacza zgodne zrzuty — zawieszenie leży poza operacjami zbiorczymi (np. wejście
  i wyjście, blokada w kodzie użytkownika).

Opcje: `--selected-ranks 0 3` zawęża wydruk, `--pg-filters trening` wybiera grupę,
`--print_stack_trace` dokłada stosy, `-j` wypisuje surowe wpisy, `-o plik` zapisuje spłaszczoną bazę
wpisów jako pickle (format może się zmieniać; analiza i tak idzie na ekran).
Komunikat „tabulate is not installed” zmienia tylko wygląd tabel.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `torchfrtrace` · danaco-id-0050 · plik `references/zrzuty-w-zadaniu.md`
