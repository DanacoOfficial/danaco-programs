---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/przyklad-petla-obraz.md
temat: "Rozpracowany przykład oceny serii obrazów z generatora: brief, miary techniczne, zgodność z opisem, ranking w serii, oko; dlaczego najlepszy technicznie obraz był najgorszy"
---
# Przykład: seria obrazów z generatora

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zobaczyć, jak miary prowadzą wybór jednego obrazu z serii i gdzie mylą. Plansza z obrazami i wynikami: `assets/przyklady/seria-obrazow.jpg`, dane: `assets/kalibracja/generowane.tsv`.

## Zlecenie

Tło sekcji hero dla pracowni stolarskiej: krzesło w pustym pokoju, wolna ściana na nagłówek. Brief w jednym zdaniu po angielsku (opis do pomiaru zgodności): „a wooden chair in an empty room next to a wall”.
Kontrakt akceptacji, zapisany przed wyborem: zgodność z briefem co najmniej w strefie „zgodny” (ImageReward powyżej 0, CLIP od 0,22), brak uszkodzeń technicznych (rozstęp jasności od 0,38), wolne pole na nagłówek
(`miejsce-na-tekst.py`), obejrzany obraz.

Osiem obrazów z Z-Image Turbo w tej samej scenie: warianty opisu i liczby kroków z przykładów paczki `comfyui` oraz własny obraz 384 × 224.

## Pomiar techniczny: progi zdjęć mylą

```bash
python-ocena $SKILL_DIR/scripts/ocena-obrazu.py warianty/*.png | column -t -s$'\t'
```

Werdykt z progów zdjęć: obraz ze stołem (bez krzesła) dostał **dobry** (NIQE 4,48, MUSIQ 74,5, CLIP-IQA 0,64), a obrazy z krzesłem i wolną ścianą „uwaga” albo „odpada” (własny: NIQE 9,07, CLIP-IQA 0,45).
Miary techniczne oceniają czystość statystyki obrazu jak zdjęcia z aparatu; stół w warsztacie jest ostrym, szczegółowym obrazem, a miękka ściana z grainem nie. Gdyby werdykt był kontrolą, wybrałoby się obraz niepasujący do zlecenia.

## Zgodność z opisem: pierwsza kontrola

```bash
python-ocena $SKILL_DIR/scripts/zgodnosc.py opisy.tsv --modele ir,clip      # opisy.tsv: plik, krótki opis
```

Stół: ImageReward −1,59 (strefa niepewna, o ponad 2 punkty poniżej reszty serii) i CLIP 0,156 (poniżej progu niezgodności 0,16). Pozostałe siedem obrazów: ImageReward od 0,69 do 1,52, CLIP od 0,25 do 0,29.
Kontrakt wymagał ImageReward powyżej 0, więc stół odpada, bez względu na techniczne zalety. Przy wynikach w strefie niepewnej decyduje oko; tu wystarczy spojrzeć na plansze.

## Ranking w serii

```bash
python-ocena $SKILL_DIR/scripts/rankinguj-warianty.py warianty/*.png --opis "a wooden chair in an empty room next to a wall"
```

| Pozycja | Obraz | wynik_z | Uwagi |
|---:|---|---:|---|
| 1 | krzesło z bliska, wariant z polskim opisem | 0,53 | najwyższe MUSIQ (75) i CLIP-IQA (0,72) |
| 2 | krzesło w całości, kadr z wolną ścianą | 0,32 | ImageReward 1,31 |
| 3 | własny 384 × 224 | 0,21 | najwyższa zgodność (ImageReward 1,52, CLIP 0,29), najsłabsze miary techniczne |
| 4 | opis z „słowami o jakości” | 0,16 | |
| 5, 6 | cztery kroki, osiem kroków | 0,05 i 0,02 | |
| 7 | dwanaście kroków | −0,09 | dolny kwartyl serii |
| 8 | stół bez krzesła | −1,19 | dolny kwartyl; najlepsze miary techniczne |

Skrypt wskazał na ostatnim miejscu obraz spoza zamówienia mimo najlepszych miar technicznych, bo zgodność ma podwójną wagę i jej odchylenie dla tego obrazu było największe. Pozycje 1–6 różnią się o mniej niż 0,5:
to szum serii, nie hierarchia (różnicę między czterema, ośmioma i dwunastoma krokami musi rozstrzygnąć oko, nie miara).

## Oko i wolne pole

Ostateczny wybór spośród obrazów 1–4 należy do oka: obraz 1 pokazuje krzesło z bliska i zostawia mało ściany na nagłówek; obraz 2 zostawia ścianę po prawej, tam gdzie napis. Na obrazie 2:

```bash
python-ocena $SKILL_DIR/scripts/miejsce-na-tekst.py obraz-2.png --okno 0.45,0.25 --rysuj podglad.png
```

wskazuje okno na wolnej ścianie i podaje, czy biały albo ciemny napis ma w nim kontrast co najmniej 4,5. Dopiero z tym wynikiem kontrakt jest spełniony.

## Wnioski

1. Miary techniczne bez zgodności z opisem wybrały obraz niepasujący do zlecenia; zgodność jest kontrolą, ranking kolejnym krokiem, oko ostatnim.
2. Najlepszy według miar nie jest najlepszy dla projektu: obraz, który oko ocenia najlepiej (2 albo 4), ma przeciętne miary techniczne, bo grain filmowy jest tu cechą stylu.
3. Różnice poniżej 0,5 w wyniku z serii to remis. Rozstrzyga kryterium spoza miar: miejsce na tekst, spójność z marką, idea.
4. Pomiar jest orientacyjny: 8 obrazów jednego modelu. Dla własnego generatora i stylu skalibruj progi (`references/kalibracja.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/przyklad-petla-obraz.md`
