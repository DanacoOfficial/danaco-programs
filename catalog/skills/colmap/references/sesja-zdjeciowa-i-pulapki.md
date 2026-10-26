---
skill: colmap
danaco-id: danaco-id-0012
program: colmap
plik: references/sesja-zdjeciowa-i-pulapki.md
temat: "Planowanie zdjęć pod fotogrametrię, zestawy syntetyczne do próby potoku i najczęstsze pułapki"
---

# colmap: sesja zdjęciowa i pułapki

## Kiedy czytać ten plik

Czytaj ten plik, zanim zamówisz albo zrobisz serię zdjęć pod rekonstrukcję, gdy klient dostarcza
zestaw i trzeba ocenić jego przydatność, gdy rekonstrukcja się rozpada albo gdy chcesz sprawdzić potok
na zestawie syntetycznym, zanim dotkniesz zdjęć klienta. Plik zbiera wnioski z pomiarów i prób
wykonanych na serwerze; liczby wynikowe są w `references/jakosc-i-pomiary.md`.

## Plan sesji zdjęciowej

Rekonstrukcja udaje się wtedy, gdy spełnione są jednocześnie dwa warunki: sąsiednie kadry nakładają się
mocno, a scena ma widoczną fakturę. Z pomiarów wynika konkretny plan:

- **Co najmniej dwie wysokości aparatu**, na przykład pod kątem 10 i 40 stopni nad poziomem obiektu. Dla
  pełnego modelu dołóż widok z góry. Jedna wysokość dała dwa rozłączne modele.
- **Krok azymutu 10 do 15 stopni** wokół obiektu. Przy gładkiej fakturze krok 15 stopni okazał się zbyt
  rzadki, więc przy obiektach o słabych detalach zagęść go.
- **Nakładanie sąsiednich kadrów 60 do 80%.** Mniejsze nakładanie zostawia zbyt mało wspólnych cech.
- **Stała ogniskowa** i ten sam aparat w całej serii; to pozwala użyć `--ImageReader.single_camera 1`.
- **Ostre zdjęcia**, bez rozmycia ruchu. Rozmycie obniża liczbę cech SIFT i dalej liczbę dopasowań.
- **Obiekty z natury gładkie i jednolite** fotografuj z teksturowanym tłem albo tymczasowo oznacz
  punktami odniesienia. Bez faktury rekonstrukcja kończy się komunikatem o braku dobrej pary początkowej.

## Ocena zestawu przed rekonstrukcją

Najtańsza kontrola to uruchomienie samej ekstrakcji cech na kilku pierwszych zdjęciach serii. W logu
`feature_extractor` liczba wykrytych cech (`Features: N`) mówi, czy faktura wystarcza. W pomiarach
obrazy dobre dały od kilkuset cech na obraz, a obrazy słabe kilkadziesiąt. Zestaw o ubogiej fakturze
wymaga poprawy zdjęć, a nie zmiany opcji programu: żadna opcja nie zastąpi brakujących cech.
Dalsza kontrola to sprawdzenie, czy zdjęcia pochodzą z jednego aparatu. Dane aparatu i ogniskowa leżą
w EXIF i odczyta je `exiftool`; na ich podstawie dobierz `--ImageReader.camera_model`.

## Zestaw syntetyczny do próby potoku

Gdy nie ma prawdziwej serii zdjęć, a trzeba sprawdzić, czy potok działa na serwerze, wygeneruj widoki
modelu 3D przez `f3d`, zmieniając kąt azymutu i elewacji. Wywołanie `f3d` przyjmuje między innymi
`--output`, `--resolution`, `--camera-azimuth-angle` i `--camera-elevation-angle`. Przykładowa pętla
generuje 13 widoków łuku 60 stopni co 5 stopni:

