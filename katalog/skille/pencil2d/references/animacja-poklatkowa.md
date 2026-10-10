---
skill: pencil2d
danaco-id: danaco-id-1151
program: pencil2d
plik: references/animacja-poklatkowa.md
temat: "Animacja poklatkowa: kierunki ruchu różniące się ideą, rytm i odstępy, przytrzymanie, kryteria oceny"
---

# Animacja poklatkowa

## Kiedy czytać ten plik

Czytaj przed rysowaniem lub generowaniem klatek, gdy ruch wygląda mechanicznie, gdy trzeba wybrać pomysł na animację albo
ocenić gotowy film.

## Kierunki różniące się ideą

| Idea | Jak się objawia w klatkach | Przykład |
|---|---|---|
| ruch fizyczny | odstępy rosną przy spadaniu i maleją przy wznoszeniu; ściśnięcie przy uderzeniu | piłka, kropla, upadek logo |
| ruch charakterowy | przygotowanie przed ruchem, przesada, przytrzymanie pozy | postać, znak „wchodzi” i się rozgląda |
| ruch kamery nad rysunkiem | rysunek stoi, zmienia się kadr: najazd, przejazd, obrót | planszowa ilustracja, krajobraz, plansza tytułowa |

Różnica wynika z idei, nie ze stylu rysunku: ta sama piłka może spadać fizycznie albo wahać się charakterowo.
`scripts/klatki-pilki.py` pokazuje ruch fizyczny (odstępy rosną, piłka się spłaszcza w styku).

## Rytm i odstępy

| Ustawienie | Efekt |
|---|---|
| 12 kl./s, nowy rysunek co klatkę | płynny ruch, dużo pracy |
| 12 kl./s, nowy rysunek co 2 klatki (na dwójki) | klasyczny rytm, 6 pozycji na sekundę |
| przytrzymanie pozy 4–8 klatek | akcent, „zawieszenie” |
| 24 kl./s | wideo i strony; wymaga dwa razy więcej pozycji albo interpolacji |

- Odstęp między kolejnymi pozycjami zmienia się, nie stoi: wolno na początku i końcu ruchu, szybko w środku.
- Przytrzymanie robisz bez rysowania: klatka kluczowa trwa do następnej (`NNNN.png` o dalszym numerze).
- Zapętlenie: pierwsza i ostatnia poza mają być sąsiednimi pozami cyklu, nie tą samą klatką dwa razy.

## Kryteria oceny

1. Siatka klatek (`ffmpeg … tile`) pokazuje zmienne odstępy, nie równą linię punktów.
2. Ruch zaczyna się i kończy przytrzymaniem albo zwolnieniem, nie ucina się.
3. Kamera, jeśli się porusza, nie odsłania pustego pola (`--widok` mniejszy niż klatki).
4. Liczba klatek i klatkaż zgadzają się z zamówieniem (`eksport.sh` wypisuje je po eksporcie).
5. Do wgrania na stronę: MP4 H.264 yuv420p lub GIF o rozsądnej wadze; nakładka z alfą jako webm VP9.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pencil2d` · danaco-id-1151 · plik `references/animacja-poklatkowa.md`
