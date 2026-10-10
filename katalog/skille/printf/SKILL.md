---
name: printf
description: "Formatuje tekst i liczby według wzorca (%s, %-10s, %05d, %.2f, %x, %e, %b) przewidywalniej niż echo: /usr/bin/printf to uutils coreutils 0.10 (kropka dziesiętna niezależnie od locale), a samo printf w bashu to polecenie wbudowane, które pod pl_PL odrzuca liczby z kropką. Sięgaj po ten skill, gdy w skrypcie trzeba wypisać kwotę z dwoma miejscami po przecinku, zbudować wyrównany raport tekstowy, wygenerować wiersze CSV, nazwy plików z zerami wiodącymi, i przy błędzie nieprawidłowa liczba albo value not completely converted."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0193
  program: printf
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# printf

Na serwerze istnieją dwa `printf`:

| Wywołanie | Co to jest | Liczby z kropką pod pl_PL |
|---|---|---|
| `printf` w bashu | polecenie wbudowane powłoki | błąd `nieprawidłowa liczba`, wynik `3,00` |
| `/usr/bin/printf` (= `/danaco-nexus/danaco-programs/bin/printf`) | uutils coreutils 0.10.0 | poprawnie, zawsze z kropką |

Wpis w katalogu dotyczy programu `/usr/bin/printf`. Do tekstu wystarczy wbudowany `printf`; do
liczb ułamkowych wołaj `/usr/bin/printf` albo ustaw `LC_NUMERIC=C`.

## Kiedy `printf`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wiersz tekstu, kwota, wyrównany raport w skrypcie | `printf` |
| liczby z jednostkami K, M, G | `numfmt` |
| tabela z pliku CSV/TSV | `column -t`, `qsv table`, `tabulate`, `mlr --opprint` |
| wyrównanie kolumn z polskimi literami | `awk` (gawk liczy znaki) |

## Najczęstsze wywołania

```bash
/usr/bin/printf '%-12s %10.2f PLN\n' 'Faktura 7/09' 1234.5
printf '%s;%s\n' "$id" "$nazwa" >> wynik.csv        # wiersz CSV (tekst — wbudowany wystarczy)
printf -v nazwa 'raport_%03d.txt' 7                  # do zmiennej (tylko wbudowany): raport_007.txt
printf '%s\n' "${lista[@]}"                          # tablica bash, każdy element w wierszu
printf '%q\n' "$sciezka"                             # ścieżka bezpiecznie zacytowana (wbudowany)
```

## Pułapki

- Wbudowany `printf` pod pl_PL: `printf '%.2f' 3.14159` → `nieprawidłowa liczba` i `3,00`.
  `/usr/bin/printf` albo `LC_NUMERIC=C printf` dają `3.14`.
- `/usr/bin/printf` nie przyjmuje przecinka: `'%.2f' 3,14` → `value not completely converted`,
  wynik `3.00` i kod 1. Dane z polskiego Excela zamień najpierw `tr , .`.
- Szerokość pola (`%-8s`) liczona jest w bajtach w obu wersjach: `żż` (4 bajty) nie dostanie
  dopełnienia do 4 znaków. Kolumny z polskimi literami wyrównuj w `awk` albo `column -t`.
- Wzorzec powtarza się dla nadmiarowych argumentów (`printf '%s=%s\n' a 1 b 2` → dwa wiersze);
  brakujące argumenty są puste, bez błędu.
- Nie wstawiaj danych do wzorca (`printf "$tekst"`) — `%` i `\` w danych zostaną zinterpretowane.
  Zawsze `printf '%s' "$tekst"`.

## Przepisy

```bash przepis
/usr/bin/printf '%.2f\n' 3.14159
LC_NUMERIC=pl_PL.UTF-8 /usr/bin/printf '%.2f\n' 2.5
# oczekiwane: 3.14
# oczekiwane: 2.50
```

```bash przepis
if LC_ALL=pl_PL.UTF-8 bash -c "printf '%.2f\n' 3.14159" 2>&1; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: nieprawidłowa liczba
```

```bash przepis
/usr/bin/printf '%-12s|%8.2f|\n' 'Faktura 7' 1234.5
/usr/bin/printf '%05d %x %o\n' 42 255 8
# oczekiwane: Faktura 7   | 1234.50|
# oczekiwane: 00042 ff 10
```

```bash przepis
/usr/bin/printf '[%-4s]\n' 'żż'
awk 'BEGIN { printf "[%-4s]\n", "żż" }'
# oczekiwane: [żż]
# oczekiwane: [żż  ]
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `printf` · danaco-id-0193 · plik `SKILL.md`
