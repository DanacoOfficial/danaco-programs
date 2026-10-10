---
name: numfmt
description: "Zamienia liczby na jednostki czytelne dla człowieka (--to=iec: 1,0M, --to=si: 1,5M, --to=iec-i: 1,0Mi) i z powrotem (--from=iec), grupuje tysiące (--grouping), formatuje wybrane pole wiersza (--field, -d) i nagłówek (--header) — uutils coreutils 0.10 na danaco-nexus. Sięgaj po ten skill, gdy w raporcie trzeba pokazać rozmiary plików lub transfer czytelnie, przeliczyć 2K albo 1,5M na bajty, sformatować kolumnę z wyjścia du lub ls, i gdy numfmt zwraca przecinek zamiast kropki albo invalid suffix."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0155
  program: numfmt
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# numfmt

`numfmt` przelicza liczby z argumentów albo z pola każdego wiersza wejścia. Na serwerze to uutils
coreutils 0.10.0; wersja GNU: `gnunumfmt`. Separator dziesiętny i grupowania bierze z locale —
domyślnie `pl_PL.UTF-8`.

## Kiedy `numfmt`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| bajty ↔ K/M/G w potoku, kolumna rozmiarów | `numfmt` |
| rozmiary katalogów od razu czytelnie | `du -h`, `ls -lh` (ale sortuj `du -b` + `numfmt`) |
| formatowanie w zapytaniu | `duckdb` (`format_bytes()`, `printf`) |
| kwoty z dwoma miejscami | `/usr/bin/printf '%.2f'` |

## Jednostki

| Opcja | Podstawa | `1048576` → |
|---|---|---|
| `--to=iec` | 1024, przyrostek K, M, G | `1,0M` |
| `--to=iec-i` | 1024, przyrostek Ki, Mi, Gi | `1,0Mi` |
| `--to=si` | 1000, przyrostek k, M, G | `1,1M` |

## Najczęstsze wywołania

```bash
du -sb /danaco-nexus/danaco-projects/* | sort -n | numfmt --field=1 --to=iec
LC_ALL=C numfmt --from=iec 1.5M                    # → 1572864 (wejście z kropką)
echo 'plik;2048' | numfmt -d ';' --field=2 --to=iec  # pole w CSV ze średnikiem
LC_ALL=C numfmt --to=iec --suffix=B --format='%.1f' 1048576   # → 1.0MB
```

## Pułapki

- Pod pl_PL wynik ma przecinek (`1,5M`), a wejście z kropką (`--from=iec 1.5M`) kończy się
  `invalid suffix in input` i kodem 2. W skryptach i przy danych z kropką: `LC_ALL=C numfmt`.
- `--grouping` pod pl_PL wstawia twardą spację U+00A0 (`1 234 567`) — wygląda jak spacja, ale
  nie da się jej rozdzielić `cut -d' '` ani przeczytać z powrotem jako liczby. Do danych
  maszynowych nie grupuj.
- `--to=iec` to potęgi 1024, `--to=si` potęgi 1000 — dyski i transfer sieciowy podaje się zwykle w SI.
- Domyślne zaokrąglenie to „od zera” (`1501` → `1,6k`); do zaokrąglenia matematycznego
  `--round=nearest`.
- Wartość nieliczbowa przerywa pracę; `--invalid=warn` wypisze ją bez zmian i pójdzie dalej.

## Przepisy

```bash przepis
numfmt --to=iec 1500000
LC_ALL=C numfmt --to=iec 1500000
# oczekiwane: 1,5M
# oczekiwane: 1.5M
```

```bash przepis
LC_ALL=C numfmt --from=iec 1.5M
if numfmt --from=iec 1.5M 2>/dev/null; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: 1572864
# oczekiwane: kod=2
```

```bash przepis
printf 'a 2048\nb 1048576\n' | LC_ALL=C numfmt --field=2 --to=iec | tail -n 1
# oczekiwane: 1.0M
```

```bash przepis
numfmt --grouping 1234567 | od -An -c | tr -s ' ' | head -n 1
# oczekiwane: 1 302 240 2 3 4 302 240 5 6 7
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `numfmt` · danaco-id-0155 · plik `SKILL.md`
