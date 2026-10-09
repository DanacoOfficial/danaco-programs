---
name: airwindows
description: "airwindows: 524 efekty Airwindows Consolidated (taśma, konsola, saturacja, kompresja, de-esser, pogłos, dither) na plikach audio bez okna – polecenia lista, parametry i zastosuj (łańcuch efektów -e „Efekt:param=wartość”). Sięgaj po airwindows przy „ciepło taśmy lub pogłos na lektorze”, „obróbka muzyki do reklamy”, „dobierz efekt do brzmienia”. Wynik zawsze 16 bit (przester), pogłos jest ucinany na długości wejścia, domyślny pogłos Galactic ma 100% wet, parametry w skali 0–1. Kompresor lub limiter na lektorze to lv2apply, normalizacja do LUFS to ffmpeg-normalize, łańcuch VST3 w kodzie to python-dzwiek (pedalboard)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program airwindows (Airwindows Consolidated): kod efektów MIT, wtyczka na JUCE GPL-3.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dzwiek, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0481
  program: airwindows
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "2026-09-19 b6eef0a"
---

# airwindows — barwa dźwięku na plikach audio

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Polecenia i opcje
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `airwindows` nakłada efekty z zestawu Airwindows Consolidated na pliki audio, bez okna graficznego.
Zestaw liczy 524 efekty: pogłos, taśma, konsola, saturacja, kompresja, de-esser, dither.
To narzędzie ostatniego etapu obróbki gotowego pliku: nadaje charakter, a głośność dostawy ustawia się potem normalizacją.

### Kiedy użyć `airwindows`

- ciepło taśmy lub pogłos na lektorze;
- obróbka muzyki do reklamy;
- dobór efektu do opisu brzmienia klienta („analogowo”, „klej”, „powietrze”);
- obróbka serii plików tym samym łańcuchem efektów.

### Kiedy nie używać

- Kompresor lub limiter na lektorze: `lv2apply` (x42 darc, Calf).
- Normalizacja do LUFS: `ffmpeg-normalize`.
- Własny łańcuch VST3 w kodzie: `python-dzwiek` (pedalboard).
- Syntezatory i łańcuchy wielu wtyczek: `python-dawdreamer`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| kompresor lub limiter na lektorze | `lv2apply` | x42 darc, Calf |
| normalizacja głośności do LUFS | `ffmpeg-normalize` | osobny skill; po efektach |
| własny łańcuch VST3 w kodzie | `python-dzwiek` | pedalboard |
| efekty LV2 na plik | `lv2apply` | |
| wtyczki VST3 renderowane ze skryptu | `python-dawdreamer` | |
| proste operacje na plikach audio | `sox` | docięcie, zapas, dopełnienie ciszą |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/airwindows` |
| Mechanizm | nakładka na `python-dzwiek` z programem `airwindows.py` |
| Wtyczka | `Airwindows Consolidated.vst3` (także `.lv2`, `.clap`) ładowana przez pedalboard |
| Lista efektów | `efekty.tsv` w katalogu programu |
| Wersja | 2026-09-19 b6eef0a |
| Opis w rejestrze | `danaco-id-0481`, dział `dzwiek` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dzwiek`.
- Operacje są lekkie: 5,5 s mowy przez Galactic zajmuje 0,18 s.

## 4. Polecenia i opcje

| Polecenie | Do czego |
|---|---|
| `airwindows lista` | wypisuje efekty: nazwa, kategoria, opis |
| `airwindows lista --kategoria Reverb` | efekty jednej kategorii |
| `airwindows lista --szukaj tape` | efekty według frazy |
| `airwindows parametry EFEKT` | nazwy parametrów efektu (skala 0–1) |
| `airwindows zastosuj WEJŚCIE WYJŚCIE -e EFEKT …` | nakłada łańcuch efektów po kolei |

Efekt z parametrami: `-e "Galactic:bigness=0.5,dry_wet=0.25"`; kilka parametrów rozdziela przecinek.

Dobór efektu i tabela poziomów dB: `references/wybor-efektu-i-parametry.md`.

### Wzorce wywołań

Taśma i pogłos na lektorze:

