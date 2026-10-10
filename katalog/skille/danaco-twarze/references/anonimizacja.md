---
skill: danaco-twarze
danaco-id: danaco-id-0098
program: danaco-twarze
plik: references/anonimizacja.md
temat: "Zamazywanie twarzy na zdjęciach i wideo: próg detekcji, margines, rozmycie a zamalowanie, kontrola"
---

# Anonimizacja twarzy

Kiedy czytać ten plik: gdy trzeba ukryć twarze na zdjęciu lub nagraniu przed publikacją, wysłaniem do
osoby trzeciej albo do materiału z wymogami ochrony danych osobowych.

## Zasady

- Detektor RetinaFace (`scripts/anonimizuj-twarze.py`) zwraca ramki z pewnością; domyślny próg 0,97
  pomija twarze małe, z profilu i częściowo zasłonięte. Przy tłumie obniż do 0,8 i obejrzyj wynik.
- Ramka detektora obejmuje owal twarzy, bez włosów i uszu; margines `--margines 0.15` (15 % rozmiaru)
  poszerza ją z każdej strony. Dla pełnej anonimizacji daj 0,3.
- Łagodne rozmycie bywa odwracalne. Skrypt rozmywa z sigmą równą 1/4 szerokości twarzy; przy wymogu
  trwałego ukrycia użyj `--prostokat` (jednolity szary prostokąt).
- Kod wyjścia 2 = nie wykryto żadnej twarzy — plik został zapisany bez zmian i nie może pójść dalej jako
  „zanonimizowany”.

## Kontrola wyniku

1. Liczba ramek zgodna z liczbą osób na zdjęciu (policz ręcznie na zestawieniu).
2. Każda twarz zakryta w całości razem z charakterystycznymi cechami (fryzura, okulary, tatuaże na szyi).
3. Brak twarzy w odbiciach, na ekranach i zdjęciach w kadrze — detektor ich często nie widzi.

## Wideo

Ta sama detekcja klatka po klatce: rozbij nagranie na klatki (`ffmpeg -i film.mp4 klatki/%06d.png`),
uruchom anonimizację w pętli po plikach, złóż z powrotem z oryginalnym dźwiękiem i liczbą klatek na
sekundę (`ffmpeg -framerate 25 -i anon/%06d.png -i film.mp4 -map 0:v -map 1:a -c:a copy wynik.mp4`).
Twarz potrafi „wypaść” z detekcji w pojedynczych klatkach (ruch, profil) — sprawdzaj co kilkadziesiąt
klatek, a przy ruchomej kamerze rozważ zamalowanie stałego obszaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-twarze` · danaco-id-0098 · plik `references/anonimizacja.md`
