---
skill: scrcpy
danaco-id: danaco-id-0945
program: scrcpy
plik: references/polaczenie-i-diagnoza.md
temat: "Połączenie z telefonem przez USB i sieć, autoryzacja adb, wiele urządzeń i diagnoza błędów scrcpy"
---
# Połączenie i diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy scrcpy nie widzi telefonu, gdy urządzeń jest kilka albo gdy telefon klienta jest zdalny
i trzeba połączyć się przez sieć.

## Warunki na telefonie

1. Włączone opcje programisty i debugowanie USB.
2. Przy pierwszym połączeniu zaakceptowany klucz komputera („Zezwolić na debugowanie USB?”).
3. Telefon odblokowany, tryb USB inny niż „tylko ładowanie” na części urządzeń.

## Kolejność diagnozy

```bash
adb devices -l        # wiersz z numerem seryjnym i stanem "device"
```

| Stan w `adb devices` | Znaczenie |
|---|---|
| `device` | gotowe |
| `unauthorized` | telefon nie zaakceptował klucza; zaakceptuj okno na ekranie |
| `offline` | restart: `adb kill-server`, przepięcie kabla |
| brak wiersza | kabel, port USB, debugowanie wyłączone, brak uprawnień USB (reguły udev) |

Dopiero przy stanie `device` uruchamiaj scrcpy. Błąd `Could not find any ADB device` oznacza pustą listę.

## Wiele urządzeń

`-s SERIAL` wybiera po numerze seryjnym, `-d` jedyne urządzenie USB, `-e` jedyne urządzenie sieciowe.
Bez wyboru scrcpy odmawia, gdy urządzeń jest kilka.

## Połączenie przez sieć

```bash
adb tcpip 5555                # telefon podłączony kablem przełącza się na tryb sieciowy
adb connect 192.0.2.10:5555   # adres telefonu w tej samej sieci
scrcpy --no-window --record ekran.mp4 --time-limit 30 -s 192.0.2.10:5555
```

`scrcpy --tcpip=ADRES[:PORT]` wykonuje przełączenie i połączenie samodzielnie. Android 11 i nowszy
ma także sparowanie bezprzewodowe (`adb pair ADRES:PORT`). Sieć serwera musi mieć trasę do telefonu.

## Sprzątanie

Scrcpy może uruchomić demon `adb` (`daemon started successfully`). Gdy skończysz, a żadne inne zadanie nie
używa `adb`, zatrzymaj go `adb kill-server`. Po nagraniu wyłącz też debugowanie sieciowe na telefonie, jeśli
włączałeś je na czas pracy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scrcpy` · danaco-id-0945 · plik `references/polaczenie-i-diagnoza.md`