```
airwindows zastosuj we.wav wy.wav -e ToTape8 -e "Chamber:wetness=0.3"
```

Parametry efektu:

```
airwindows parametry Galactic
```

Efekty szukane po frazie:

```
airwindows lista --szukaj tape
```

Łańcuch z lekkim pogłosem:

```
airwindows zastosuj we.wav wy.wav -e ToTape8 -e "Galactic:bigness=0.5,dry_wet=0.25"
```

## 5. Zasady pracy

- **Najpierw barwa, na końcu głośność.** Efekty zmieniają głośność od −0,6 do +7,3 LU.
- **Zapas na wejściu.** Wynik jest 16-bitowy; `gain -3` przed efektem chroni przed przesterem.
- **Dopełnij ciszą dla pogłosu.** Wynik ma długość wejścia; `pad 0 3` zachowuje ogon.
- **Sprawdź parametry.** `airwindows parametry EFEKT` przed użyciem; wartości w skali 0–1.
- **Zmierz skutek.** Skrypt `scripts/pomiar-efektu.py` pokazuje głośność, widmo i crest.
- **Jeden efekt barwy na lektorze.** Plus ewentualnie de-esser i lekki pogłos (wet 0,1–0,25).
- **Porównuj przy równej głośności.** Inaczej głośniejszy wariant wygrywa zawsze.
- **Dane w katalogu projektu.** Pliki tymczasowe w `$TMPDIR`.

### Zasady wyboru efektu

1. Zacznij od pozycji z oznaczeniem `Recommended` lub `Latest` w `efekty.tsv`.
2. Ustawienia domyślne bywają neutralne (Density, DeBess, Air4: THD 0,003%, zero zmiany) albo skrajne (Galactic 100% wet, IronOxide5 +7 LU).
3. Zawsze sprawdź `airwindows parametry` przed użyciem i zmierz wynik po.
4. Na lektorze stosuj najwyżej jeden efekt barwy oraz ewentualnie de-esser i lekki pogłos (wet 0,1–0,25).
5. Saturacja powyżej około 1% THD jest słyszalna jako brud na głosie.
6. Na muzyce gotowej (master z biblioteki) efekty barwy rzadko pomagają; liczy się głównie głośność dostawy.
7. Najpierw barwa, na końcu głośność, bo efekty zmieniają głośność od −0,6 do +7,3 LU.

### Skala zniekształceń harmonicznych (THD) na sinusie

| THD | Odbiór |
|---|---|
| poniżej 0,1% | praktycznie przezroczysty |
| 0,3–1% | słyszalne ciepło |
| powyżej 2% | wyraźny brud |

### Kategorie efektów

| Kategoria | Zastosowanie |
|---|---|
| Tape | ciepło taśmy, lo-fi |
| Consoles | brzmienie konsoli |
| Saturation | nasycenie lampą |
| Tone Color, Distortion | charakter starego sprzętu |
| Dynamics | wyrównanie lektora, klej |
| Brightness | de-esser, powietrze |
| Reverb, Ambience | przestrzeń |
| Clipping | ścinanie szczytów |
| Dithers, Utility | skracanie głębi bitowej |

### Pozycje o oznaczeniach `Recommended` i `Latest`

Zaczynaj dobór od efektów, które w `efekty.tsv` mają oznaczenia `Recommended` lub `Latest`.
Listę takich efektów wyciągniesz poleceniem na pliku `efekty.tsv` (kolumna oznaczeń).

## 6. Przepisy

Przepisy tworzą sygnał testowy poleceniem `sox`.

### 6.1. Próba działania z rejestru

```bash przepis
airwindows lista > /dev/null && echo lista-ok
# oczekiwane: lista-ok
```

### 6.2. Wyszukiwanie efektu

```bash przepis
airwindows lista --szukaj tape | awk '/ToTape8/ {print "jest-ToTape8"; exit}'
# oczekiwane: jest-ToTape8
```

### 6.3. Efekty pogłosowe

```bash przepis
airwindows lista --kategoria Reverb | awk '/Chamber|Galactic|kCathedral5/ {print "sa-poglosy"; exit}'
# oczekiwane: sa-poglosy
```

