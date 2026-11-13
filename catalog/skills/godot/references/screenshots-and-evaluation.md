---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/screenshots-and-evaluation.md
temat: "Zrzuty stanów gry pod Xvfb, pomiar i ocena wzrokiem z progami"
---

# Zrzuty stanów gry, pomiar i ocena wzrokiem

Kiedy czytać ten plik: po każdej zmianie wyglądu gry i przed oddaniem. Model, który nie obejrzał zrzutu, oddaje
wynik na ślepo: kod wyjścia 0 mówi, że silnik się uruchomił, nie że gracz coś widzi. Zdarzało się (10.10.2026), że
gracz wychodził poza arenę, bo obszar ruchu różnił się od narysowanej ramki, a poświata była zbyt słaba na ciemnym
tle; żaden test logiki tego nie pokazał, zrzut tak.

## Spis treści

1. Jak powstaje zrzut
2. Plan sekwencji
3. Pomiar: `scripts/ocena-zrzutu.py`
4. Osiem pytań do zrzutu
5. Film z rozgrywki
6. Czego pomiar nie powie
7. Błąd wyglądający jak sukces

## 1. Jak powstaje zrzut

Renderer OpenGL na CPU (Mesa llvmpipe) pod `xvfb-run`, bez `--headless` (atrapa nie rysuje). Projekt musi mieć
`renderer/rendering_method="gl_compatibility"`, inaczej pierwsza klatka 3D nie kończy się. Zrzut sekwencji uruchamia
scenę, wstrzykuje akcje wejścia w zadanych klatkach i zapisuje PNG z tekstury okna:

```bash
bash $SKILL_DIR/scripts/zrzut-sekwencji.sh res://sceny/plansza.tscn zrzuty/gra "30:-;120:ruch_prawo+ruch_gora;200:x30;330:-"
```

Stały krok czasu (`--fixed-fps 30`) czyni klatkę N chwilą N/30 s gry niezależnie od obciążenia serwera: ten sam plan
daje ten sam obraz (przy ustalonym ziarnie losowania). Przebieg 4 zrzutów trwa 6 s.

## 2. Plan sekwencji

Plan to lista `klatka:akcje` rozdzielona średnikami. Akcje łączy się plusem; `-` zwalnia wszystkie; `xN` ustawia
`Engine.time_scale` (przewijanie czasu: `x30` przeleci rundę 45 s w kilkadziesiąt klatek). Zrzut powstaje po zastosowaniu
akcji, więc efekt ruchu widać dopiero w kolejnych klatkach: zrzut tuż po wciśnięciu pokazuje jeszcze pozycję wyjściową.

Zestaw minimalny stanów (każdy obejrzyj):

| Stan | Plan | Co sprawdzasz |
|---|---|---|
| start | `20:-` | cel i sterowanie widoczne, brak śmieci, pełna hierarchia |
| ruch | `60:ruch_prawo;120:-` | postać i poświata w innym miejscu, granice obszaru |
| nagroda | ruch do obiektu, zrzut tuż po zbiorze | mnożnik, zmiana wyniku |
| koniec | `20:x30;120:-` | panel końca, fokus na przycisku, wynik w akcencie |
| pusty | scena bez obiektów | czy układ nie wygląda na zepsuty |

## 3. Pomiar: `scripts/ocena-zrzutu.py`

```bash
python-ocena $SKILL_DIR/scripts/ocena-zrzutu.py zrzuty/gra-0200.png \
  --region wynik=50,30,200,80 --region czas=1100,30,170,80 --region przycisk=500,390,280,60
```

Dla całego zrzutu i każdego regionu wypisuje kontrast WCAG (tło = mediana koloru, pierwszy plan = średnia 2% pikseli
najdalszych od tła), udział pikseli różnych od tła i średnią jasność; `--porownaj inny.png` podaje średnią różnicę
dwóch zrzutów (regresja po zmianie). Kod wyjścia 1, gdy kontrast regionu jest poniżej 4,5 albo zrzut jest prawie pusty
(mniej niż 0,5% pikseli różnych od tła). Wartości zmierzone na Latarniku (1280x720): wynik 10,4, czas 7,56 (na poświacie),
przycisk 10,4; jasność całego kadru 0,018–0,042 (ciemny motyw), udział treści 0,12–0,22.

