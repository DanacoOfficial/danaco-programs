---
skill: zynaddsubfx
danaco-id: danaco-id-0536
program: zynaddsubfx
plik: references/koncepcja-i-ocena-brzmienia.md
temat: "Dobór brzmienia z banków do funkcji dźwięku: powiadomienie, pad, melodia; przycięcie wybrzmienia i ocena miarami"
---

# Koncepcja i ocena brzmienia

## Kiedy czytać ten plik

Sięgnij po ten plik, zanim wybierzesz brzmienie z 1318 gotowych: pokazuje, jak z funkcji dźwięku dojść do banku i
nut oraz jak ocenić render miarami, skoro nie da się go odsłuchać.

## Koncepcja przed renderem

1. **Funkcja:** powiadomienie (krótki, wysoki, czysty), pad pod lektora (długi, cichy, bez ataku), akcent logo (dwa-trzy
   tony, wyraźna barwa), melodia (czytelna linia).
2. **Bank wynika z funkcji:** `Plucked` i `Rhodes` na powiadomienia i akcenty, `Pads` i `Strings` na tło, `Bass` na
   linię basową, `Organ` i `Brass` na akcent z charakterem. Przejrzyj bank skryptem `przeglad-banku.py`, wybierz trzy brzmienia
   o różnym charakterze, wyrenderuj ten sam motyw na każdym i porównaj miarami.
3. **Motyw krótki i czytelny:** dwa-trzy tony, interwał kwarty lub kwinty w górę dla pozytywnego komunikatu.
4. **Test na jednej nucie** przed zestawem instrumentów.

Banały do ominięcia: pierwsze brzmienie z listy, akord wszystkimi dźwiękami naraz bez ruchu melodii, pad o głośności
wyższej niż lektor.

## Przycięcie wybrzmienia

Renderer dodaje ogon po ostatniej nucie. Zmierzone: `Plucked 1`, nuty 79 i 84 przez 0,4 s dały plik 2,36 s, z czego 1,45 s to cisza
na końcu; pad `Sine Pad`, akord C-dur 2 s, dał plik 3,9 s z ciszą 1,4 s. Dźwięk interfejsu przytnij i zakończ obwiednią:

```bash
sox ping.wav ping-p.wav trim 0 0.9 fade 0.005 0.9 0.15
```

Opcja `--wybrzmienie` skryptu `renderuj.py` skraca ogon już w renderze.

## Ocena

`bash $SKILL_DIR/scripts/ocena-dzwieku.sh render.wav efekt` (albo `muzyka`) mierzy szczyt, RMS, przesterowanie, DC i ciszę.
Zmierzone: pad C-dur (`Sine Pad`) — szczyt −5,2 dBFS, RMS −19,1 dBFS, bez uwag; pluck 79 i 84 — szczyt −10,9 dBFS, RMS
−32,4 dBFS (średnia obniżona długą ciszą). Dla powiadomienia przytnij ogon, zanim ocenisz RMS, bo cisza zaniża średnią.

Widmo: `sox render.wav -n spectrogram -x 600 -y 200 -o widmo.png` i obejrzyj; dla padu pasma harmoniczne mają być równe w czasie,
dla pluck energia ma zanikać od ataku.

## Poprawki

| Uwaga | Poprawka |
|---|---|
| szczyt powyżej −1 dBFS | `--glosnosc` niżej albo `sox gain -n -3` po renderze |
| zbyt cichy | `--glosnosc` wyżej, normalizacja `sox norm -3` po przycięciu |
| długa cisza na końcu | `trim` i krótki `fade` |
| brzmienie nie gra | część 1–15 wymaga `Penabled` (opcja `--czesc`), patrz SKILL |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zynaddsubfx` · danaco-id-0536 · plik `references/koncepcja-i-ocena-brzmienia.md`
