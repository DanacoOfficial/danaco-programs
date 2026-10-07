---
skill: qpdf
danaco-id: danaco-id-0444
program: qpdf
plik: references/szyfrowanie-naprawa-i-rozmiar.md
temat: "Szyfrowanie AES-256 i hasła, naprawa uszkodzonych PDF, kody wyjścia, linearyzacja, rozmiar plików, postać QDF"
---

# Szyfrowanie, naprawa, linearyzacja i rozmiar

## Kiedy czytać ten plik

Czytaj go, gdy zakładasz lub zdejmujesz hasło z PDF, gdy plik jest uszkodzony, gdy skrypt musi rozróżniać kody
wyjścia, gdy plik ma szybko otwierać się w przeglądarce albo gdy zależy Ci na zmniejszeniu rozmiaru.

## Szyfrowanie AES-256

```bash
qpdf --encrypt --user-password=klient1 --owner-password=wlasciciel9 --bits=256 \
  --print=none --extract=n --modify=none -- wejscie.pdf szyfr.pdf
qpdf --show-encryption --password=klient1 szyfr.pdf
printf '%s\n' "$HASLO" | qpdf --password-file=- --decrypt szyfr.pdf odszyfrowany.pdf
```

`--show-encryption` pokazuje `R = 6` (AES-256) oraz uprawnienia: `print high resolution: not allowed`, `extract
for any purpose: not allowed`, `modify other: not allowed`. Sprawdzenie `qpdf --check szyfr.pdf` bez hasła daje
`invalid password` i kod 2.

Opcje: `--user-password`, `--owner-password`, `--bits=256`, `--print=none|low|full`, `--extract=n`,
`--modify=none|...`, `--decrypt`, `--password=`, `--password-file=PLIK|-`, `--copy-encryption`,
`--remove-restrictions`. Hasło podawaj przez standardowe wejście (`--password-file=-`), nie przez
`--password=`, bo trafia do historii powłoki i listy procesów.

## Ograniczenia bez hasła użytkownika to nie zabezpieczenie

```bash
qpdf --encrypt --owner-password=tylkowlasciciel --bits=256 --print=none -- wejscie.pdf ograniczony.pdf
qpdf --requires-password ograniczony.pdf; echo "kod=$?"
qpdf --decrypt ograniczony.pdf wolny.pdf
```

PDF z samym hasłem właściciela otwiera każdy (`--requires-password` zwraca kod 3), a `qpdf --decrypt` zdejmuje
ograniczenia bez żadnego hasła. Jeśli dokument ma być naprawdę chroniony, ustaw hasło użytkownika.
`--remove-restrictions` dotyczy ograniczeń podpisanych dokumentów, a nie szyfrowania.

## Kody wyjścia

| Kod | Znaczenie | Przykład |
|---|---|---|
| 0 | brak błędów i ostrzeżeń | `--check` poprawnego pliku |
| 2 | błędy, pliku wynikowego nie ma | brak dostępu (AppArmor), złe hasło, nienaprawialny plik |
| 3 | ostrzeżenia, wynik powstał | naprawa uszkodzonej tablicy xref |

`--warning-exit-0` zamienia kod 3 na 0. `--requires-password` zwraca 0, gdy plik ma hasło użytkownika, 2, gdy nie
jest zaszyfrowany, i 3, gdy ma tylko hasło właściciela. Pomoc o kodach: `qpdf --help=exit-status`.

## Naprawa uszkodzonego pliku

```bash
qpdf --check zle-xref.pdf; echo "kod=$?"
qpdf zle-xref.pdf naprawiony.pdf; echo "kod=$?"
qpdf --check naprawiony.pdf; echo "kod=$?"
```

Plik z zepsutym wskaźnikiem `startxref` `qpdf` odbudował („Attempting to reconstruct cross-reference table”):
pierwsze dwa polecenia dały ostrzeżenia i kod 3, trzecie kod 0. Plik ucięty w połowie, bez słownika trailer, nie
dał się naprawić: `unable to find trailer dictionary while recovering damaged file`, kod 2 i brak wyniku. Wtedy
poproś o ponowne przesłanie pliku.

`qpdf --check` sprawdza strukturę, a nie wygląd. Stronę obejrzyj przez `pdftoppm -r 40 -png`.

## Linearyzacja

```bash
qpdf --linearize plik.pdf plik-lin.pdf
qpdf --check plik-lin.pdf | grep linearized
```

Plik rośnie o około 2 procent (1 432 715 na 1 466 092 B), ale przeglądarka pokazuje pierwszą stronę, zanim
pobierze resztę. Ma to sens przy dużych PDF podlinkowanych na stronie. Zapis w miejscu: `--replace-input`.

## Rozmiar: qpdf a gs

| Narzędzie | Wynik na pliku 1 432 715 B |
|---|---|
| `qpdf --object-streams=generate --recompress-flate --compression-level=9` | 1 424 845 B (−0,5 procent), 0,15 s, bezstratnie |
| `gs -dPDFSETTINGS=/ebook` | 835 638 B (−42 procent), 1,45 s, przekodowanie obrazów |

Gdy liczy się waga pliku, użyj `gs`, a `qpdf` na końcu do `--linearize`, szyfrowania i kontroli. Odwrotna
kolejność nie ma sensu: `gs` zdejmie szyfrowanie i linearyzację. Na małych plikach `object streams` potrafią
plik lekko powiększyć (11 818 na 11 926 B).

## Postać QDF

```bash
qpdf --qdf --object-streams=disable plik.pdf qdf.pdf
```

Plik w postaci QDF (`%QDF-1.0`) ma każdy obiekt czytelny jako tekst, więc można go przeglądać `grep`-em
(na przykład `/ColorSpace`, `/Rotate`, `/Font`). Rozmiar rośnie (11 818 na 20 608 B). Służy wyłącznie do
diagnozy, nie do wysyłki.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `invalid password`, kod 2 | plik zaszyfrowany, brak albo złe hasło | `--password=` lub `--password-file=-` |
| `unable to find trailer dictionary`, kod 2 | plik ucięty | nowa kopia |
| kod 3 i `file is damaged` | naprawa z ostrzeżeniami | sprawdź `--check` (0) i wizualnie |
| „zabezpieczony” PDF otwiera się bez hasła | tylko hasło właściciela | hasło użytkownika |
| plik po `--linearize` większy | struktura pomocnicza | to normalne |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qpdf` · danaco-id-0444 · plik `references/szyfrowanie-naprawa-i-rozmiar.md`