| Pomiar | Próg | Przy przekroczeniu |
|---|---|---|
| kontrast tekstu | co najmniej 4,5 (duży 3,0) | rozjaśnij tekst albo przyciemnij tło pod nim |
| udział treści w kadrze rozgrywki | od 0,05 | pusty kadr: obiekty poza ekranem, zła kamera, scena się nie wczytała |
| jasność ciemnego kadru | poniżej 0,05 | tło zbyt jasne: światło nie ma czym błyszczeć |
| różnica dwóch zrzutów tego samego stanu | poniżej 0,01 | nieoczekiwana zmiana wyglądu po poprawce |

## 4. Osiem pytań do zrzutu

Odpowiedz na piśmie, na zrzutach obejrzanych (Read), zanim ocenisz wynik:

1. Co jest bohaterem kadru i czy oko trafia tam w pół sekundy?
2. Czy hierarchia tekstu jest czytelna: jedna liczba najważniejsza, podpisy małe i przygaszone?
3. Czy paleta ma tło, jeden akcent główny i jeden pomocniczy, a nic poza tym?
4. Czy obiekty do zebrania i przeszkody da się odróżnić od tła i od siebie bez koloru?
5. Czy odstępy od krawędzi są jednakowe, a elementy wyrównane do wspólnych osi?
6. Czy każdy stan (start, nagroda, koniec) ma zrzut i czy wygląda na zamierzony?
7. Czy kadr pokazuje ideę z karty gry (światło jako postać, ciemność jako plansza) bez podpisu?
8. Co banalnego zostało (domyślny motyw, szary panel, nieuzasadniona obwódka)?

Odpowiedź „nie” na pytania 1, 3 lub 7 oznacza poprawkę koncepcji, nie suwaków. Najwyżej trzy obroty poprawek
jednej wady.

## 5. Film z rozgrywki

Ten sam plan z nagraniem całego przebiegu: `FILM=rozgrywka.avi bash $SKILL_DIR/scripts/zrzut-sekwencji.sh ...`
(Motion JPEG, 30 kl./s). Klatki do przeglądu i przekodowanie MP4 robi `ffmpeg9`
(`ffmpeg9 -i rozgrywka.avi -vf "select='eq(n,10)+eq(n,100)+eq(n,150)',scale=640:-1,tile=3x1" -frames:v 1 arkusz.png`
składa trzy klatki w arkusz, `ffmpeg9 -i rozgrywka.avi -c:v libx264 -pix_fmt yuv420p rozgrywka.mp4` robi film dla
przeglądarek). Film pokazuje to, czego zrzut nie: rytm ruchu, miganie, przyspieszenie i hamowanie.

## 6. Czego pomiar nie powie

Pomiar nie ocenia idei, hierarchii ani charakteru; „zero błędów” nie znaczy „dobry ekran”. Nie mierzy też płynności:
llvmpipe na CPU jest wolniejszy niż karta graficzna, więc liczby klatek na sekundę z serwera nie podajesz jako
wyniku gry. Ocena wygody sterowania wymaga człowieka; sprawdzasz, że akcje działają (testy) i że ruch ma
przyspieszenie.

## 7. Błąd wyglądający jak sukces

Ekran z komunikatem błędu ma kontrast i udział treści jak zwykły ekran. Przykład z eksportu Web z wątkami serwowanego
bez nagłówków COOP i COEP: pomiar zwraca `ok`, a zrzut pokazuje logo silnika i napis o braku
`Cross-Origin Isolation` i `SharedArrayBuffer`. Dlatego każdy zrzut eksportu **oglądasz**, a w teście Web sprawdzasz,
że na ekranie jest akcent gry (np. barwa bursztynowa gracza) i brak napisu `Error`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/screenshots-and-evaluation.md`
