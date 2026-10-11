---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/okno-czasu-i-kursory.md
temat: "Okno czasu wokół zdarzenia, formaty --since i --until, kursory do czytania przyrostowego, porównania okresów"
---

# Okno czasu i kursory

## Kiedy czytać ten plik

Gdy dobierasz okno wokół zdarzenia, powtarzasz zapytanie co jakiś czas (monitorowanie, pętla naprawy) albo
porównujesz godzinę awarii z godziną referencyjną.

## 1. Formaty czasu przyjmowane przez `--since` i `--until`

| Zapis | Znaczenie |
|---|---|
| `"2026-10-10 21:14:17"` | dokładny czas; w strefie serwera (UTC), chyba że dodasz `UTC` albo `--utc` |
| `"2026-10-10"` | od północy tego dnia |
| `"21:14"` | dziś o tej godzinie |
| `-30min`, `-2h`, `-1d` | względem teraz |
| `yesterday`, `today`, `now` | angielskie słowa; po polsku nie działa |
| `"2026-10-10 21:14 +02:00"` | z przesunięciem |

Serwery Danaco są w UTC; w Warszawie jest +2 godziny latem i +1 zimą. W raporcie zawsze UTC i podpis „UTC".
`--utc` zmienia także wyświetlanie. Błąd `Failed to parse timestamp` to zwykle słowo polskie albo złą
data; `--since= must be before --until=` to odwrócone granice.

## 2. Jak dobrać okno wokół zdarzenia

| Zdarzenie | Okno | Uzasadnienie |
|---|---|---|
| jednorazowa awaria o znanym czasie | od −10 min do +2 min | przyczyna zwykle poprzedza o sekundy do minut |
| usługa padająca w pętli | od pierwszego `Started` po poprzednim spokoju do teraz | potrzebny pierwszy upadek, nie setny |
| „od wczoraj coś wolniej" | doba przed i po zmianie, liczone godzinami | porównanie rozkładu godzinowego |
| restart serwera | koniec poprzedniego rozruchu i początek bieżącego | `-b -1 -n 200` i `-b 0 --since` od rozruchu |
| zadanie okresowe (timer, cron) | cykl przed i po, o tej samej godzinie | porównanie z dniem bez awarii |

Strategia cofania, gdy w oknie brak przyczyny: poszerzaj do tyłu co 30 minut, nie w przód.

## 3. Wiersze wokół wpisu

```bash
sudo journalctl -q --no-pager --since "2026-10-10 21:13:55" --until "2026-10-10 21:14:25" -o short-iso-precise
bash $SKILL_DIR/scripts/okno-wokol.sh "2026-10-10 21:14:17" 20 4     # 20 s przed i po, priorytet warning i wyżej
DZIENNIK="sudo journalctl" bash $SKILL_DIR/scripts/okno-wokol.sh "2026-10-10 21:14:17" 20
```

`-o short-iso-precise` pokazuje mikrosekundy i pozwala ułożyć kolejność wpisów z tej samej sekundy.
Wpisy z jednej sekundy mogą mieć ten sam znacznik; wtedy decyduje kolejność w dzienniku, nie sortowanie.

## 4. Kursory: czytaj tylko to, co nowe

Kursor to napis `s=...;i=...;b=...;m=...;t=...;x=...` wskazujący jeden wpis. Trzy sposoby użycia:

```bash
# 1. zapamiętaj ostatni wpis i czytaj później tylko nowsze
kursor=$(journalctl -q --no-pager -u usluga -n 1 -o json | jq -r .__CURSOR)
journalctl -q --no-pager -u usluga --after-cursor="$kursor" -o short-iso

# 2. plik kursora: pierwsze wywołanie czyta wszystko i zapisuje kursor, kolejne tylko nowe
journalctl -q --no-pager -u usluga --cursor-file=$TMPDIR/usluga.cur -o short-iso

# 3. kursor na końcu wyniku człowieka
journalctl --no-pager -u usluga -n 20 --show-cursor
```

Pułapki: `--cursor-file` przy pierwszym wywołaniu zwraca cały dziennik dopasowany do filtrów (dodaj `-n` albo
`--since`, jeśli chcesz mniej); kursor działa w obrębie tego samego zestawu plików dziennika, a po rotacji
wpisu może już nie być, wtedy odczyt zaczyna się od najbliższego istniejącego.
Pliku kursora nie trzymaj w `~`; użyj `$TMPDIR`.

## 5. Porównanie godzin

Rozkład godzinowy liczby błędów pozwala odróżnić awarię (skok o jednej godzinie) od stałego tła (równy
poziom). Szczegółowe zapytania: `references/json-i-analiza.md`. Minimalnie:

```bash
sudo journalctl -q --no-pager -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 10
```

Druga tabela wyniku to godziny z największą liczbą wpisów. 10.10.2026 pierwsze miejsce (61 514 wpisów, godzina 03:00)
było pętlą jednego programu (`austin`), a rosnące 437, 2074 i 557 w godzinach 21:00 do 23:00 należały do jednej usługi, `danaco-nexus-valkey-przedsionek.service`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/okno-czasu-i-kursory.md`
