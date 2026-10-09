---
skill: mockup
danaco-id: danaco-id-0022
program: mockup
plik: references/kontrola-wyniku-i-pulapki.md
temat: "Kontrola wyniku mockupu, koszt czasu, tablica objawów oraz współpraca z programami pomocniczymi"
---

# Kontrola wyniku, koszt czasu i pułapki `mockup`

## Kiedy czytać ten plik

Czytaj ten plik po wykonaniu renderu, żeby ocenić, czy wynik nadaje się do pokazania klientowi, oraz gdy
render trwa zbyt długo albo wygląda inaczej, niż zamierzono. Zawiera kontrolę jakości wyniku, pomiary
czasów, tablicę objawów i napraw oraz opis współpracy z programami, które przygotowują wejścia i
obrabiają wyniki.

## Spis treści

1. Kontrola wyniku
2. Koszt czasu
3. Tablica objawów
4. Współpraca z innymi programami
5. Ograniczenia programu
6. Zasoby i uruchamianie

## 1. Kontrola wyniku

Pięć kontroli wykonuje się po każdym renderze finałowym.

- **Kolor.** Zmierz pipetą płaski fragment bloku koloru oraz papier:
  `magick wynik.png -format '%[hex:p{X,Y}]' info:`. Stosunek kanałów koloru do papieru ma
  odpowiadać źródłu.
- **Biel.** Papier nie może mieć 255/255/255 na dużej powierzchni. Przepalenie rozmywa tekst.
- **Ostrość.** Najmniejszy tekst z grafiki ma być czytelny w powiększeniu 100%. Jeśli nie jest, użyj
  większego frontu albo większej rozdzielczości renderu.
- **Blat.** Płaski, jednolity blat zamiast tekstury oznacza literówkę w `--blat`.
- **Szum.** Plamy w cieniach i na folii w powiększeniu oznaczają zbyt małą liczbę `--probki`.

Sprawdzenie wymiarów i istnienia pliku wynikowego:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o wynik.png
magick identify -format '%wx%h\n' wynik.png
# oczekiwane: 800x533
```

## 2. Koszt czasu

Pomiary z 02.10.2026:

| Przypadek | Czas całkowity |
|---|---|
| `mockup` oraz `mockup wizytowka --help` | 0,002–0,07 s (bez Blendera) |
| `mockup wizytowka`, 64 próbki, 1600×1067 | około 6,2–7 s renderu plus około 1,5 s startu |
| `mockup wizytowka --probki 24 --szer 800 --wys 533` | około 1 s renderu |
| błąd argumentu w scenie | około 1,4 s |

Wniosek: kadr, kąt i kolor ustalaj na podglądzie o niskim koszcie, a pełny render uruchom raz.
Wyrenderowanie kilku wariantów wizytówki (na przykład trzech kolorów folii) nie ma wspólnego przebiegu w
poleceniu `mockup`, więc każdy wariant to osobne wywołanie z własnym kosztem startu. Jeśli wariantów jest
wiele i liczy się czas, zbuduj własną scenę, która renderuje serię w jednym przebiegu — opisuje to skill
programu `blenderproc`.

Ciężki render uruchamiaj z obniżonym priorytetem: `nice -n 19 mockup wizytowka …`. Wywołuj z
`env -u DISPLAY`, bo współdzielony ekran `:99` bywa zawieszony.

## 3. Tablica objawów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki różowieje | domyślny `Filmic` | `--widok Standard --ekspozycja -2.5` |
| biały papier bez faktury, tekst rozmyty | przepalenie przy `Standard` bez korekty | ujemna `--ekspozycja` |
| płaski jasny blat zamiast drewna | literówka w `--blat`, bez komunikatu | sprawdź nazwę w `zasoby/3d/ambientcg` |
| tłoczenie widoczne na całej karcie | mapa normalnych z kolorowej grafiki | mapa normalnych z maski folii |
| brak tłoczenia mimo `--normal` | brak `--folia`; tłoczenie działa tylko pod folią | podaj `--folia` razem z `--normal` |
| folia przesunięta względem grafiki | maska nie pokrywa się z frontem | eksport maski z tej samej warstwy |
| „półfolia”, przezroczysta folia | szarości w masce | maska wyłącznie z bieli i czerni |
| tekst nieostry | za mały front lub za mała rozdzielczość renderu | większy front, większe `--szer` |
| złota folia niewidoczna na białym | mały kontrast folii i papieru | `--kat 45`–`55` |
| plamy w cieniach | zbyt mało próbek | większe `--probki` |
| karta o złych proporcjach | front nie ma proporcji 85:55 | przytnij front, bez spadów |

## 4. Współpraca z innymi programami

- **Grafika wizytówki.** Plik PDF z `scribus` albo `python-druk` zamień przez `pdftoppm -r 508` na
  obraz i przytnij spady; powstaje `--front`. Maskę folii wyeksportuj z tej samej warstwy.
- **Tłoczenie.** `deepbump maska.png normal.png color_to_normals` z maski folii — powstaje `--normal`.
- **Po renderze.** Do kompresji PNG służą `oxipng` albo `magick`, do porównania wariantów `ssimulacra2`.
- **Tekstury blatu.** Katalog `zasoby/3d/ambientcg` (licencja CC0); nazwę katalogu podaje się w `--blat`.
- **Własna scena.** Gdy wizytówka nie wystarcza (inny nośnik, inne ujęcia), użyj `blenderproc` albo
  `blender-produkt`.

## 5. Ograniczenia programu

Biblioteka `mockup` zawiera na razie jedną scenę: wizytówkę. Mockupy innych nośników wymagają własnej
sceny w `blenderproc` albo `blender-produkt`. Wymiary grafiki muszą odpowiadać formatowi nośnika (z
marginesem spadu przy źródle drukarni, który trzeba przyciąć przed użyciem). Render używa Cycles na CPU i
własnego Blendera 4.2.1, a nie głównego Blendera 5.2.

## 6. Zasoby i uruchamianie

- Polecenie: `/danaco-nexus/danaco-programs/bin/mockup`; zależności: `blenderproc` i `deepbump`.
- Sceny: `/danaco-nexus/danaco-programs/zasoby/sceny-mockupow/sceny/`; przykładowe wejścia:
  `/danaco-nexus/danaco-programs/zasoby/sceny-mockupow/przyklady/wizytowka/`.
- Z serwerów innych niż danaco-nexus używaj narzędzia `uruchom` serwera MCP `danaco-programy`.

Zakres odpowiedzialności: wynik renderu jest prezentacją; grafika klienta pozostaje jego własnością, a
mockup do pokazania klientowi nie ma ograniczeń licencyjnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `references/kontrola-wyniku-i-pulapki.md`
