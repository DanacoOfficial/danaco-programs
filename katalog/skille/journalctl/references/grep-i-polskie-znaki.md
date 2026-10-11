---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/grep-i-polskie-znaki.md
temat: "journalctl --grep (PCRE2) z polskim tekstem: wielkość liter, bajty, alternatywy, wykluczenia, kody wyjścia"
---

# `--grep` i polskie znaki

## Kiedy czytać ten plik

Gdy szukasz w treści komunikatów po polsku („Połączenie z bazą przerwane", „Brak miejsca", „Nie można") albo
budujesz wzorzec regularny z wykluczeniami.

## 1. Sprawdzone zachowanie (11.10.2026, systemd 259, `LANG=pl_PL.UTF-8`)

Wpisy próbne: `Połączenie z bazą przerwane: limit czasu 30 s` i `Połączenie z kolejką odrzucone po 3 próbach`.

| Wzorzec | Trafienia | Wniosek |
|---|---|---|
| `połączenie z` | tak | wzorzec z samych małych liter: wielkość liter ignorowana (tu tylko `P` i `p`, ASCII) |
| `POŁĄCZENIE z` | 0 | wzorzec z wielką literą jest czuły na wielkość liter |
| `(?i)POŁĄCZENIE z` | 0 | `(?i)` nie składa wielkich polskich liter: `Ł` nie równa się `ł` |
| `po(ł\|Ł)(ą\|Ą)czenie` | tak | jawne alternatywy działają |
| `PO(ł\|Ł)(ą\|Ą)CZENIE` | 0 | wzorzec z wielkimi literami ASCII jest czuły na wielkość (`Po` ≠ `PO`) |
| `(?i)po(ł\|Ł)(ą\|Ą)` | tak | `(?i)` działa dla ASCII, polskie litery podaj parą |
| `po.{4}czenie z baz` | tak | kropka to jeden **bajt**; polska litera w UTF-8 to 2 bajty, więc `łą` to `.{4}` |
| `po[łŁ]` | tak | klasa działa dla pojedynczej litery, ale kropka liczy bajty; dla spójności preferuj alternatywę `(ł\|Ł)` |

Reguły: (1) wielkość liter ignorowana tylko, gdy cały wzorzec jest z małych liter, i tylko dla ASCII; (2) polskie
wielkie i małe litery podawaj jawnie parą `(ł|Ł)`, `(ą|Ą)`, `(ę|Ę)`, `(ó|Ó)`, `(ś|Ś)`, `(ć|Ć)`, `(ń|Ń)`, `(ź|Ź)`,
`(ż|Ż)`; (3) nie traktuj kropki jako „jednej polskiej litery" (to bajt).

Prostsza metoda dla tekstów, w których liczy się rdzeń: szukaj fragmentu ASCII bez polskich liter
(`czenie z baz`, `limit czasu`, `odrzucone po`).

## 2. Komunikaty systemu bywają po polsku, a usług po angielsku

Komunikaty programu `journalctl` (błędy filtrów) są tłumaczone przez `LANG` (`Brak danych` zamiast
`No data available`), więc w skryptach ustaw `LC_ALL=C`, gdy porównujesz tekst. Wiersze `systemd`
(`Failed with result`, `Started`) zostają po angielsku. Treść wpisów usług jest taka, jak napisał program.

## 3. Wykluczenia i alternatywy

```bash
# alternatywa
sudo journalctl -q --no-pager --since -1h -g 'Failed with result|Main process exited' -o short-iso
# wykluczenie: wszystkie wiersze, które nie zawierają UFW BLOCK (PCRE2, negatywne spojrzenie w przód)
sudo journalctl -q --no-pager -k --since -1h -g '^(?!.*UFW BLOCK)' -o cat | wc -l
# policz zamiast czytać
sudo journalctl -q --no-pager -k --since -1h -g 'UFW BLOCK' -o cat | wc -l
```

W godzinie 23:20 do 00:20 jądro danaco-nexus miało 928 wierszy bez `UFW BLOCK` i 186 z nim; zapora potrafi
zdominować wynik `-k` i trzeba ją wyłączyć wzorcem.

## 4. `-g` a inne filtry

`-g` działa na polu `MESSAGE` po zastosowaniu pozostałych filtrów (`-u`, `-p`, `--since`, `-b`), więc najpierw
zawężaj filtrami, a wzorzec zostaw na koniec; przy wzorcu stosowanym do całego rozruchu zapytanie trwa długo.
Opcja `--case-sensitive=yes|no` wymusza zachowanie wielkości liter niezależnie od wzorca, ale `--case-sensitive=no` też nie złożyło `POŁĄCZENIE` z `Połączenie` (0 trafień): polskie litery trzeba podać parą.

## 5. Kody wyjścia i błędy

| Sytuacja | Kod | Komunikat |
|---|---|---|
| brak trafień `-g` | 1 | (brak) |
| brak wpisów w oknie, filtr pól | 0 | (brak przy `-q`) |
| zły wzorzec | 0 w potoku z `head`; komunikat na stderr | `Bad pattern "(": missing closing parenthesis` |
| `-u` ze wzorcem `*` bez dopasowania | 1 | `Failed to add filter for units` |

Sprawdzaj kod `journalctl`, nie kod końca potoku: `set -o pipefail` w skrypcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/grep-i-polskie-znaki.md`
