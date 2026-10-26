---
skill: iopaint
danaco-id: danaco-id-0972
program: iopaint
plik: references/prawdziwe-zdjecia.md
temat: "Usuwanie obiektu z prawdziwego zdjęcia: automatyczna maska, margines, cv2 kontra lama, ocena bez wzorca, duże obrazy"
---

# Usuwanie obiektów z prawdziwych zdjęć

## Kiedy czytać ten plik

Gdy obiekt do usunięcia ma nieregularny kształt (osoba, ławka, przewód), gdy tło jest złożone
(balustrada, posadzka, liście), gdy po pierwszej próbie zostaje „duch” obiektu i gdy trzeba ocenić
wynik bez oryginału bez obiektu.

## Maska automatyczna i margines

```bash
transparent-background -s we/z.png -d tb -m base -t map -f png      # mapa obiektu pierwszego planu
vips extract_band tb/z_map.png m1.png 0
sh "$SKILL_DIR/scripts/maska-z-marginesem.sh" m1.png maski/z.png 15
iopaint run --model=lama --device=cpu --image=we/ --mask=maski/ --output=wynik/
```

Pomiar 02.10.2026, sylwetka na tle zachodu słońca, zdjęcie 960×1280:

| Margines maski | Pokrycie kadru | Wynik |
|---|---|---|
| 0 px (po konturze) | 1,47% | widoczny „duch” — obrys, włosy i cień zostały |
| 15 px | 2,65% | czysto: niebo, morze i balustrada dokończone |
| 40 px | 4,70% | czysto, ale więcej zgadywanej treści |

Maska musi zakrywać obiekt z marginesem (półcienie, rozmyte krawędzie, włosy, cień na ziemi): zacznij
od 10–20 px przy kadrze 1000–1500 px i rozszerzaj tylko, gdy zostają ślady. Prostokąt zakrywający
część obiektu zostawia resztę jako półprzezroczysty ślad — LaMa uzupełnia z otoczenia, więc resztki
przy masce „rozlewają się” do środka.

## cv2 kontra lama na złożonym tle

Ta sama maska (ławka na tle balustrady i posadzki): `cv2` rozmazał obszar w gładką plamę z
promienistymi smugami, `lama` dorysowała posadzkę i słupki balustrady w ciągłości. Czas i pamięć
(960×1280): `cv2` 6,5 s i 0,47 GB, `lama` 7,2 s i 1,0 GB z ładowaniem modelu. `cv2` służy do szybkiej
próby położenia maski, `lama` do wyniku dla klienta.

## Ocena bez wzorca

Porównanie z oryginałem nie mierzy jakości, bo oryginał zawiera usuwany obiekt. Oceniaj:
- obiekt i jego cień usunięte całkowicie;
- linie i horyzont ciągłe (balustrada, fugi, krawędzie);
- faktura spójna z otoczeniem, bez rozmazanej plamy i bez powtórzonych „łatek”;
- jasność i ziarno zgodne z resztą zdjęcia.

Wycinek obszaru maski z marginesem 50–100 px obejrzyj w 100% (`vips crop`); przy partii — `--concat`.
`magick compare -metric AE` na wycinku przed i po potwierdza tylko, że obszar przemalowano.

## Granice

- Obszar ponad 10–15% kadru albo obiekt zasłaniający unikalną treść (twarz, napis, logo w tle) —
  wynik będzie zgadywaniem; inny kadr albo retusz ręczny (`gimp`).
- Obrazy dłuższe niż 800 px w dłuższym boku są przetwarzane fragmentami (`hd_strategy=Crop`,
  `hd_strategy_crop_trigger_size=800` — pełna konfiguracja domyślna jest w dzienniku każdego `run`).
- Tryby Stable Diffusion (`prompt`, `controlnet`, `brushnet`, `powerpaint`) wymagają modeli, których
  nie ma na serwerze (`iopaint list` pokazuje tylko `lama` i `cv2`).
- `iopaint start` uruchamia edytor WWW do pracy człowieka — agent najwyżej go włącza i wyłącza.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iopaint` · danaco-id-0972 · plik `references/prawdziwe-zdjecia.md`
