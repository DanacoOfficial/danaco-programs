---
skill: joern-scan
danaco-id: danaco-id-0068
program: joern-scan
plik: references/wyniki-i-workspace.md
temat: "Czytanie wyników joern-scan, katalog workspace, flaga --overwrite, czas uruchomienia, sieć przy pierwszym starcie"
---

# Wyniki, workspace i czas uruchomienia joern-scan

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy interpretujesz wiersze `Result:`, gdy skan po zmianie kodu daje stary
wynik, gdy uruchomienie jest wolne albo gdy pierwsze uruchomienie kończy się błędem sieci.

## Spis treści

1. Format wyniku
2. Waga zgłoszenia
3. Katalog workspace
4. Przebudowa grafu: --overwrite
5. Czas uruchomienia
6. Pierwsze uruchomienie i sieć
7. Sesja interaktywna po skanie
8. Ciężkie skany na serwerze współdzielonym

## 1. Format wyniku

Każde zgłoszenie to wiersz:

```
Result: 4.0 : Dangerous functions `strcpy` or `strncpy` used: podatny.c:5:kopiuj
```

| Pole | Znaczenie |
|---|---|
| `Result:` | początek zgłoszenia |
| `4.0` | waga zgłoszenia (większa liczba, poważniejsze znalezisko) |
| tekst po dwukropku | krótki opis reguły |
| `podatny.c:5:kopiuj` | lokalizacja: plik, linia, funkcja |

Wiersze `[INFO] Start of pass...` to log budowy grafu. Po skanie program podpowiada:
`Run `joern --for-input-path kod_c` to explore interactively`.

## 2. Waga zgłoszenia

W zmierzonych skanach: `malloc` bez kontroli wyniku miał wagę 3.0, a użycie `strcpy` wagę 4.0.
Waga porządkuje zgłoszenia z jednego skanu, ale nie zastępuje oceny: podwójne `free` w tym samym
pliku nie zostało zgłoszone wcale. Każde zgłoszenie potwierdź w kodzie źródłowym.

## 3. Katalog workspace

Każdy skan tworzy podkatalog `workspace/<nazwa-projektu>/` z zapisanym grafem (`cpg.bin.tmp`) w
katalogu, z którego uruchomiono polecenie. Powtórny skan tego samego katalogu źródłowego bez
usunięcia `workspace/` korzysta z zapisanego grafu: w logu widać
`Loading base CPG from: .../workspace/kod_c/cpg.bin.tmp` i `Creating working copy of CPG to be safe`.

Skutki:

- kolejne skany (inne reguły) są szybsze, bo graf nie jest budowany od nowa;
- zmiany w plikach źródłowych nie są uwzględniane, dopóki graf nie zostanie przebudowany.

## 4. Przebudowa grafu: --overwrite

```
joern-scan --overwrite --language c kod_c
```

Opcja `--overwrite` (potwierdzona w pomocy programu) wymusza przebudowę grafu. Używaj jej po każdej
edycji plików źródłowych. Bez niej kolejne skany mogą po cichu analizować starą wersję kodu.
Alternatywa: usunięcie katalogu `workspace/` przez `rm`.

## 5. Czas uruchomienia

Joern to JVM ze Scalą 3. Narzut startowy to kilkanaście sekund na każde uruchomienie `joern-scan`,
niezależnie od rozmiaru kodu; budowa grafu dla jednoplikowego przykładu dodaje kolejne sekundy.
Planuj limity czasu odpowiednio (przepisy w `SKILL.md` mają limit 600 s). Przy wielu regułach
uruchamianych osobno koszt startu płacisz za każdym razem, więc zestawy reguł łącz tam, gdzie
to możliwe.

## 6. Pierwsze uruchomienie i sieć

Pierwsze uruchomienie pobiera zapytania (reguły) przez sieć. Gdy sieć jest niedostępna, pierwszy
skan może się nie udać. Kolejne uruchomienia korzystają z pobranych zapytań. Nie traktuj błędu
sieci przy pierwszym skanie jako błędu analizy; ponów, gdy sieć wróci.

## 7. Sesja interaktywna po skanie

Podpowiedź `joern --for-input-path kod_c` otwiera interaktywną powłokę z wczytanym grafem, do
pracy człowieka. W agencie i w skryptach nie uruchamiaj `joern` bez `--script` i `< /dev/null`,
bo polecenie czeka na wejście i zawiesza proces. Własne zapytania pisze się w skillu `joern`.

## 8. Ciężkie skany na serwerze współdzielonym

```
flock "$TMPDIR/joern-scan.blokada" nice -n 19 ionice -c3 timeout 3600 \
  joern-scan --language c katalog < /dev/null
```

`flock` ustawia kolejkę, `nice` i `ionice` obniżają priorytet, `timeout` kończy zawieszony
proces. Katalog `workspace/` powstaje w katalogu uruchomienia, więc uruchamiaj skany w katalogu
projektu lub w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-scan` · danaco-id-0068 · plik `references/wyniki-i-workspace.md`
