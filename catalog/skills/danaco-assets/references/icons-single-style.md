---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/icons-single-style.md
temat: "Ikony: jeden zestaw, jedna grubość, jedna siatka; pomiar spójności i dobór do koncepcji"
---

# Ikony: jeden styl na cały produkt

## Kiedy czytać ten plik

Gdy strona lub aplikacja potrzebuje ikon. Wyszukiwanie i zapis plików robi `danaco-icon`, arkusz
porównawczy w trzech rozmiarach `danaco-icon/scripts/arkusz-ikon.sh`; ten plik uczy wyboru stylu.

## Dlaczego jeden zestaw

Ikony z różnych zestawów mają inną grubość linii, inne zaokrąglenia i inną siatkę. Każda z osobna jest
poprawna, razem tworzą zgrzyt, który użytkownik odczuwa bez nazwania. Jeden zestaw to jedna decyzja zamiast
trzydziestu.

## Style zestawów: pomiar z serwera (ikona „dom”)

| Zestaw | Siatka | Rodzaj | Grubość obrysu | Charakter |
|---|---|---|---|---|
| `lucide:house` | 24 | obrys | 2 | neutralny, techniczny, domyślny wybór |
| `tabler:home` | 24 | obrys | 2 | bardzo bliski lucide, więcej motywów |
| `heroicons:home` | 24 | obrys | 1,5 | lżejszy, bardziej miękki |
| `solar:home-linear` | 24 | obrys | 1,5 | miękki, zaokrąglony |
| `iconoir:home` | 24 | obrys | 1,5 | smukły, redakcyjny |
| `mdi:home` | 24 | wypełnienie | brak | ciężki, materialny |
| `ph:house` | 256 | wypełnienie ścieżkami | brak | warianty thin/light/bold/fill w jednej rodzinie |
| `carbon:home` | 32 | wypełnienie | brak | korporacyjny, technicznie surowy |

Siatka 32 lub 256 przy ikonach 24 px to znak, że zestawu nie wolno mieszać z rodziną 24 bez skalowania, a
skalowanie zmienia efektywną grubość linii.

## Dobór do koncepcji (karta zestawu)

| Idea | Wybierz | Dlaczego |
|---|---|---|
| precyzja, narzędzie, panel | `lucide`, `tabler` (2 px) | wyraźna linia, dobra czytelność w 16 px |
| ciepło, rzemiosło, ludzkość | `solar`, `iconoir`, `heroicons` (1,5 px) | miększe zakończenia, mniej inżynierii |
| zaufanie, finanse, rząd | `carbon`, wypełnione `ph:*-fill` | waga i stabilność |
| gra, odwaga, młodzież | wypełnione, `ph:*-bold` | masa i kontrast |
| stan aktywny w nawigacji | `ph` (zwykła + `-fill`) albo `tabler:home` + `tabler:home-filled` | para stanów z jednej rodziny |

Ikony 3D (`3dicons`, `liquid-glass-icons8`) i animowane (`lucide-animated`, `useanimations`) są kolejnym
poziomem decyzji: pasują do pustych stanów, onboardingu i hero, nie do paska narzędzi; w jednym ekranie nie
mieszaj ich z ikonami obrysowymi tej samej wielkości. Wyszukasz je `danaco-assets szukaj ikony --rodzaj ikony`.

## Procedura

1. Z karty zestawu wybierz jedną rodzinę. Spisz funkcje wymagające ikon (nawigacja, akcje, statusy).
2. Dla każdej funkcji weź nazwę ze słownika w skillu `danaco-icon` (np. `settings`, `shopping-cart`).
   Szukaj po angielsku: „dom” znajduje `file-icons:dom`, „house” właściwe domy.
3. Jeśli motywu brak w wybranej rodzinie: najpierw inna ikona tej rodziny o podobnym znaczeniu, potem
   zestaw o tej samej grubości i siatce (lucide → tabler), na końcu narysuj własną na tej siatce.
4. Zbuduj arkusz kandydatów i obejrzyj w 16, 24 i 48 px (`arkusz-ikon.sh`, Read).
5. Zapisz `funkcja → zestaw:nazwa` w projekcie i wygeneruj pliki.
6. Przed oddaniem `scripts/sprawdz-zestaw.py KATALOG`: wykrywa różne grubości, siatki i mieszanie
   obrysu z wypełnieniem w katalogach nazwanych `ikony`/`icons`.

## Test jednego głosu

- Zrób arkusz wszystkich użytych ikon na jednym polu: żadna nie wyróżnia się grubością ani zaokrągleniem.
- Każda ikona bez podpisu jest powszechnie rozumiana (dom, szukaj, menu, zamknij, koszyk, użytkownik,
  kosz); abstrakcyjne funkcje dostają tekst obok ikony.
- Jedna ikona oznacza jedno znaczenie w całym produkcie.
- Kolor w CSS (`currentColor`), nie wpisany na sztywno w plik; dekoracyjne `aria-hidden`, przyciski z samą
  ikoną mają `aria-label` i cel dotykowy min. 24 × 24 px (zalecane 44).

## Logotypy marek

Logotypy partnerów i integracji: `logo-marki` albo zestawy `simple-icons` i `logos`; nie przerabiaj kształtu
ani kolorów. Nie stosuj ich zamiast ikon funkcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/icons-single-style.md`
