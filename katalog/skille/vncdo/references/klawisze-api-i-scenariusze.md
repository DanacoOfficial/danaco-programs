---
skill: vncdo
danaco-id: danaco-id-0362
program: vncdo
plik: references/klawisze-api-i-scenariusze.md
temat: "Nazwy klawiszy, pliki poleceń, API Pythona vncdotool i typowe scenariusze automatyzacji przez VNC"
---

# vncdo: klawisze, pliki poleceń, API Pythona i scenariusze

Kiedy czytać ten plik: gdy potrzebujesz nazwy klawisza lub skrótu, piszesz dłuższą sekwencję w pliku
poleceń, sterujesz VNC z programu w Pythonie albo układasz scenariusz z czekaniem na stan ekranu.

## Nazwy klawiszy (vncdotool 1.4.2, 77 nazw)

Skrót łączysz myślnikiem: `ctrl-c`, `ctrl-shift-t`, `alt-f4`. Sam znak minusa ma nazwę `minus`
(`ctrl-minus`), bo `-` rozdziela klawisze. Litery i cyfry podajesz wprost (`key a`).

| Grupa | Nazwy |
|---|---|
| modyfikatory | `ctrl`, `lctrl`, `rctrl`, `shift`, `lshift`, `rshift`, `alt`, `lalt`, `ralt`, `super`, `lsuper`, `rsuper`, `meta`, `hyper` |
| edycja | `enter`, `return`, `tab`, `bsp`, `del`, `delete`, `ins`, `esc`, `space`, `spacebar` |
| nawigacja | `up`, `down`, `left`, `right`, `home`, `end`, `pgup`, `pgdn` |
| funkcyjne | `f1`–`f20` |
| klawiatura numeryczna | `kp0`–`kp9`, `kpenter`, `numlk` |
| znaki | `minus`, `slash`, `fslash`, `bslash` |
| inne | `caplk`, `scrlk`, `pause`, `sysrq` |

Polskie litery nie mają nazw i `type` ich nie wyśle (`Łódź` dochodzi jako `d`). Na ekranie X tego
serwera tekst z polskimi znakami wpisuje `xdotool type`; przez VNC do obcej maszyny wpisuj tekst ASCII
albo wklej go mechanizmem tej maszyny.

## Plik poleceń

Każdy wiersz to polecenie z argumentami rozdzielonymi spacją; tekst ze spacjami bierz w cudzysłów
(`type "Anna Nowak"`), bez cudzysłowu słowo po spacji jest brane za kolejne polecenie (`unknown cmd`).
Plik podajesz zamiast poleceń (`vncdo … kroki.vdo`), `-` czyta stdin. Dla stabilności przeplataj kroki
`pause` albo `expect`/`rexpect` — VNC nie czeka, aż aplikacja odrysuje okno.

## API Pythona

Biblioteka jest w środowisku `/danaco-nexus/danaco-programs/web/python-automatyzacja/srodowisko`
(program `python-automatyzacja`). Sprawdzone 10.10.2026 na Xvfb 640×480:

```python
from vncdotool import api
klient = api.connect("127.0.0.1::PORT", password=open("vnc.haslo").read().strip())
klient.mouseMove(10, 10)
klient.captureScreen("ekran.png")
klient.keyPress("ctrl-minus")
print(klient.screen.size)      # (640, 480)
klient.disconnect()
api.shutdown()                 # bez tego proces nie kończy pracy (wątek reaktora Twisted)
```

API przydaje się, gdy decyzja zależy od treści ekranu (odczyt pikseli z `klient.screen`, porównanie
z wzorcem, pętla z warunkiem), czego sekwencja poleceń wiersza nie wyrazi.

## Scenariusze

| Zadanie | Sposób |
|---|---|
| zrzut aplikacji okienkowej do raportu | `ekran.sh`, aplikacja na `$DISPLAY`, `vnc.sh start`, `vncdo … pause 1 capture` |
| formularz w aplikacji | `move` nad pole, `type`, `key tab` do następnego pola, `key enter`; wynik sprawdź w aplikacji, nie po kodzie |
| test regresji wyglądu | wzorzec `capture --nocursor` z tej samej rozdzielczości, potem `-t N expect wzorzec FUZZ`; kod 40 = ekran inny |
| konsola maszyny wirtualnej przez VNC | adres i hasło z narzędzia maszyny; tekst ASCII; `-t` na całość |
| pokaz klientowi | x11vnc z `-viewonly` dla klienta, vncdo tylko do zrzutów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vncdo` · danaco-id-0362 · plik `references/klawisze-api-i-scenariusze.md`
