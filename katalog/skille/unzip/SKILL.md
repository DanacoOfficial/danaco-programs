---
name: unzip
description: "Rozpakowuje archiwa ZIP (Info-ZIP UnZip 6.00): -d katalog docelowy, -o nadpisuje, -n nigdy nie nadpisuje, -q cicho, -l lista, -t test integralności, -p treść na wyjście, -O CP852 poprawne polskie nazwy z archiwów Windows, wybór plików wzorcem. Używaj przy rozpakowaniu ZIP od klienta albo pobranego wydania, obejrzeniu zawartości przed rozpakowaniem, sprawdzeniu, czy ZIP jest cały, i naprawie „krzaków” w nazwach. ZIP szyfrowany AES, 7z i RAR rozpakowuje 7z, stare i rzadkie formaty unar, tworzenie ZIP zip albo 7z."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0357
  program: unzip
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "6.00"
---

# unzip

`unzip` (Info-ZIP UnZip 6.00, Debian) rozpakowuje ZIP. Pokrewne: `zipinfo` (szczegóły archiwum),
`zip` (tworzenie).

## Kiedy użyć, a kiedy innego programu

- Zwykły ZIP (także ZipCrypto z hasłem `-P`): `unzip`.
- ZIP szyfrowany AES (`unsupported compression or encoding`), 7z: `7z x`.
- RAR, LZH, ARJ, StuffIt, ZIP z nietypowym kodowaniem: `unar`.
- Tworzenie archiwum: `zip -r` albo `7z a -tzip`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-d KATALOG` | katalog docelowy |
| `-o` / `-n` | zawsze nadpisuj / nigdy nie nadpisuj (bez nich pyta) |
| `-q` | cicho |
| `-l`, `zipinfo -t` | lista; liczba plików i rozmiar po rozpakowaniu |
| `-t` (`-tq`) | test integralności (CRC) |
| `-p ARCH PLIK` | treść pliku na standardowe wyjście |
| `-O CP852` | strona kodowa nazw z archiwów Windows bez flagi UTF-8 |
| `ARCH 'kat/*'` | rozpakuj tylko pasujące pliki |

## Pułapki

- **Bez `-o`/`-n` pyta o nadpisanie** — w skrypcie bez terminala traktuje to jak „None” i pomija pliki
  bez błędu. Rozpakowuj do pustego katalogu z `mktemp -d`.
- **Polskie nazwy z Windows** (spakowane Eksploratorem, strona CP852) wychodzą jako krzaki — `-O CP852`.
  Archiwa z macOS i Linuksa mają UTF-8.
- **Ścieżki `../`**: unzip 6.00 obcina je (`../ucieczka.txt` ląduje jako `ucieczka.txt` w katalogu
  docelowym), ale zawsze obejrzyj listę przed rozpakowaniem archiwum z nieznanego źródła.
- **Bomba kompresyjna:** porównaj rozmiar po rozpakowaniu (`zipinfo -t`) z wolnym miejscem.
- AES nieobsługiwany: `1 file skipped because of unsupported compression or encoding` — użyj `7z`.

## Przepisy

### Lista, test i rozpakowanie do pustego katalogu

```bash przepis
mkdir src && echo a > src/a.txt && echo b > src/b.txt
zip -qrD paczka.zip src
unzip -l paczka.zip | tail -1
unzip -tq paczka.zip
d=$(mktemp -d -p .) && unzip -q paczka.zip -d "$d" && ls "$d/src" | paste -sd' '
# oczekiwane: 2 files
# oczekiwane: No errors detected
# oczekiwane: a.txt b.txt
```

### Polskie nazwy z archiwum Windows

```bash przepis
mkdir win && (cd win && python3 -c "open('Zażółć gęślą.txt'.encode('cp852'),'wb').write(b'x')" && LC_ALL=C zip -q ../win.zip *)
mkdir cel && unzip -q -O CP852 win.zip -d cel
ls cel
# oczekiwane: Zażółć gęślą.txt
```

### Nadpisywanie w skrypcie i wybrane pliki

```bash przepis
mkdir -p kat && echo 1 > kat/x.txt && echo 2 > y.txt && zip -q z.zip kat/x.txt y.txt
unzip -q z.zip 'kat/*' -d wynik && ls wynik
echo stary > wynik/kat/x.txt
unzip -o -q z.zip -d wynik && cat wynik/kat/x.txt
# oczekiwane: kat
# oczekiwane: 1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unzip` · danaco-id-0357 · plik `SKILL.md`
