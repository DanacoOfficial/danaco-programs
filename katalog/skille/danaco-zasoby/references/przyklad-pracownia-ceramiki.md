---
skill: danaco-zasoby
danaco-id: danaco-id-0100
program: danaco-zasoby
plik: references/przyklad-pracownia-ceramiki.md
temat: "Rozpracowany przykład: zestaw zasobów dla strony pracowni ceramiki"
---

# Przykład: zestaw zasobów dla pracowni ceramiki

## Kiedy czytać ten plik

Gdy chcesz zobaczyć cały przepływ na jednym zleceniu: od idei do zestawu w katalogu projektu.
Wszystkie liczby pochodzą z uruchomień na danaco-nexus 10.10.2026.

## Zlecenie

Strona pracowni ceramiki ręcznej z małym sklepem. Brak wytycznych marki.

## 1. Koncepcja

Rdzeń marki: rzeczy, które powstają w rękach i zachowują ślad ręki. Złoża: odcisk palca, nierówny
brzeg, glina, ogień, rytm stołu warsztatowego. Idea (jedno zdanie): **„ręka zostawia ślad”**: każdy
element strony zachowuje ślad ludzkiego gestu (miękka oś kroju, linia ikon z zaokrągleniem, zdjęcia
zbliżeń, ziarno papieru). Odrzucone idee: „ogień i piec” (zbyt dramatyczne dla sklepu), „minimalizm
białej galerii” (generyczne).

## 2. Karta zestawu

| Oś | Decyzja |
|---|---|
| Pismo | serif z miękką osią (nagłówek) + neutralny grotesk (tekst) |
| Ikony | obrys 1,5 px, zaokrąglone |
| Zdjęcia | światło boczne, zbliżenia faktury, ciepłe cienie, bez pozowania |
| Kolor | glina `#b5603a`, kość słoniowa `#efe6d8`, tusz `#2b1d16` |
| Faktura | ziarno papieru 4 % |

## 3. Pismo

```bash
kroje-szukaj Fraunces --pliki --json        # ścieżka pliku
kroje-szukaj "Instrument Sans" --pliki --json
scripts/pokrycie-glifow.py "…/Fraunces[SOFT,WONK,opsz,wght].ttf" "…/InstrumentSans[wdth,wght].ttf" --tekst "Pracownia Ceramiki"
```

Wynik: 18/18 polskich liter w obu, typografia komplet (Instrument Sans bez znaku № — bez znaczenia).
Uwaga: domyślna grubość Fraunces w `fvar` to 900, więc arkusz z osiami `wght=600,opsz=96,SOFT=100,WONK=0`.
Arkusz (`arkusz-pary.sh`) obejrzany: ogonki zgodne z rytmem, nagłówek ciepły i ludzki, tekst cichy.

Przygotowanie: instancja Fraunces z osiami SOFT=100, WONK=0, opsz=72, wght=400:700, potem podzbiór: 35 KB
zamiast 126 KB; Instrument Sans 76 KB.

## 4. Ikony

Kandydaci na „koszyk” i „termin” w czterech zestawach (`danaco-ikona/scripts/arkusz-ikon.sh`): `solar`,
`iconoir`, `heroicons`, `lucide`. Arkusz obejrzany. `solar:bag-3-linear` rysuje miękki worek, nie torbę
(odrzucone mimo pasującego charakteru); `lucide` 2 px za twardy dla idei. Wybór: `heroicons` (1,5 px,
zaokrąglone zakończenia). Wszystkie funkcje z jednego zestawu; `sprawdz-zestaw.py` potwierdza jedną grubość.

## 5. Zdjęcia

`zdjecia-szukaj pottery hands --orientacja pozioma --min-szer 4000`, `ceramic bowl workshop --kolor
saddlebrown`; 9 kandydatów na arkusz (`arkusz-zdjec.sh`). Odrzucone: ogień w misie (`QPc_OS03Tk8`) i filiżanka
nad ogniskiem (`948RpY3gj4c`), misa dźwiękowa (`GJx_vOcR1cI`), sukulenty (`uk6s_niKhmE`, `qYVJWNvsH7Q`): inny
nastrój. Wybór: `Tq4YjCa2BSc` (dłonie w glinie: wprost idea) na hero oraz `5HRCkrSs9Dk` (rząd matowych
naczyń) do sklepu. Warianty: AVIF 1280 px 23,6 KB zamiast 265 KB JPG.

## 6. Kontrola

```bash
scripts/sprawdz-zestaw.py ./projekt     # kroje 18/18, ikony jedna grubość, zdjęcia do 350 KB z plikiem opisu
```

Test trzech pytań: zamiana nazwy (hero z dłońmi w glinie nie pasuje do sklepu z elektroniką),
zdanie idei (pismo: miękka oś, ikony: zaokrąglona linia, zdjęcia: ślad dłoni), jeden głos (ciepło,
miękkość, ręczność).

## Co zapisać w projekcie

`docs/zasoby.md`: karta zestawu, wybory z powodami, polecenia (kroje, osie, ID zdjęć, zestaw ikon).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-zasoby` · danaco-id-0100 · plik `references/przyklad-pracownia-ceramiki.md`
