---
skill: fastboot
danaco-id: danaco-id-0938
program: fastboot
plik: references/wgrywanie-i-odzyskiwanie.md
temat: "Kolejność wgrywania obrazu, update i flashall, odblokowanie bootloadera i odzyskiwanie po błędzie"
---
# Wgrywanie i odzyskiwanie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy właściciel urządzenia testowego polecił wgrać obraz partycji lub cały system. Opis
pochodzi z `fastboot --help`; nie wykonano go na sprzęcie, więc przed każdym krokiem potwierdź urządzenie i obraz.

## Zasady przed zmianą

1. Telefon to urządzenie testowe wskazane przez właściciela, z naładowaną baterią (`battery-soc-ok: yes`).
2. Zapisano `getvar all` i stan blokady.
3. Obraz pochodzi z zaufanego źródła i ma zgodny `product`; sprawdź sumę kontrolną (`sha256sum`) z podaną przez dostawcę.
4. Wiadomo, że dane użytkownika zostaną utracone (odblokowanie, `-w`, `erase`, `format`).

## Pojedyncza partycja

```bash
timeout 15 fastboot -s SERIAL getvar product
fastboot -s SERIAL flash --slot other boot boot.img
fastboot -s SERIAL set_active other
fastboot -s SERIAL reboot
```

Wgranie do `boot` jest zwykle odwracalne ponownym wgraniem. `vbmeta` z `--disable-verity --disable-verification`
osłabia weryfikację rozruchu; stosuj tylko świadomie, na urządzeniu testowym.

## Cały system

| Polecenie | Zastosowanie |
|---|---|
| `fastboot update paczka.zip` | wgranie wszystkich partycji z paczki fabrycznej |
| `fastboot flashall` | wgranie obrazów z katalogu `$ANDROID_PRODUCT_OUT` (po budowie AOSP) |
| `--skip-reboot` | bez restartu po wgraniu |
| `--skip-secondary` | pomija drugi slot w `flashall` i `update` |
| `-w` | wymazuje dane użytkownika razem z wgraniem |

Duże obrazy wgrywaj ze `-S 256M`, jeśli `max-download-size` jest mały.

## Odblokowanie bootloadera

1. Opcje programisty: włączone „Odblokowanie OEM”; `flashing get_unlock_ability` zwraca 1.
2. `fastboot flashing unlock` — telefon prosi o potwierdzenie klawiszami; dane są wymazywane.
3. Po odblokowaniu pierwszy start trwa dłużej. Ponowna blokada (`flashing lock`) także wymazuje dane i wymaga oryginalnych, podpisanych obrazów.

## Odzyskiwanie

| Sytuacja | Działanie |
|---|---|
| telefon nie startuje po wgraniu | wejdź w bootloader (kombinacja klawiszy modelu), `fastboot getvar all`, wgraj poprzedni obraz lub `set_active` na drugi slot |
| `FAILED (remote: 'Flashing is not allowed in Lock State')` | bootloader zablokowany; zmiana wymaga odblokowania |
| `FAILED (remote: 'Partition not found')` | partycja logiczna w fastbootd lub zła nazwa; `reboot fastboot` |
| przerwane wgrywanie | ponów to samo polecenie z tym samym plikiem; nie restartuj telefonu w trakcie |
| urządzenie niewidoczne | kabel, port, reguły udev, `lsusb`; `fastboot devices -l` pokazuje ścieżkę USB |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastboot` · danaco-id-0938 · plik `references/wgrywanie-i-odzyskiwanie.md`
