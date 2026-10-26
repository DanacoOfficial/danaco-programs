---
skill: zynaddsubfx
danaco-id: danaco-id-0536
program: zynaddsubfx
plik: references/efekty-i-wysylki.md
temat: "Efekty wbudowane ZynAddSubFX przez OSC: efekt instrumentu, efekt systemowy z wysyłką, sprawdzenie ogona miarą"
---

# Efekty wbudowane ZynAddSubFX przez OSC

## Kiedy czytać ten plik

Czytaj go, gdy brzmienie z banku jest suche i ma dostać pogłos, echo, chorus lub zniekształcenie jeszcze w
syntezatorze, zanim plik trafi do `sox`. Opisane polecenia sprawdzono na ZynAddSubFX 3.0.6 na serwerze:
render tej samej nuty (brzmienie `Plucked/0001-Plucked 1.xiz`, nuta 72, 0,3 s) z efektem i bez niego, ogon mierzony
`sox … trim 1.5 stat`. Zrzut `-d` z `osc-i-parametry.md` nie zawiera ścieżek efektów, więc poniższe ścieżki
pochodzą z prób, nie z dokumentacji.

## Dwa miejsca na efekt

| Miejsce | Ścieżka OSC | Działanie |
|---|---|---|
| efekt instrumentu (3 na część) | `/part0/partefx0/efftype` (0–2 dla `partefx0`…`partefx2`) | przetwarza tylko tę część; działa od razu po ustawieniu typu |
| efekt systemowy (4 na syntezator) | `/sysefx0/efftype` (0–3 dla `sysefx0`…`sysefx3`) | wspólny dla części, ale słyszalny dopiero po ustawieniu wysyłki |

Wysyłka z części do efektu systemowego to `/Psysefxvol0/part0` (numer efektu, potem numer części), wartość całkowita
0–127. Samo `/sysefx0/efftype` bez wysyłki nie zmienia dźwięku: ogon w próbie miał RMS 0,000. Typ `0` wyłącza efekt;
typy 1–8 są przyjmowane (w zapisanym zestawie `.xmz` pole `type` przyjmuje wartości 1–8). Rodzaj sprawdzony słuchem
i miarą: `1` to pogłos, `2` to echo; pozostałe typy przed użyciem wypróbuj tą samą metodą.
`/sysefx0/preset` (albo `/part0/partefx0/preset`) wybiera ustawienie fabryczne danego typu i zmienia wynik.

## Wyniki prób

| Wariant | RMS ogona od 1,5 s |
|---|---|
| bez efektu | 0,000000 |
| pogłos instrumentu: `/part0/partefx0/efftype` = 1 | 0,002159 |
| pogłos systemowy: `/sysefx0/efftype` = 1 i `/Psysefxvol0/part0` = 127 | 0,021163 |
| pogłos systemowy z `/sysefx0/preset` = 4 | 0,015806 |
| echo systemowe (typ 2), okno 0,6–1,2 s | 0,172617 |

Efekt wydłuża plik, więc przy `renderuj.py` ustaw `--wybrzmienie` na co najmniej 2 s, a potem przytnij ogon
(`obrobka-wyniku.md`).

## Użycie z renderuj.py

Opcja `--osc ŚCIEŻKA=WARTOŚĆ` (powtarzalna) wysyła polecenie po wczytaniu brzmienia i przed nagraniem. Wartość bez
kropki to liczba całkowita, z kropką zmiennoprzecinkowa, `True`/`False` logiczna, reszta tekst:

```
renderuj.py --xiz "…/Plucked/0001-Plucked 1.xiz" --nuty 72 --czas 0.3 --wybrzmienie 2 \
  --osc /sysefx0/efftype=1 --osc /Psysefxvol0/part0=127 --wyjscie pogl.wav
```

## Pułapki

- Typ efektu to liczba całkowita; `1.0` zostałoby zignorowane jak każdy parametr typu `i` podany jako `f`.
- Efekty systemowe i instrumentu trafiają do zapisanego zestawu: `/save_xmz` zapisuje sekcje
  `INSTRUMENT_EFFECTS` i `SYSTEM_EFFECTS` (sprawdzone w pliku po `zcat`); wczytanie zestawu z efektem przez `-l` nie było
  sprawdzane.
- Pogłos z syntezatora nie zastępuje pogłosu końcowego z `sox reverb`: nadaje się do charakteru brzmienia, nie do
  dopasowania do pomieszczenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zynaddsubfx` · danaco-id-0536 · plik `references/efekty-i-wysylki.md`
