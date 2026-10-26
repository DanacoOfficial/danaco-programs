---
skill: colormind
danaco-id: danaco-id-0542
program: colormind
plik: references/dobor-palety.md
temat: "Dobór palety z koloru marki: role, kontrast, modele i ograniczenia Colormind"
---

# Dobór palety z koloru marki: role, kontrast, modele i ograniczenia Colormind

## Kiedy czytać ten plik

Czytaj go, gdy z jednego lub dwóch kolorów marki trzeba zaproponować pozostałe barwy identyfikacji lub interfejsu, gdy wynik jest „ładny, ale nieczytelny”, gdy zadane kolory wracają przesunięte albo gdy dobierasz model
tematyczny. Colormind zwraca pięć barw bez ról i bez wiedzy o kontraście: role i kontrast dokładasz Ty.

## Spis treści

- Jak działa program
- Role barw
- Kontrast
- Modele
- Ograniczenia
- Dalsze kroki

## Jak działa program

`colormind KOLOR [KOLOR2 …] [-m MODEL] [-n N] [--png PLIK] [--json] [--modele]`. Paleta ma pięć miejsc: podane kolory zajmują swoje pozycje, `-` oznacza miejsce do dobrania przez sieć
(`colormind '#12112a' - - '#6d5ce8' -`). Sieć neuronowa działa przez publiczne API po HTTP, bez klucza i bez gwarancji dostępności. Wynik jest losowy: `-n 3` daje trzy propozycje. `--json` zwraca tablicę
(przy `-n` tablicę tablic), `--png` próbnik z pięcioma swatchami po 160×160 px (jeden wiersz na propozycję, np. 800×320 dla `-n 2`).

## Role barw

Dobra paleta ma podział ról: tło jasne albo ciemne, tekst, akcent, neutralny, barwa wspierająca. Colormind ich nie nadaje, więc przypisz je samodzielnie: ciemniejsza i najjaśniejsza barwa to kandydaci na tło i tekst,
barwa marki to akcent, pozostałe służą jako neutralne i wspierające. Zadany kolor wraca przesunięty (`#6d5ce8` jako `#7464e4`, `#6260de`, `#675dec`), więc w gotowej palecie podmień go na dokładną barwę marki;
`scripts/paleta-z-kontrastem.py` robi to automatycznie.

## Kontrast

Pary używane do tekstu muszą spełniać WCAG: co najmniej 4,5:1 dla tekstu zwykłego i 3:1 dla tekstu dużego oraz elementów interfejsu. Piątka barw „na oko” często nie przechodzi: w próbach akcent `#6d5ce8` ma 4,83:1 z bielą,
a pary między barwami środkowymi bywają poniżej 2:1 (tylko dekoracja). Gdy akcent nie przechodzi 4,5:1, przyciemnij go (`pastel darken 0.1`) i sprawdź ponownie; wygeneruj kilka wariantów (`-n 5`)
i wybierz ten, w którym najwięcej barw przechodzi AA. Skrypt paczki wybiera wariant automatycznie i kończy się kodem 1, gdy sam akcent marki nie przechodzi progu.

## Modele

`colormind --modele` wypisuje dostępne modele: `ui` (interfejsy, domyślny), `default` (ogólny) oraz modele tematyczne wytrenowane na paletach konkretnych gier i estetyk (np. `flame_photography`, `paper_mario`,
`metroid_fusion`, `castlevania`); lista zmienia się po stronie usługi. Nieznany model kończy się śladem Pythona (`JSONDecodeError`), bo skrypt nie waliduje odpowiedzi. Model tematyczny ma sens przy projekcie o wyraźnym klimacie.

## Ograniczenia

- Zły format koloru (`nie-kolor`) daje surowy ślad `ValueError: invalid literal for int() with base 16` zamiast czytelnego komunikatu: waliduj wzorzec `^#?[0-9a-fA-F]{6}$` przed wywołaniem
  (`scripts/paleta-z-kontrastem.py` to robi).
- Usługa jest publiczna, po HTTP i bez gwarancji dostępności: brak sieci kończy się błędem; wynik jest losowy, więc zapisz wybraną paletę razem z projektem.
- Nie używaj do palety wyciągniętej z konkretnego zdjęcia lub logo (`okolors`, `magick`), skal tonalnych i tokenów (`pastel`, `okolors`), kontrastu dostępności (`apca-kontrast`).

## Dalsze kroki

Wybraną paletę zapisz jako tokeny `color.brand.*` (`style-dictionary`), próbnik PNG wstaw do dokumentu marki, a kontrast tekstu na tłach sprawdź programem `apca-kontrast`. Paleta z rzeczywistego zdjęcia lub logo:
`okolors`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colormind` · danaco-id-0542 · plik `references/dobor-palety.md`