### 6.4. Parametry efektu

```bash przepis
airwindows parametry Galactic | awk '/dry_wet/ {print "jest-dry_wet"; exit}'
# oczekiwane: jest-dry_wet
```

### 6.5. Efekt na sygnale testowym

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB
airwindows zastosuj sinus.wav wynik.wav -e ToTape8
echo "wejscie: $(sox --i -D sinus.wav)"
echo "wynik: $(sox --i -D wynik.wav)"
# oczekiwane: wejscie: 3.000000
# oczekiwane: wynik: 3.000000
```

Wynik ma tę samą długość co wejście.

### 6.6. Wynik jest zawsze 16-bitowy

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB
sox sinus.wav -e floating-point -b 32 sinus_f.wav
airwindows zastosuj sinus_f.wav wynik.wav -e ToTape8
echo "glebia: $(sox --i -b wynik.wav)"
# oczekiwane: glebia: 16
```

### 6.7. Dopełnienie ciszą zachowuje ogon pogłosu

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB
sox sinus.wav we.wav pad 0 3
airwindows zastosuj we.wav wynik.wav -e "Galactic:bigness=0.5,dry_wet=0.25"
echo "dlugosc: $(sox --i -D wynik.wav)"
# oczekiwane: dlugosc: 6.000000
```

### 6.8. Nieznany efekt daje czytelny błąd

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 1 sine 1000 vol -12dB
airwindows zastosuj sinus.wav x.wav -e NieIstniejacyEfekt 2>&1 | awk '/nieznany efekt/ {print "czytelny-blad"; exit}'
# oczekiwane: czytelny-blad
```

