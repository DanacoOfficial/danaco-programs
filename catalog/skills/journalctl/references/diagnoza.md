---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa przy samym journalctl: pusty wynik, błędy filtrów, mylące liczby, brakujące wpisy"
---

# Diagnoza problemów z `journalctl`

## Kiedy czytać ten plik

Gdy samo polecenie zwraca pusty wynik, błąd albo wynik, który wygląda zbyt dobrze lub zbyt źle. Sprawdzone
11.10.2026 na systemd 259.

## Tabela

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik, kod 0, wskazówka `Hint: You are currently not seeing messages from other users` | brak uprawnień (danaco-nexus bez `sudo`) | `sudo journalctl ...`; sprawdź kontrolnie `sudo journalctl -k -b -n 1` |
| pusty wynik z `-q`, bez żadnego komunikatu | `-q` kasuje wskazówkę i `-- No entries --` | odróżnij brak uprawnień od braku wpisów (`wc -l` na szerszym zapytaniu) |
| `Failed to add filter for units: Brak danych` (kod 1) | `-u` ze wzorcem `*` bez dopasowania | `sudo journalctl -F _SYSTEMD_UNIT \| grep wzorzec`; popraw nazwę |
| `-u nazwa.service` pusty, kod 0 | nazwa nie istnieje, wpisy wyparte albo brak uprawnień | `-F _SYSTEMD_UNIT`, `--list-boots`, `sudo` |
| `Failed to parse timestamp: wczoraj` | polskie słowo w `--since` | `yesterday`, `today`, `-1h`, data `"RRRR-MM-DD GG:MM"` |
| `--since= must be before --until=` (kod 1) | odwrócone granice | zamień |
| `No journal boot entry found` (kod 1) | numer rozruchu poza listą | `--list-boots`, zwykle −1 lub ID |
| `Bad pattern "(": missing closing parenthesis` | błąd składni PCRE2 w `-g` | popraw wzorzec; zmień `(` na `\(` |
| `-g` bez trafień, kod 1 | wzorzec nie pasuje albo polskie wielkie litery | `references/grep-i-polskie-znaki.md` |
| wynik po polsku z nazwą miesiąca (`paź 10`) | domyślny format zależy od `LANG` | `-o short-iso` albo `-o json` |
| błąd `LC` w skrypcie porównującym tekst | komunikaty `journalctl` są tłumaczone | `LC_ALL=C` w skrypcie |
| wywołanie wisi | brak `--no-pager` w terminalu albo `-f` bez `timeout` | `--no-pager`, `timeout N` |
| `-f` z `--user` nie pokazuje wpisów | zachowanie w próbie 11.10.2026 | `-f` bez `--user` i z filtrem `-g` lub `-t` |
| wynik nie obejmuje kilku dni | rotacja (limit `SystemMaxUse`) | pierwszy wiersz `--list-boots`; `references/rozmiar-i-rotacja.md` |
| `Suppressed N messages` albo `Missed N messages` | journald odrzucił nadmiar | wniosek ostrożny: dane niepełne; napraw gadatliwe źródło |
| liczby w `-o json` nie sumują się | `MESSAGE` nie tekst (tablica, null), `ignore_errors` | policz `wc -l` pliku i wczytane wiersze |
| `PRIORITY` porównuje się źle w jq | to napis | `tonumber` |
| `-p err` nie pokazuje ostrzeżeń jądra | `err` to poziom 3 i wyżej | `-p warning` |
| `-k` puste bez `sudo` | jądro jest w dzienniku systemowym | `sudo journalctl -k` |
| `--disk-usage` pokazuje 440M zamiast 1G | bez `sudo` liczy tylko pliki konta | `sudo journalctl --disk-usage` |
| nazwa jednostki w wyniku to `session-N.scope` | proces z sesji logowania, nie usługa | `_PID`, `_COMM`, `SYSLOG_IDENTIFIER` wskażą program |
| wpis z jednostki `init.scope` | to `systemd[1]` (menedżer) | pole `UNIT=` wskazuje jednostkę, której dotyczy komunikat |
| wiersze z tej samej sekundy w złej kolejności | sortowanie po sekundzie | `-o short-iso-precise` lub `--output-fields` z `__SEQNUM` |
| kursor nie działa po czyszczeniu | wpis wyparty | odczyt zaczyna się od najbliższego dostępnego; użyj okna czasu |
| próba `systemd-run --user` nie zostawia jednostki | `--collect` usuwa ją po zakończeniu | oczekiwane; dziennik jednostki zostaje (`journalctl --user -u nazwa`) |
| `systemd-run --user` bez `-p MemoryMax` | brak limitu pamięci nie wywoła OOM | ustaw `-p MemoryMax=48M -p MemorySwapMax=0` |

## Kolejność sprawdzania pustego wyniku

1. Czy było `sudo` (danaco-kvm-gra2: `sudo -n`) albo grupa `adm` (danaco-nexus)?
2. Czy okno obejmuje zdarzenie (`--since`, `-b`)? Czy dziennik sięga tak daleko (`--list-boots`)?
3. Czy nazwa jednostki lub program istnieje w dzienniku (`-F _SYSTEMD_UNIT`, `-F SYSLOG_IDENTIFIER`)?
4. Czy usługa w ogóle pisze do dziennika (inaczej: plik logu aplikacji, `lnav`)?
5. Czy filtr priorytetu nie odcina wpisów (`-p warning`)?

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/diagnoza.md`
