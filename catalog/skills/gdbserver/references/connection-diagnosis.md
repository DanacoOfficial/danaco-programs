---
skill: gdbserver
danaco-id: danaco-id-0709
program: gdbserver
plik: references/connection-diagnosis.md
temat: "Diagnoza połączenia gdb z gdbserver: odmowa, zawieszenie, brak symboli, rozjazd binarek"
---

# Diagnoza połączenia gdb z gdbserver

## Kiedy czytać ten plik

Czytaj go, gdy `target remote` kończy się błędem, klient wisi, albo stos z sesji zdalnej nie ma nazw
funkcji i numerów wierszy.

## Spis treści

1. Odmowa połączenia
2. Zawieszenie
3. Stos bez symboli
4. Binarka inna niż uruchomiona
5. Sprzątanie

## 1. Odmowa połączenia

| Komunikat po stronie gdb | Przyczyna | Naprawa |
|---|---|---|
| `Connection refused` | serwer jeszcze nie nasłuchuje albo inny port | poczekaj na wiersz `Listening on port` w dzienniku serwera |
| `Connection timed out` | zapora albo zły adres | sprawdź `ss -ltn` po stronie serwera, tunel SSH |
| `Remote communication error. Target disconnected` | program zakończył się przed połączeniem | uruchom serwer bez `--once`, sprawdź dziennik serwera |
| `Address already in use` (po stronie serwera) | port zajęty | wybierz wolny port programowo (`bind` na porcie 0) |

## 2. Zawieszenie

- Klient wisi po `continue`: program czeka na wejście. Uruchom serwer z `< /dev/null`.
- Klient nie wraca: brak `timeout`. Zawsze `timeout 60 gdb -batch …`.
- Serwer po sesji zostaje: tryb `--multi`. Zatrzymaj go po numerze procesu, który uruchomiłeś.

## 3. Stos bez symboli

Serwer nie zna symboli — czyta je klient z pliku podanego w `gdb ./prog`. Jeśli stos ma same
adresy, sprawdź, czy: binarka zbudowana z `-g`, ścieżka do pliku po stronie klienta poprawna
(`info sharedlibrary`, `info source`), nie użyto `strip`.

## 4. Binarka inna niż uruchomiona

Numery wierszy się nie zgadzają albo zmienne mają dziwne wartości, gdy klient ma inną wersję pliku
niż serwer. Porównaj sumy kontrolne po obu stronach (`sha256sum`) i skopiuj dokładnie ten plik, który
działa na serwerze, razem z jego symbolami.

## 5. Sprzątanie

Po sesji sprawdź, czy nie zostały procesy, które uruchomiłeś: `jobs`, `kill` po numerze zapisanym
w zmiennej. Pliki dzienników i binarki próbne usuń przez `rm` z `$TMPDIR`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdbserver` · danaco-id-0709 · plik `references/connection-diagnosis.md`
