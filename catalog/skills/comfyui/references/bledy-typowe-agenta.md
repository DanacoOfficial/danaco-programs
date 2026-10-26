---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/bledy-typowe-agenta.md
temat: "Typowe błędy agenta przy generowaniu obrazów w ComfyUI na CPU i ich poprawki w układzie źle, dobrze"
---
# Błędy typowe agenta

## Kiedy czytać ten plik

Sięgnij po ten plik przed pierwszym generowaniem i przy każdej nieudanej serii. Opisane błędy wynikają z tego, że model językowy pisze prompt jak do rozmowy, a
generator obrazów działa inaczej i kosztuje minuty.

## 1. Prompt bez koncepcji

Źle: `modern professional image for a woodworking company, high quality`.
Dobrze: jedna myśl, jeden podmiot, scena z kadrem, światłem i wolnym miejscem na tekst (`references/koncepcja-obrazu.md`).
Dowód: ten sam brief dał pospolity stół w warsztacie bez koncepcji, a z ideą i kadrem kompletny baner z miejscem na nagłówek.

## 2. Słowa o jakości zamiast opisu sceny

Źle: `…, masterpiece, best quality, ultra detailed, 8k, trending on artstation, award-winning`.
Dobrze: aparat, obiektyw, światło, materiał (`35mm photograph, soft window light, matte plaster`).
Dowód (to samo ziarno): dopisanie takich słów nie zwiększyło ostrości (wariancja laplasjanu 28,4 wobec 34,9) i zmieniło kompozycję na inną, bez poprawy
jakości; model Z-Image Turbo nie potrzebuje zaklęć, bo opis sceny jest tym, co czyta enkoder.

## 3. Pierwsza generacja jako finał

Źle: od razu 1024 px i jedno ziarno, wynik „coś pokazał”.
Dobrze: 4 kierunki × 2 ziarna w 576 × 320, plansza, wybór, dopiero potem dopracowanie. Szkic to 3 minuty, finał 10; zła koncepcja w finale to stracona godzina.

## 4. Zmiana wielu rzeczy naraz

Źle: nowy prompt, nowe ziarno i nowy rozmiar w jednej próbie. Nie wiesz, co zadziałało.
Dobrze: to samo ziarno, jedna zmiana (kadr, światło albo jedno słowo), porównanie obok siebie.

## 5. Zmiana rozmiaru zamiast powiększenia

Źle: „zrobię finał w większym rozmiarze z tym samym ziarnem”. Zmierzono: to samo ziarno przy innym rozmiarze daje inną scenę (RMSE 12,3%).
Dobrze: wybrany szkic powiększ `magick -resize` i dopracuj `img2img` z `denoise` 0,3–0,45 (`references/powiekszanie-i-img2img.md`).

## 6. Wysoki denoise do zmiany koloru

Źle: `denoise` 0,85, żeby krzesło z brzozy stało się orzechowe. Model dorysował tapicerowane siedzisko (zmiana projektu).
Dobrze: maska i korekta barwy w `magick`, albo render 3D z podmianą materiału; `denoise` 0,6 zachowuje projekt, ale prawie nie zmienia barwy.

## 7. Oczekiwanie na `completed`

Źle: pętla czeka na `status.completed == true`; po błędzie wykonania nigdy się nie kończy.
Dobrze: `status.status_str` (`success` lub `error`); `scripts/comfy.py` robi to sam. `node_errors` po `POST /prompt` sprawdź od razu, po sekundach.

## 8. Dwa serwery i brak limitu wątków

Źle: drugi serwer „dla szybszej pracy” i 32 wątki torch. Każdy model zajmuje pamięć w całości, a procesor jest wspólny.
Dobrze: jeden serwer, 8 wątków (`comfy.py start --watki 8`), kolejka zadań.

## 9. Brak zapisu receptury

Źle: obraz bez promptu i ziarna; nie da się go poprawić ani odtworzyć.
Dobrze: `--receptura receptury.jsonl` lub `szkice.py`; plik trafia do klienta razem z obrazem.

## 10. Obraz AI jako dowód lub znak

Źle: wygenerowany „produkt” podany jako wierne zdjęcie albo logo z dyfuzji jako znak do rejestracji.
Dobrze: koncept ma etykietę „wizualizacja koncepcyjna”; wymiary i konstrukcja wymagają projektu lub renderu, a logo wektora w `inkscape`.

## 11. Tekst w obrazie bez kontroli

Źle: długi napis w prompcie, zaufanie, że wyszedł poprawnie. Generator myli litery, zwłaszcza polskie znaki i dłuższe napisy (wynik prób: `references/prompty.md`).
Dobrze: obraz bez tekstu, napis dołożony w `magick` lub w HTML; w obrazie tylko krótkie angielskie słowa i zawsze oglądanie w 100%.

## 12. Nie oglądanie wyniku

Źle: zgłoszenie „gotowe” po `status: success`. Sukces zadania nie oznacza dobrego obrazu.
Dobrze: obejrzenie w 100% i na miniaturze, `scripts/kontrola-obrazu.sh`, porównanie z planszą szkiców.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/bledy-typowe-agenta.md`
