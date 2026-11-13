---
skill: wine
danaco-id: danaco-id-0916
program: wine
plik: references/instalatory-pod-wine.md
temat: "Cicha instalacja i deinstalacja NSIS i MSI pod Wine, prefiks testowy, porządki"
---

# Instalatory pod Wine

## Kiedy czytać ten plik

Sięgnij tu, gdy trzeba sprawdzić, czy instalator `.exe` (NSIS) albo `.msi` instaluje i usuwa pliki,
zanim trafi do klienta — bez maszyny Windows.

## Czysty prefiks na test

```bash
export WINEPREFIX="$TMPDIR/prefiks-test" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
timeout 300 env -u DISPLAY wineboot --init     # ok. 45 s
```

Test w czystym prefiksie nie zostawia śladów w prefiksie konta. Po pracy: `wineserver -k`
i `rm -r "$TMPDIR/prefiks-test"`.

## NSIS

```bash
timeout 300 env -u DISPLAY wine faktury-setup.exe /S               # 54 s w próbie z 10.10.2026
ls "$WINEPREFIX/drive_c/Program Files/Faktury"                      # pliki programu i uninstall.exe
timeout 120 env -u DISPLAY wine 'C:\Program Files\Faktury\stat.exe'
timeout 300 env -u DISPLAY wine 'C:\Program Files\Faktury\uninstall.exe' /S
wineserver -w                                                        # czeka na zakończenie procesów
```

`/S` — tryb cichy (wymaga, by skrypt NSIS go nie blokował), `/D=C:\Ścieżka` — katalog docelowy
(ostatni argument, bez cudzysłowów). Deinstalator NSIS kopiuje się do katalogu tymczasowego i działa
asynchronicznie, więc pliki znikają dopiero po zakończeniu jego procesu — sprawdzaj po
`wineserver -w`. W próbie z 10.10.2026 wywołanie z `_?=C:\Program Files\Faktury` (praca w miejscu)
zakończyło się kodem 0, ale pliki zostały — wynik deinstalacji pod Wine traktuj jako wskazówkę.

## MSI

```bash
timeout 300 env -u DISPLAY wine msiexec /i produkt.msi /qn /l*v instalacja.log
timeout 300 env -u DISPLAY wine msiexec /x produkt.msi /qn
```

`/qn` — bez interfejsu, `/l*v` — pełny dziennik (szukaj `Return value 3` przy błędzie akcji).
Zawartość MSI bez instalowania sprawdzisz szybciej: `msiextract -C katalog produkt.msi`.

## Porządki w prefiksie konta

Instalacje próbne we wspólnym prefiksie (`/danaco-nexus/danaco-cache/accounts/<konto>/wine`) zostawiają
katalogi w `drive_c/Program Files` i wpisy rejestru. Usuń je po teście (`rm -r` katalogu programu,
deinstalator dla wpisów) albo pracuj w prefiksie testowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wine` · danaco-id-0916 · plik `references/instalatory-pod-wine.md`
