---
skill: wmctrl
danaco-id: danaco-id-0366
program: wmctrl
plik: references/diagnostyka.md
temat: "Diagnoza: działanie bez skutku, kody wyjścia, właściwości EWMH w xprop, ramki okien, awaria listy"
---

# wmctrl: diagnoza

Kiedy czytać ten plik: gdy polecenie wmctrl skończyło się kodem 0, a okno się nie zmieniło, gdy
kod jest 1 albo 139, albo gdy pozycja okna po `-e` nie zgadza się z oczekiwaną.

## Kody wyjścia

| Kod | Znaczenie | Co zrobić |
|---|---|---|
| 0 | prośba wysłana do menedżera | skutek sprawdź (`-l -G`, `xprop`, zrzut) — menedżer mógł ją zignorować |
| 1 | brak menedżera, brak okna o tym tytule, błędny argument | `wmctrl -m`; tytuł z `lista-okien.sh` |
| 139 | naruszenie ochrony pamięci przy `-l`/`-L` | okna bez `WM_CLIENT_MACHINE`; `scripts/lista-okien.sh` |

Komunikat `Cannot find a window with the specified title` (kod 1) zwykle znaczy, że okno jeszcze
nie powstało: poczekaj na nie `xdotool search --sync --name …` przed wmctrl.

## Właściwości EWMH do sprawdzenia

```bash
xprop -root _NET_SUPPORTING_WM_CHECK _NET_CLIENT_LIST _NET_CURRENT_DESKTOP _NET_NUMBER_OF_DESKTOPS
xprop -id 0x0060001a WM_CLASS WM_CLIENT_MACHINE _NET_WM_DESKTOP _NET_WM_STATE _NET_FRAME_EXTENTS
```

- `_NET_SUPPORTING_WM_CHECK` brak → menedżer nie działa (wmctrl odpowie kodem 1).
- `_NET_CLIENT_LIST` — okna, które menedżer zarządza; okno spoza listy (np. menu, dymek) nie
  podlega wmctrl.
- `WM_CLIENT_MACHINE: not found` — takie okno, gdy jest jedynym, wywraca `wmctrl -l`.
- `_NET_FRAME_EXTENTS` — szerokość ramki: lewa, prawa, góra, dół. Openbox na tym serwerze dodał
  przesunięcie 2 px w poziomie i 44 px w pionie między `-e` a obszarem klienta z `-G`.

## Okno nie reaguje

1. `wmctrl -m` — czy menedżer działa (`Name: Openbox`).
2. Czy tytuł trafia w dobre okno: `-F` albo `-i`; tytuły zmieniają się w trakcie (np. nazwa pliku).
3. Aplikacja ustawia własny rozmiar minimalny lub stały — `-e` z mniejszym rozmiarem zostanie
   przycięty przez menedżera.
4. `-c` bez skutku — aplikacja zapytała o zapis (okno dialogowe) albo ignoruje `WM_DELETE_WINDOW`;
   zrób zrzut i obsłuż okno dialogowe przez `xdotool`, a w ostateczności zakończ proces po PID.
5. Zmiany pulpitów i widoku (`-n`, `-g`, `-o`) menedżer może zignorować bez komunikatu.

## Sprzątanie

Openbox i aplikacje zatrzymuj po PID (`menedzer_stop`, `kill $APP`); na tym koncie działają ekrany
innych agentów, więc nigdy `pkill openbox` ani `pkill Xvfb`. `ekran_stop` zamyka Xvfb, a razem
z nim połączenia wszystkich programów na tym ekranie (komunikat `X connection … broken` jest wtedy
oczekiwany).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wmctrl` · danaco-id-0366 · plik `references/diagnostyka.md`
