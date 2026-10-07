---
name: mockup
description: "Biblioteka scen mockupów na silniku BlenderProc (zasoby/sceny-mockupow): grafika klienta nałożona na nośnik z folią i tłoczeniem, blat z tekstury PBR, render PNG bez okna; obecnie scena wizytówki. Sięgaj po ten skill, gdy zlecenie dotyczy wizytówki klienta z folią i tłoczeniem, planszy prezentacji identyfikacji wizualnej, gotowego mockupu bez pisania kodu albo gdy kolor marki w prezentacji ma pozostać wierny księdze znaku (opcje --widok i --ekspozycja). Nie używaj go do mockupów innych nośników niż wizytówka (własna scena w blenderproc lub blender-produkt) ani do serii danych syntetycznych z mapami głębi."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mockup (sceny): własność Danaco; silnik BlenderProc: GPL-3.0; Blender 4.2.1: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0022
  program: mockup
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "BlenderProc 2.8.0"
---

# mockup — wizytówka klienta z folią i tłoczeniem na blacie

## 1. Do czego służy i kiedy po niego sięgnąć

Polecenie `mockup` uruchamia gotowe sceny mockupów zbudowane na silniku `blenderproc` (własny Blender
4.2.1, Cycles na CPU, bez okna). Grafika klienta jest nakładana na nośnik z folią i tłoczeniem, który leży
na blacie z tekstury PBR; wynikiem jest obraz PNG. Nie trzeba pisać kodu: scenę wybiera się nazwą, a
wejścia podaje opcjami. Obecnie biblioteka zawiera jedną scenę: `wizytowka`.

Użyj `mockup`, gdy:

- trzeba pokazać wizytówkę klienta z folią (złotą, srebrną, miedzianą lub w dowolnym kolorze) i
  tłoczeniem;
- potrzebna jest plansza prezentacji identyfikacji wizualnej z wizytówką;
- kolor marki w prezentacji ma być zgodny z księgą znaku.

Nie używaj `mockup`, gdy:

- nośnik jest inny niż wizytówka — wtedy własna scena w `blenderproc` albo `blender-produkt`;
- potrzebna jest seria renderów w jednym przebiegu albo dane syntetyczne z mapami — `blenderproc`;
- trzeba wygenerować mapę normalnych z maski — to zadanie programu `deepbump`, a `mockup` ją tylko
  przyjmuje.

Powiązane programy: `blenderproc` (silnik), `deepbump` (mapa normalnych), `logo3d`.

## 2. Instalacja i ścieżki

- Polecenie: `/danaco/programy/bin/mockup`. Zależności: `blenderproc` i `deepbump`.
- Scena wizytówki: `/danaco/programy/zasoby/sceny-mockupow/sceny/wizytowka.py`.
- Przykładowe wejścia: `/danaco/programy/zasoby/sceny-mockupow/przyklady/wizytowka/` (`front.png`,
  `tyl.png`, `folia.png`, `normal.png`).
- Tekstury blatu: `/danaco/programy/zasoby/3d/ambientcg` (CC0).
- Programy Danaco działają na danaco-nexus. Z innych serwerów używaj narzędzia `uruchom` serwera MCP
  `danaco-programy`.

## 3. Składnia

```bash
mockup                                              # lista scen (bez Blendera)
mockup wizytowka --help                             # opcje sceny (bez Blendera)
mockup wizytowka --front front.png -o wynik.png     # najprostszy render
mockup wizytowka --front front.png --folia maska.png --normal normal.png -o wynik.png
```

Wymagana jest jedna opcja: `--front`. Reszta ma wartości domyślne. Najważniejsze opcje:

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--front` | grafika przodu, proporcje 85:55 (1700×1100 px odpowiada 508 ppi) | wymagana |
| `--tyl` | druga karta w kadrze | brak |
| `--folia` | maska folii: biel to folia, czerń papier | brak |
| `--normal` | mapa normalnych tłoczenia, działa tylko pod folią | brak |
| `--blat` | katalog z `zasoby/3d/ambientcg` albo `jasny` | `Concrete025` |
| `--kolor-folii` | `zloto`, `srebro`, `miedz` albo `#RRGGBB` | `zloto` |
| `--widok`, `--ekspozycja` | transformacja widoku i korekta EV | `Filmic`, 0 |
| `--szer`, `--wys`, `--probki`, `--kat` | rozdzielczość, próbki, kąt kamery | 1600×1067, 96, 35 |

Pełny opis każdej opcji i zależności: `references/opcje-sceny-wizytowka.md`.

Wywołuj `mockup` z `env -u DISPLAY` (współdzielony ekran `:99` bywa zawieszony), a ciężki render z
`nice -n 19`.

## 4. Najważniejsze zasady pracy

1. **Wejścia decydują o jakości.** Front w proporcji 85:55, bez spadów; maska folii z czystej bieli i czerni,
   spasowana z grafiką; mapa normalnych z maski, nie z kolorowej grafiki. Szczegóły:
   `references/przygotowanie-wejsc.md`.
2. **Najpierw podgląd.** `mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533` renderuje
   około 1 s; kadr i kolor ustalaj tam, pełny render uruchom raz.
