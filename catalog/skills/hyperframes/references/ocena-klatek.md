---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/ocena-klatek.md
temat: "Ocena klatek i rytmu: arkusz do obejrzenia, ocena-ruchu.py, python-ocena na klatce kluczowej, progi zmierzone na szablonie, wybór wariantu"
---

# Ocena klatek i rytmu

## Kiedy czytać ten plik

Czytaj po wyrenderowaniu próbek (`scripts/warianty.sh`) i przed pełnym renderem. Ocena ma dwie części i obie
są obowiązkowe: **wzrok** (Read na arkuszu PNG) oraz **pomiar** (`ocena-ruchu.py`, `python-ocena`). Pomiar nie
zastępuje oglądania: nie widzi pomysłu, a wzrok nie widzi dziury w rytmie na osi czasu.

## 1. Wzrok: co oglądać i jak

`warianty.sh` zapisuje `arkusz-N.png`: klatki co 0,5 s w jednym rzędzie (480 px na klatkę). Otwórz każdy narzędziem
Read i odpowiedz na pięć pytań, zanim spojrzysz na liczby:

1. Czy w klatce kulminacyjnej widać przekaz bez czytania drobnego tekstu?
2. Czy polskie znaki (ą, ć, ę, ł, ń, ó, ś, ź, ż) są pełne i nieucięte? Powiększ klatkę (`hyperframes snapshot --zoom`
   albo `ffmpeg -ss 2.4 -i w-0.mp4 -frames:v 1 klatka.png` i Read na pełnej klatce).
3. Czy końcowy stan jest czytelny jako nieruchomy kadr (miniatura)? Wariant, który kończy przygaszony
   (np. tekst w połowie szarości), jest wadą kompozycji, nie ruchem.
4. Czy kolejne klatki różnią się ruchem, który ma sens, czy jest to ten sam kadr z przesuniętym tekstem?
5. Czy kolor i światło wynikają z marki, czy z domyślnego „neonu na ciemnym”?

Wada widoczna na arkuszu poprawiana jest przed jakimkolwiek pomiarem. Przykład z pomiaru szablonu: pierwszy
wariant tytułu (przesuw światła) kończył przygaszony szary, bo gradient w stanie końcowym pokazywał ciemny koniec
(poprawka: gradient z jasnym stanem końcowym). Szare lub białe kafle na początku arkusza kierunków b i c to
zamierzony błysk na uderzeniu, nie błąd renderu; sprawdź tylko, czy kolejna klatka jest już czysta.

## 2. Pomiar rytmu: `ocena-ruchu.py`

```bash
python-ocena $SKILL_DIR/scripts/ocena-ruchu.py w-0.mp4 w-1.mp4 w-2.mp4 film.mp4 --krzywa
```

Kolumny: czas, `aktywnosc_srednia` (średnia różnica jasności sąsiednich klatek, 0–255), `zmiennosc_rytmu` (odchylenie
krzywej aktywności na sekundę podzielone przez średnią), `najdluzsza_martwa_s`, `czern_proc` (klatki puste, nie
„ciemne”: tekst na czerni jest treścią), `kontrast_max`.

Progi (próby na szablonie `zwiastun-30s.html` i próbkach tytułu, draft 1080p):

| Miara | Próg | Zmierzone |
|---|---|---|
| `zmiennosc_rytmu` (film od 8 s) | co najmniej 0,6 | zwiastun 30 s: 1,74; film bez ruchu (stały kadr 10 s): 0,00 |
| `najdluzsza_martwa_s` | najwyżej 3,0 | zwiastun: 0,0; tytuł w kierunku a: 0,3; kierunek c: 1,6 |
| `czern_proc` | najwyżej 35 | zwiastun: 15 (otwarcie, cięcia, pauza); próbki tytułu 10–13 |
| `kontrast_max` | co najmniej 140 | wszystkie próbki 235–248; kadr szary (0x20): 0 |

Jak czytać krzywą (`--krzywa`, aktywność na sekundę): w zwiastunie ma kształt „cisza, narastanie, szczyty, cisza,
punkt kulminacyjny”: 0,1–1,8 w zdaniach, 13–19 w uderzeniach, 0,1 w pauzie, 0,6–0,9 w tytule i planszy końcowej.
Krzywa płaska, bez szczytów, to „slajdy”; krzywa z szczytami w pauzie oznacza ruch tam, gdzie miała być cisza.
Próbka 3 s nie ma oceny rytmu (za krótka); różnica aktywności między kierunkami (kierunek a: 0,32, b: 4,8,
c: 10,6) mówi, jak „głośny” jest kierunek: dobierz do charakteru filmu, nie do najwyższej liczby.

## 3. Klatka kluczowa w `python-ocena`

Klatkę kulminacyjną (tytuł, uderzenie) wydobądź i oceń skryptami paczki `python-ocena`; dla grafiki ruchomej
wartościowe są dwa:

```bash
ffmpeg -nostdin -v error -y -ss 2.4 -i w-0.mp4 -frames:v 1 klatka.png
python-ocena $SKILL_DIR/../python-ocena/scripts/kontrast-napisu.py klatka.png 400,480,1120,160
python-ocena $SKILL_DIR/../python-ocena/scripts/miejsce-na-tekst.py klatka.png --ile 1
```

Pierwszy mierzy kontrast napisu z tłem (próg 3,0 dla nagłówka od 24 px; tytuł w zwiastunie ma ponad 15). Drugi
wskazuje, gdzie w kadrze jest spokojnie, a gdzie wzrok widza trafia: tytuł ma leżeć tam, gdzie mapa uwagi
jest najjaśniejsza, a nie w rogu. Miar jakości zdjęć (NIQE, MUSIQ) i estetyki nie stosuj do klatek
grafiki ruchomej: mierzą fotografie i nie znają typografii (zob. pułapki w paczce `python-ocena`).

## 4. Wybór wariantu

Zapisz w notatkach tabelę: kierunek, przekaz (jedno zdanie), ocena wzrokiem (wady), pomiar. Wybierz kierunek,
który (1) nie ma wady kompozycyjnej, (2) przechodzi progi i (3) najlepiej niesie przekaz z karty koncepcji.
Remis rozstrzyga przekaz, nie liczba. Gdy żaden kierunek nie przechodzi, popraw **jedną** wadę najważniejszego i
powtórz próbkę, zamiast przebudowywać wszystko: po dwóch iteracjach bez poprawy wróć do koncepcji, bo problem leży
w pomyśle, nie w wykonaniu.

## 5. Pełny film: kontrola końcowa

Po pełnym renderze: arkusz co 2 s (`fps=1/2,scale=480:-1,tile=5x3`), `ocena-ruchu.py --krzywa`, `ffprobe`
(liczba klatek = fps razy sekundy) i lista z `kontrola-wyniku.md`. Pomiary tego pliku wykonano na serwerze z
obciążeniem powyżej 80: próbka 3 s w `draft` renderuje się w 2–3 s, a 30-sekundowy zwiastun w ok. 2,5 min.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/ocena-klatek.md`
