---
skill: fastboot
danaco-id: danaco-id-0938
program: fastboot
plik: references/zmienne-i-sloty.md
temat: "Odczyt zmiennych bootloadera, sloty A/B, partycje logiczne i fastbootd, stan blokady"
---
# Zmienne i sloty

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba opisać urządzenie w bootloaderze albo ustalić, który slot i jakie partycje
są aktywne, zanim cokolwiek zostanie zmienione. Wszystkie polecenia poniżej tylko czytają.

## Zmienne

```bash
timeout 15 fastboot -s SERIAL getvar all 2>&1          # wszystkie zmienne (wynik na stderr)
timeout 15 fastboot -s SERIAL getvar product            # nazwa modelu
```

Zmienne `getvar` zapisują wynik na stderr, więc `2>&1` jest konieczne przy przekierowaniach.

| Zmienna | Znaczenie |
|---|---|
| `product` | kod urządzenia; obraz musi być zbudowany dla tego produktu |
| `serialno` | numer seryjny |
| `version-bootloader` | wersja bootloadera |
| `unlocked` | `yes` lub `no`: czy bootloader jest odblokowany |
| `secure` | czy urządzenie wymusza podpisy |
| `current-slot`, `slot-count` | slot aktywny i liczba slotów (A/B) |
| `slot-successful:a`, `slot-unbootable:a` | stan slotu |
| `max-download-size` | największy plik jednorazowego pobrania |
| `is-userspace` | `yes` w fastbootd, `no` w bootloaderze |
| `partition-type:NAZWA`, `partition-size:NAZWA` | typ i rozmiar partycji |
| `battery-voltage`, `battery-soc-ok` | zasilanie; niskie ładowanie przerywa wgrywanie |

## Sloty A/B

Urządzenia A/B mają dwie kopie systemu. `--slot a`, `--slot b`, `--slot other` (nieaktywny) lub `--slot all`
wybierają cel, a `set_active a` przełącza slot startowy. Wgrywanie do nieaktywnego slotu zostawia działający
system jako kopię awaryjną; po pomyślnym wgraniu przełącz slot i zrestartuj.

## Bootloader i fastbootd

Bootloader obsługuje partycje fizyczne (`boot`, `vendor_boot`, `vbmeta`, `userdata`). Partycje logiczne
(`system`, `vendor`, `product`) leżą w partycji `super` i wymagają fastbootd: `fastboot reboot fastboot`.
`getvar is-userspace` pokazuje, w którym trybie jesteś. `fastboot reboot bootloader` wraca do bootloadera.

## Blokada

`getvar unlocked` odpowiada na pytanie o stan. `flashing get_unlock_ability` zwraca 1, gdy w opcjach
programisty włączono „Odblokowanie OEM”. Odblokowanie (`flashing unlock`) wymaga potwierdzenia na ekranie i
wymazuje dane. Producenci z blokadą operatora (część telefonów sieciowych) nie pozwalają odblokować wcale.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastboot` · danaco-id-0938 · plik `references/zmienne-i-sloty.md`
