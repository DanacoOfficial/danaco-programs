---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/framing-and-composition.md
temat: "Przycięcie do kompozycji: trójpodział, punkt zainteresowania, proporcje, strefy bezpieczne"
---
# Kadr i kompozycja

Kiedy czytać ten plik: musisz zmienić proporcje obrazu (16:9, 1:1, 4:5, 9:16) bez ucięcia tego, co w nim ważne, albo ocenić, czy kadr jest dobry.

## Co robi dobry kadr

1. **Najpierw punkt zainteresowania, potem okno.** Punkt to to, na co patrzy widz: twarz (oczy), produkt, horyzont w pejzażu. Okno kadru układasz wokół punktu, a nie odwrotnie.
2. **Trójpodział.** Dziel kadr dwiema liniami poziomymi i dwiema pionowymi w 1/3 i 2/3. Punkt zainteresowania na przecięciu (albo na linii) daje wrażenie ruchu i oddechu; punkt w środku daje spokój i statyczność, ale zwykle jest wyborem „bo tak wyszło”. Reguła jest punktem wyjścia, nie prawem: symetria (architektura, odbicia) łamie ją celowo.
3. **Kierunek spojrzenia i ruchu:** zostaw więcej miejsca przed osobą niż za nią.
4. **Horyzont:** na linii 1/3 od dołu (dominuje niebo) albo 1/3 od góry (dominuje pierwszy plan), nigdy w połowie, chyba że to odbicie.
5. **Margines na tekst:** jeśli na obrazie ma stanąć napis, zaplanuj wolne pole (niebo, ściana, rozmycie) przed kadrem, a nie po nim. Wolne pole znajdziesz miarą w `python-ocena` (`miejsce-na-tekst.py`).
6. **Nie ucinaj w stawach** (nadgarstki, kolana, szyja) i nie dotykaj krawędzią ważnego obiektu: albo ucięty wyraźnie, albo z oddechem.

## Skrypt `scripts/kadruj-trojpodzial.sh`

```bash
bash $SKILL_DIR/scripts/kadruj-trojpodzial.sh zdjecie.jpg kadr.jpg 16:9           # punkt wyliczony
bash $SKILL_DIR/scripts/kadruj-trojpodzial.sh zdjecie.jpg kadr.jpg 4:5 62 40       # punkt ręcznie: 62% szer., 40% wys.
```

Skrypt liczy punkt jako środek ciężkości lokalnego kontrastu i nasycenia (mapa 64 px), wybiera największe okno o zadanych proporcjach i przesuwa je tak, by punkt padł na najbliższe przecięcie trójpodziału w granicach obrazu. Drukuje punkt, okno i odchyłkę od przecięcia (cel: poniżej 6%).

Granice metody (zmierzone na zdjęciach z `zasoby/zdjecia`): przy jednym wyraźnym obiekcie punkt trafia w obiekt; przy rozproszonej scenie i przy dużej jednolitej plamie (niebo, woda) środek ciężkości ciąży ku środkowi kadru. Dlatego po pierwszym kadrze **obejrzyj wynik** i, jeśli obiekt jest gdzie indziej, podaj punkt ręcznie. Gdy jedna oś nie ma luzu (np. kadr 4:5 z pionowego zdjęcia 4:5), trójpodział zadziała tylko na drugiej osi, a skrypt liczy odchyłkę tylko tam, gdzie ma luz.

Dokładniejszą od kontrastu mapę uwagi widza (model UNISAL) daje `python-ocena` (`references/mapa-uwagi.md`): najjaśniejsze miejsce mapy odczytaj jako procent szerokości i wysokości i podaj skryptowi jako ostatnie dwa argumenty.

## Proporcje i ich zastosowanie

| Proporcje | Zastosowanie | Uwaga |
|---|---|---|
| 1,91:1 (1200×630) | podgląd linku (OG) | tekst duży, podgląd bywa 500 px |
| 16:9 | strona (hero), wideo, miniatura YouTube | |
| 4:3 i 3:2 | zdjęcie w tekście, aparat | |
| 1:1 | Instagram, awatar | |
| 4:5 | Instagram pion | największa powierzchnia w feedzie |
| 9:16 | story, Reels, TikTok | górne 250 px i dolne 340 px zajmuje interfejs |
| 2:3 | pocztówka, okładka | |

## Kadr w ImageMagick: pułapki

- `-resize 1080x1080^ -gravity center -extent 1080x1080`: wypełnienie i kadr środkiem. `^` oznacza „co najmniej tyle”, bez niego obraz zostanie zmieszczony i `-extent` dopełni pasami.
- `-gravity` działa na kolejne operacje; po użyciu przy `-extent` ustaw `-gravity` znowu przed `-composite`, jeśli chcesz inną kotwicę.
- `-crop WxH+X+Y +repage`: `+repage` obowiązkowe.
- `-trim` obcina jednolite obrzeża według koloru rogu; na zdjęciach z winietą wytnie za dużo. Użyj `-fuzz 3% -trim`.
- Współrzędne `+X+Y` liczone są od lewego górnego rogu, po `-auto-orient`.

## Test po kadrze

1. Czy punkt zainteresowania jest widoczny i nieucięty? (obejrzyj `Read`)
2. Czy nie ma obcego obiektu przy krawędzi (łokieć, gałąź), który przyciąga wzrok?
3. Czy po zmniejszeniu do 400 px kadr nadal „czyta się” (arkusz w `contact-sheets-and-visual-review.md`)?

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/framing-and-composition.md`