3. **Kolor marki wymaga jawnych opcji.** Domyślny `Filmic` różowi czerwień. Wierny kolor daje
   `--widok Standard --ekspozycja -2.5` w scenie wizytówki; papier ma wtedy około `#D0`–`#E0`.
   Pomiary: `references/kolor-i-ekspozycja.md`.
4. **Literówka w `--blat` nie zgłasza błędu** — dostajesz płaski jasny blat. Nazwę sprawdź poleceniem
   `ls /danaco/programy/zasoby/3d/ambientcg`.
5. **`--normal` bez `--folia` nie daje efektu.** Podawaj je razem.
6. **Złota folia na białym papierze** ma mały kontrast; pokaż ją pod kątem `--kat 45`–`55`.

## 5. Przepisy

Podgląd kompozycji z wejściami testowymi:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o podglad.png
test -s podglad.png && echo plik-utworzony
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: plik-utworzony
# oczekiwane: 800x533
```

Karta z tyłem i folią w wybranym kolorze, bez tłoczenia:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --tyl tyl.png --folia folia.png --kolor-folii "#C9A227" --probki 24 --szer 800 --wys 533 -o z-folia.png
test -s z-folia.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Wierny kolor marki (Standard i ujemna ekspozycja):

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --widok Standard --ekspozycja -2.5 --probki 24 --szer 800 --wys 533 -o wierny.png
test -s wierny.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Biblioteka odpowiada bez uruchamiania Blendera:

```bash przepis
mockup 2>&1 | grep -q wizytowka && echo scena-wizytowka-na-liscie
# oczekiwane: scena-wizytowka-na-liscie
```

Pełny render z tłoczeniem i blatem drewnianym:

```bash przepis-bez-uruchomienia
# powód: wymaga wejść z katalogu zasobów serwera, programu deepbump i tekstury blatu Wood049 z ambientcg
P=/danaco/programy/zasoby/sceny-mockupow/przyklady/wizytowka
ls /danaco/programy/zasoby/3d/ambientcg | grep -i wood
env -u DISPLAY nice -n 19 mockup wizytowka --front $P/front.png --tyl $P/tyl.png --folia $P/folia.png \
  --normal $P/normal.png --kolor-folii "#C9A227" --blat Wood049 -o pelny.png
```

Przepisy z opcją `--kat` i generowaniem maski są w plikach `references/opcje-sceny-wizytowka.md` i
`references/przygotowanie-wejsc.md`.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki różowieje | domyślny `Filmic` | `--widok Standard --ekspozycja -2.5` |
| papier biały, tekst rozmyty | przepalenie przy `Standard` | obniż `--ekspozycja` |
| płaski jasny blat | literówka w `--blat` | sprawdź nazwę w `ambientcg` |
| tłoczenie na całej karcie | mapa normalnych z kolorowej grafiki | mapa z maski folii |
| brak tłoczenia | `--normal` bez `--folia` | podaj obie opcje |
| tekst nieostry | za mały front | front 1700×1100 przy 1600 px, 3400×2200 przy 3200 px |

Pełna tablica objawów i pomiary czasu: `references/kontrola-wyniku-i-pulapki.md`. Wymiary grafiki muszą
odpowiadać formatowi nośnika z marginesem spadu przy źródle: spady odcina się przed użyciem.

## 7. Weryfikacja wyniku

- Plik PNG istnieje, nie jest pusty i ma oczekiwane wymiary (`magick identify -format '%wx%h\n' wynik.png`).
- Kolor: pipeta `magick wynik.png -format '%[hex:p{X,Y}]' info:` na bloku koloru i na papierze; papier nie
  może mieć 255/255/255 na dużej powierzchni.
- Tekst najmniejszy czytelny w powiększeniu 100%, blat z teksturą, brak plam szumu na folii.

## 8. Licencja programu

Sceny `mockup` są własnością Danaco. Silnik: BlenderProc GPL-3.0, Blender 4.2.1 GPL-2.0-or-later;
licencje dotyczą kodu, nie wyrenderowanych obrazów. Tekstury ambientCG: CC0. Grafika klienta pozostaje
jego własnością; mockup do prezentacji klientowi nie ma ograniczeń.

## 9. Pliki paczki

- `references/opcje-sceny-wizytowka.md` — sięgnij po niego, gdy trzeba ustawić konkretną opcję sceny wizytówki lub ustalić, która opcja odpowiada za efekt.
- `references/przygotowanie-wejsc.md` — sięgnij po niego przed pierwszym renderem z grafiką klienta: front, maska folii, mapa normalnych, wejścia testowe.
- `references/kolor-i-ekspozycja.md` — sięgnij po niego, gdy kolor marki ma być wierny: pomiary dla `--widok` i `--ekspozycja` oraz procedura dopasowania.
- `references/kontrola-wyniku-i-pulapki.md` — sięgnij po niego po renderze albo gdy wynik odbiega od zamierzonego: kontrola, czasy, tablica napraw, współpraca z innymi programami.
- `scripts/wejscia-wizytowki.sh` — wywołaj go, gdy trzeba szybko przygotować front, tył i maskę folii do próby sceny wizytówki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `SKILL.md`