```bash przepis-bez-uruchomienia
# powód: wymaga modelu .glb z biblioteki zasobów 3D i uruchomienia f3d; model należy wskazać w zmiennej MODEL
mkdir -p zdjecia
for a in 0 5 10 15 20 25 30 35 40 45 50 55 60; do
  f3d --output="zdjecia/widok_$(printf %03d $a).png" --resolution=640,480 \
    --camera-azimuth-angle=$a --camera-elevation-angle=20 -g "$MODEL"
done
```

Zestaw syntetyczny sprawdza wyłącznie sam potok. Rendery o ubogiej fakturze dają znacznie mniej punktów
charakterystycznych niż fotografie, więc wniosków o jakości zdjęć klienta z nich nie wyciągaj.
Do próby wybieraj modele z bogatą teksturą (w pomiarach `DamagedHelmet.glb` dał pełny model, a gładki
`Fox.glb` nie). Zawsze używaj tych samych opcji CPU, co w pracy właściwej.

## Pułapki

1. **Brak `--use_gpu 0` albo `--dense 0`.** Bez nich program próbuje użyć GPU albo fazy gęstej, które tu
   nie działają (build bez CUDA). Czasem przełącza się po cichu na CPU z ostrzeżeniem, ale jawne `0`
   jest jednoznaczne i bezpieczniejsze. Dla poszczególnych etapów odpowiednikiem są opcje
   `--SiftExtraction.use_gpu 0` i `--SiftMatching.use_gpu 0`.
2. **Kod wyjścia 0 przy pustym wyniku.** Program nie zawsze zwraca błąd przy słabym albo pustym modelu.
   Zawsze potwierdzaj wynik poleceniem `model_analyzer` i rozmiarem plików w `sparse/0`.
3. **Kilka rozłącznych modeli.** To objaw braku powiązań między grupami zdjęć. Rozwiązaniem są zdjęcia
   mostkujące i druga wysokość aparatu, a nie łączenie modeli po fakcie.
4. **Błąd reprojekcji bez liczby obrazów.** Mały błąd przy dwóch zarejestrowanych obrazach jest bez
   znaczenia. Czytaj wszystkie pola `model_analyzer` razem.
5. **Nowsze nazwy opcji.** Opcje z nowszej dokumentacji, na przykład `--FeatureMatching.use_gpu`,
   kończą się odrzuceniem. Sprawdzaj nazwy w pomocy podpolecenia.
6. **Zbyt wiele równoległych procesów.** Serwer jest produkcyjny, a SIFT wykorzystuje wiele rdzeni.
   Uruchamiaj jeden proces naraz z `nice -n 19`, `ionice -c3` i `timeout 900`.
7. **Założenie o skali.** Jednostki chmury nie są milimetrami. Bez obiektu odniesienia nie podawaj
   wymiarów rzeczywistych.
8. **Zmiana nazw zdjęć po założeniu bazy.** Baza zapamiętuje nazwy plików. Po zmianie zacznij od nowego
   katalogu roboczego.
9. **Zbyt rzadki krok kątowy.** Pełny obrót co 15 stopni na obiekcie gładkim zawiódł całkowicie, a
   zawężenie kroku do 5 stopni dało dopiero częściowy sukces.
10. **Wymaganie gęstej siatki od samego colmap.** Gęsta chmura, siatka i tekstura wymagają dalszych
    narzędzi (patrz `references/lancuch-openmvs.md`). Po `colmap` zostaje model rzadki.

## Kiedy użyć innego programu

- Modelowanie obiektu, którego nie da się sfotografować: `blender` albo `freecadcmd`. Program `colmap`
  tylko rekonstruuje z istniejących zdjęć.
- Wyrównanie kilku zdjęć z jednego punktu pod fuzję ekspozycji albo stos ostrości: `align_image_stack`
  jest lżejszy i szybszy niż pełna rekonstrukcja 3D.
- Pomiar z dokładnością metryczną: skaner strukturalny albo markery kalibracyjne o znanym rozmiarze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `references/sesja-zdjeciowa-i-pulapki.md`
