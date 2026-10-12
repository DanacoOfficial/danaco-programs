---
skill: scsynth
danaco-id: danaco-id-0531
program: scsynth
plik: references/ugeny-spoza-biblioteki.md
temat: "Generatory SuperCollider spoza scsyndef.py: sprawdzone kolejności wejść, pomiary głośności, błędy cichego niepowodzenia i skrypt próby"
---

# Generatory spoza biblioteki scsyndef

## Kiedy czytać ten plik

Czytaj go, gdy dźwięk wymaga generatora, którego nie ma w tabeli API (`UGen("Nazwa", AR, [wejścia])`), gdy
efekt wychodzi cichy albo nieoczekiwanie głośny i podejrzewasz zły zestaw wejść albo gdy chcesz sprawdzić nowy
generator, zanim wbudujesz go w partyturę. Zapisy sprawdzono na serwerze (scsynth 3.13.0, tryb NRT, 48 kHz).

## Próba jednym poleceniem

`python3 -I "$SKILL_DIR/scripts/probuj-ugen.py" NAZWA ar|kr WEJŚCIE ...` buduje definicję z jednym generatorem,
renderuje sekundę do `probka.wav` i wypisuje RMS. Wejściem może być liczba, `SZUM` (biały szum) albo `IMPULS4`
(cztery impulsy na sekundę). Kod wyjścia: 0 dźwięk słyszalny, 3 cisza (w tym generator nieistniejący we wtyczkach),
2 brak pliku wynikowego. Wynik mnożony jest przez 0,3.

## Sprawdzone wywołania

Wejścia w kolejności z dokumentacji klasy SuperCollider, bez `mul` i `add`. Źródło szumowe zmienia RMS o kilka
procent między przebiegami (`BPF` dał 0,0245 i 0,0237), więc porównuj rząd wielkości.

| Generator | Wejścia | Polecenie próby | RMS |
|---|---|---|---|
| `BPF` | sygnał, częstotliwość, rq | `BPF ar SZUM 1000 0.3` | 0,0245 |
| `Resonz` | sygnał, częstotliwość, rq | `Resonz ar SZUM 800 0.3` | 0,0212 |
| `Ringz` | sygnał, częstotliwość, czas wybrzmienia | `Ringz ar IMPULS4 600 0.4` | 0,0964 |
| `Decay` | sygnał, czas zaniku | `Decay ar IMPULS4 0.2` | 0,0960 |
| `Dust` | gęstość (na sekundę) | `Dust ar 20` | 0,0034 |
| `LFNoise1` | częstotliwość | `LFNoise1 kr 5` | 0,3004 |
| `Blip` | częstotliwość, liczba harmonicznych | `Blip ar 220 8` | 0,0750 |
| `LFSaw` | częstotliwość, faza | `LFSaw ar 110 0` | 0,1731 |
| `Formant` | częstotliwość podstawowa, formantu, szerokość | `Formant ar 120 800 100` | 0,2596 |

`LFNoise1` pracuje jako sygnał sterujący (`kr`), więc jego RMS dotyczy wartości przebiegu, a nie dźwięku; użyj
go do modulacji parametrów (częstotliwość filtra, panorama), nie jako źródła.

## Ciche błędy

| Wywołanie | Zachowanie |
|---|---|
| `NieIstnieje ar 1` | scsynth kończy się bez błędu i zapisuje ciszę (RMS 0,0000, kod próby 3) |
| `BPF ar SZUM 1000` (brak wejścia rq) | brak komunikatu; RMS 0,8741, czyli głośny, błędny dźwięk |

Zgłoś każdy nowy generator próbą: cisza oznacza złą nazwę albo rodzaj, a nienaturalnie wysoki RMS niepełną
listę wejść. Liczbę wejść sprawdź w dokumentacji klasy przed wpisaniem do partytury.

## Wejście do partytury

Po próbie przenieś wywołanie do definicji:

```python
with SynthDef("pasmo", freq=1000.0) as sd:
    x = UGen("BPF", AR, [WhiteNoise(), sd.freq, 0.3])
    Out(0, x * 0.3, x * 0.3)
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scsynth` · danaco-id-0531 · plik `references/ugeny-spoza-biblioteki.md`
