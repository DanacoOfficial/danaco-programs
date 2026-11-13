---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/3d-print-verification.md
temat: "Kontrola przed drukiem FDM: szczelność, grubość ścianek, nawisy w sześciu orientacjach, pole robocze, odczyt wyniku kontrola-druku.py"
---

# Kontrola przed drukiem

## Kiedy czytać ten plik

Przed oddaniem STL do druku i gdy `kontrola-druku.py` zgłasza usterkę. Skrypt odpowiada na pytania, które
slicer zadaje dopiero na końcu, gdy jest za późno na tanią poprawkę.

## Uruchomienie

```bash
python-3d $SKILL_DIR/scripts/kontrola-druku.py czesc.stl
python-3d $SKILL_DIR/scripts/kontrola-druku.py czesc.stl --min-scianka 0.8 --kat-nawisu 50 --pole 180x180x180
```

Kod wyjścia 0: nic nie blokuje druku. Kod 1: nieszczelność, ścianka cieńsza od progu na więcej niż 2%
powierzchni albo wymiar poza polem roboczym. Nawisy są informacją do wyboru orientacji, nie usterką.

## Co skrypt mierzy i jak to odczytać

| Wiersz wyniku | Znaczenie | Działanie |
|---|---|---|
| `wymiary ... mm, objetosc ... mm3` | wymiary i objętość z siatki | porównaj z `pomiar-bryly.py` (STEP): różnica poniżej 0,1% |
| `grubosc scianek: mediana, 2. percentyl` | promień od punktu powierzchni w głąb bryły do przeciwległej ścianki, 20 000 punktów | 2. percentyl poniżej progu: cienka ścianka istnieje |
| `ponizej 1.2 mm: x% powierzchni` | udział powierzchni ze ścianką cieńszą niż próg | powyżej 2% = usterka; kilka dziesiątych procenta to naroża i zaokrąglenia |
| `nawisy ... kazda orientacja` | pole ścianek skierowanych w dół o kącie od pionu większym niż próg (45°), poza stykiem ze stołem, dla sześciu orientacji | wybierz orientację z najmniejszym polem nawisów |
| `kontakt ze stolem` | pole ścianek leżących płasko na stole | im większy styk, tym pewniejsze przyleganie; poniżej 30% maksymalnego orientacja odpada |
| `najmniej podpor przy dobrym styku ze stolem` | rekomendowana orientacja | wpisz w odpowiedzi; obrót do niej robi slicer |

Wynik na obudowie płytki Raspberry Pi Zero z tej paczki (`SKILL.md`, przepis obudowy): korpus w orientacji pliku
(otwarty do góry) ma 24 mm² nawisów (0,2% powierzchni, most nad wycięciem na złącze) i kontakt ze stołem 3150 mm²;
do góry nogami 2553 mm² nawisów (17,4%). Pokrywa leżąca płytą na stole ma 42 mm² nawisów (pierścienie pod
pogłębieniami) i kontakt 3089 mm².

## Ograniczenia pomiaru grubości

Promień idzie po normalnej ścianki, więc: w zaokrągleniach wewnętrznych i przy żebrach daje wartości mniejsze od
rzeczywistej grubości (to bezpieczne w stronę ostrożności), przy ściankach nierównoległych wartość zależy od kąta.
Pomiar nie widzi problemu wypełnienia ani chropowatości. Jest sitem na ścianki 0,5 mm i cienkie żebra,
nie zamiennikiem podglądu w slicerze.

## Kolejność kontroli

1. **Szczelność** (`kontrola-siatki.py`): bez niej reszta jest bez znaczenia. Nieszczelność z krawędzią wspólną
   dla czterech ścianek to styczność brył; popraw źródło w CAD (nakładka 0,5 mm), nie naprawiaj siatki.
2. **Pole robocze**: największy wymiar na przekątnej stołu; dla większych części dziel na kawałki z
   zakładkami (czop i gniazdo z luzem 0,2).
3. **Ścianki**: cienkie żebra pogrub do 1,2 mm; ścianki nośne 2,0 mm.
4. **Nawisy i orientacja**: wybierz orientację; jeśli nawisy zostają, zmień geometrię (45° zamiast poziomego nawisu,
   faza zamiast poziomego okapu, most pod otworem poziomym).
5. **Podgląd**: Read na PNG z `podglad-vtk.py`; `--krawedzie` pokazuje gęstość siatki.
6. **Slicer** (poza środowiskiem): ostatnia kontrola warstw.

## Typowe zmiany geometrii pod druk

| Problem | Zmiana |
|---|---|
| poziomy okap lub półka | faza 45° pod spodem zamiast poziomej półki |
| otwór poziomy w ściance | kształt kropli albo kwadratowy most; dla M3 średnica + 0,2 mm |
| pogłębienie pod łeb od spodu | ring mostowy 1,4 mm jest akceptowalny; większe daj jako stożek |
| cienka ściana 0,8 mm | pogrubienie do 1,2 mm albo zmiana dyszy w slicerze (nie w modelu) |
| duża płaska powierzchnia ugina się | żebra 60% grubości ścianki co 20–30 mm |
| część większa od stołu | podział z czopem i gniazdem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/3d-print-verification.md`