### 6.9. Zła nazwa parametru daje surowy błąd

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 1 sine 1000 vol -12dB
airwindows zastosuj sinus.wav x.wav -e "Galactic:big=0.3" 2>&1 | awk '/KeyError/ {print "surowy-keyerror"; exit}'
# oczekiwane: surowy-keyerror
```

### 6.10. Pomiar skutku efektu

```bash przepis
sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB
airwindows zastosuj sinus.wav wynik.wav -e ToTape8
python-dzwiek "$SKILL_DIR/scripts/pomiar-efektu.py" sinus.wav wynik.wav sinus | awk '/THD/ {print "jest-THD"; exit}'
# oczekiwane: jest-THD
```

### 6.11. Seria plików tym samym łańcuchem

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu lektor/ z nagraniami klienta
mkdir -p barwa
for f in lektor/*.wav; do
  sox --single-threaded "$f" -e floating-point -b 32 "$TMPDIR/we.wav" gain -3 pad 0 1
  airwindows zastosuj "$TMPDIR/we.wav" "barwa/$(basename "$f")" -e ToTape8 -e "DeBess:intense=0.3"
done
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trzaski, płaski szczyt po efekcie | wynik 16 bit, przekroczenie 0 dBFS | `gain -3` na wejściu albo `output_level` około 0,4 |
| pogłos urywa się na końcu | wynik ma długość wejścia | `pad 0 3` przed, przycięcie `silence` po |
| głos „w studni” | Galactic domyślnie `dry_wet=1.0` | `dry_wet` 0,1–0,25 |
| efekt nic nie zmienia | domyślne ustawienia neutralne (DeBess, Air4, Density) | ustaw parametry, zmierz |
| `KeyError: '…'` | zła nazwa parametru | `airwindows parametry EFEKT` |
| wartość spoza zakresu zniekształca efekt | skala 0–1, nie jednostki | podawaj surowe wartości |
| plik zbyt długi dla pamięci | cały plik w pamięci naraz | dziel nagranie albo użyj `python-dzwiek` |

Pełne omówienie: `references/wyjscie-16-bit-i-ogon-poglosu.md`.

## 8. Weryfikacja wyniku

- Długość wyniku jest zgodna z oczekiwaną (z dopełnieniem na ogon pogłosu).
- Głębia wyniku to 16 bit; brak obciętych próbek (zapas na wejściu).
- Skutek efektu zmierzono (`scripts/pomiar-efektu.py`): zmiana barwy zamierzona.
- Crest mowy nie spadł poniżej około 9 dB.
- Wersje do porównania wyrównano głośnościowo.
- Głośność dostawy ustawiono osobno (`ffmpeg-normalize`).

## 9. Licencja programu

Kod efektów Airwindows (Chris Johnson) jest udostępniany na licencji MIT.
Wtyczka Consolidated zbudowana na JUCE ma licencję GPL-3.0; dotyczy to rozpowszechniania samej wtyczki, a nie przetworzonego dźwięku.

Przetworzony dźwięk można dostarczać klientom bez dodatkowych obowiązków.
Nie rozpowszechniaj plików wtyczki poza serwerem.

## 10. Procedury krok po kroku

### 10.1. Barwa na lektorze

1. Przygotuj zapas: `sox we.wav we_f.wav gain -3 pad 0 1`.
2. Wybierz jeden efekt barwy (na przykład `ToTape8`) i ewentualnie `DeBess`.
3. Sprawdź parametry: `airwindows parametry DeBess`.
4. Zastosuj łańcuch: `airwindows zastosuj we_f.wav wy.wav -e ToTape8 -e "DeBess:intense=0.3"`.
5. Zmierz skutek skryptem pomiaru.
6. Ustaw głośność dostawy normalizacją.

### 10.2. Pogłos z zachowanym ogonem

1. Dopełnij ciszą: `sox we.wav we_pad.wav pad 0 3`.
2. Zastosuj pogłos z `dry_wet` 0,1–0,25.
3. Przytnij ciszę za ogonem: `sox wy.wav wy_trim.wav reverse silence 1 0.02 -60d reverse`.
4. Sprawdź długość wyniku.

### 10.3. Dobór efektu do opisu klienta

1. Zapisz opis brzmienia klienta własnymi słowami.
2. Wybierz kategorię i kandydatów z tabeli w `references/wybor-efektu-i-parametry.md`.
3. Sprawdź oznaczenia `Recommended` i `Latest`.
4. Wypróbuj dwóch lub trzech kandydatów na tym samym fragmencie.
5. Porównaj przy wyrównanej głośności.

### 10.4. Pomiar skutku efektu

1. Zastosuj efekt na kopii nagrania.
2. Uruchom `python-dzwiek scripts/pomiar-efektu.py przed.wav po.wav`.
3. Odczytaj zmianę głośności, true peak, widma i crest.
4. Dla sygnału testowego dodaj argument `sinus` i odczytaj THD.

### 10.5. Seria nagrań

1. Wybierz łańcuch efektów na jednym nagraniu.
2. Przetwórz resztę pętlą z tym samym łańcuchem.
3. Wyrównaj głośność całej serii jednym poleceniem normalizacji.
4. Sprawdź losowe pliki odsłuchem.

### 10.6. Diagnoza „efekt nic nie robi”

1. Sprawdź parametry: `airwindows parametry EFEKT`.
2. Porównaj wartości domyślne z neutralnymi (DeBess `intense=0`, Air4 `ratio=0`).
3. Ustaw wartości inne niż neutralne i zmierz skutek.

### 10.7. Podkład muzyczny do reklamy

1. Sprawdź utwór (true peak, głośność) przed obróbką.
2. Efekty barwy na muzyce gotowej stosuj oszczędnie, najlepiej wcale.
3. Jeśli potrzebny „klej”, wybierz łagodną kompresję z `Dynamics`.
4. Zmierz skutek i porównaj przy równej głośności.
5. Ustaw głośność pod lektora normalizacją.

### 10.8. De-essing lektora

1. Użyj `DeBess` (Recommended).
2. Domyślnie `intense=0` nic nie robi, więc ustaw `intense` na wartość z zakresu 0–1.
3. Zacznij od 0,3 i słuchaj sybilantów.
4. Zmierz zmianę widma skryptem pomiaru.

### 10.9. Ścięcie szczytów przed normalizacją

1. Użyj `ClipOnly3` albo `ADClip9`.
2. Zmierz true peak przed i po (spada o około 0,7–0,8 dBTP).
3. Sprawdź, że głośność nie zmieniła się.
4. Dopiero potem normalizuj.

### 10.10. Wybór efektu dla klienta

1. Zapytaj o przykład brzmienia, które klient ma na myśli.
2. Wybierz trzy efekty z różnych kategorii.
3. Przygotuj próbki z tym samym fragmentem nagrania.
4. Wyrównaj głośność i prześlij klientowi do odsłuchu.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| LU | jednostka różnicy głośności |
| LUFS | jednostka głośności całkowitej |
| true peak | szczytowa wartość próbki po interpolacji (dBTP) |
| crest | stosunek szczytu do wartości skutecznej (RMS) |
| THD | zniekształcenia harmoniczne |
| wet | udział sygnału z efektu (pogłos) |
| dither | szum zmniejszający zniekształcenia przy skracaniu głębi bitowej |
| `raw_value` | surowa wartość parametru w skali 0–1 |
| ogon | wybrzmiewanie pogłosu po końcu sygnału |

## 12. Najczęstsze pytania

**Dlaczego wynik jest 16-bitowy?**
Tak zapisuje `airwindows zastosuj`; użyj zapasu na wejściu i ustaw głośność normalizacją.

**Dlaczego pogłos się urywa?**
Wynik ma długość wejścia. Dopełnij ciszą.

**Jak poznać nazwy parametrów?**
`airwindows parametry EFEKT`.

**W jakiej skali są parametry?**
0–1, nie w Hz ani dB.

**Który efekt na lektora?**
Najwyżej jeden efekt barwy plus de-esser i lekki pogłos.

**Jak zmierzyć, co zrobił efekt?**
`scripts/pomiar-efektu.py`.

**Czy mogę przetworzyć wiele plików?**
Tak, pętlą z tym samym łańcuchem.

**Czy `airwindows` ustawia głośność dostawy?**
Nie. Służy do tego `ffmpeg-normalize`.

**Ile efektów zawiera zestaw?**
524, w tym pogłosy, taśmy, konsole, saturacje i kompresory.

**Które efekty są polecane?**
Te z oznaczeniem `Recommended` w `efekty.tsv`.

**Czy efekt zmienia częstotliwość próbkowania?**
Nie. Zostaje wejściowa.

**Jak uniknąć przesterowania po efekcie?**
Zapas `gain -3` na wejściu albo `output_level` około 0,4.

**Czy mogę łączyć wiele efektów?**
Tak, kolejnymi opcjami `-e`; efekty działają po kolei.

**Jak sprawdzić, czy de-esser działa?**
Ustaw `intense` powyżej 0 i zmierz środek widma przed i po.

**Czy pogłos można nałożyć na muzykę?**
Można, ale zwykle nie ma takiej potrzeby; na muzyce liczy się głośność dostawy.

## 13. Lista kontrolna przed oddaniem

- [ ] Zapas 3 dB na wejściu i brak obciętych próbek.
- [ ] Pogłos ma pełny ogon (dopełnienie ciszą, przycięcie za ogonem).
- [ ] Nazwy parametrów sprawdzone, wartości w skali 0–1.
- [ ] Skutek efektu zmierzony.
- [ ] Wersje porównano przy równej głośności.
- [ ] Głośność dostawy ustawiono normalizacją.
- [ ] Częstotliwość próbkowania zgodna z zamówieniem.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wybor-efektu-i-parametry.md](references/wybor-efektu-i-parametry.md) | gdy dobierasz efekt do opisu brzmienia, ustawiasz parametry lub poziomy w dB |
| [references/wyjscie-16-bit-i-ogon-poglosu.md](references/wyjscie-16-bit-i-ogon-poglosu.md) | gdy słychać przester, pogłos się urywa, wystąpił `KeyError` albo przetwarzasz serię plików |
| [references/pomiar-i-porownanie-ab.md](references/pomiar-i-porownanie-ab.md) | gdy mierzysz skutek efektu, porównujesz wersje A/B albo wykonujesz kontrolę końcową |
| [scripts/pomiar-efektu.py](scripts/pomiar-efektu.py) | gdy trzeba zmierzyć głośność, true peak, widmo, crest i THD przed i po efekcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `airwindows` · danaco-id-0481 · plik `SKILL.md`
