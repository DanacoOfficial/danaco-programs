---
skill: scena-wideo
danaco-id: danaco-id-1168
program: scena-wideo
plik: references/koncepcje-i-jakosc.md
temat: "Kierunki ruchu różniące się ideą, kolor i poświata, kryteria oceny, rozmiary i czasy renderu scen"
---

# Koncepcje i jakość

## Kiedy czytać ten plik

Czytaj na początku zadania, gdy trzeba wybrać pomysł na tło, oraz przy ocenie wyniku i doborze rozmiaru.

## Kierunki różniące się ideą

| Idea | Scena | Dla jakiej marki | Wariant, który to zmienia |
|---|---|---|---|
| precyzja: jedno ciało, jeden ruch | `torus` | technologia, finanse, medycyna | zmień bryłę (kula, ikosaedr, własny model), `obroty` 1–2 |
| społeczność, ruch wielu małych | `czastki` | platformy, sieci, usługi dla wielu | `ilosc` 800–6000, `wielkosc`, dwa barwy w gradiencie |
| spokój, głębia, horyzont | `fale` | zdrowie, turystyka, finanse długoterminowe | `amplituda` 0,2–0,8, `fale` 2–5, jedna barwa |

Różnica ma wynikać z idei, nie z koloru: ta sama scena w innej barwie to wciąż ten sam pomysł. Zmieniaj
kształt ruchu, gęstość i rytm, a dopiero potem barwy marki.

## Kolor i poświata

- Tło ciemne i nasycone, jeden jasny akcent i jeden pomocniczy; trzy barwy w scenie rozbijają obraz.
- `poswiata` 1–2,5 dla ciemnego tła; 0,5–1 przy jaśniejszym tle; ponad 2,5 obraz traci kontrast.
- Cząstki i punkty z mieszaniem addytywnym sumują jasność tam, gdzie się nakładają; przy dużej `ilosc` zmniejsz `wielkosc`
  albo `poswiata`, inaczej środek rozjaśni się do bieli.
- Tekst na tle: kontrast co najmniej 4,5:1 w miejscu napisu, sprawdź na klatce `kadr.png` i na klatce ze środka filmu.

## Kryteria oceny wyniku

1. `scena.sh` kończy się `petla-ok` (dla tła odtwarzanego w kółko).
2. Siatka klatek (`siatka-klatek.sh`, 6 klatek) pokazuje ruch na całej długości, bez zastoju i bez skoków.
3. Obraz nie jest wybielony: najjaśniejsze miejsce ma jeszcze barwę.
4. Rozmiar pliku: tło 1920×1080 10 s zwykle 3–8 MB; więcej oznacza szum lub drobne cząstki (zmniejsz `ilosc`).
5. Na telefonie (pion 1080×1920) kompozycja nadal ma środek ciężkości: ustaw `szerokosc` i `wysokosc` pod format dostawy,
   bo kadr nie jest przycinany, tylko rysowany w zadanych proporcjach.

## Rozmiary i czasy (4 rdzenie, `nice`, 10.10.2026)

| Scena, rozmiar, czas filmu | Czas całości |
|---|---:|
| `torus` 640×360, 3 s, 24 kl./s | 5 s |
| `czastki` 640×360, 3 s | 5 s |
| `fale` 640×360, 3 s | 7 s |
| `fale` 1920×1080, 4 s, 30 kl./s | 31 s |
| `torus` 3840×2160, 1 s, 30 kl./s | 18 s |

Czas rośnie z liczbą pikseli i klatek; sceny z gęstą siatką (`fale`, `gestosc`) są wolniejsze od bryły. Kodowanie H.264
działa także w 4K. Dla dłuższych filmów renderuj w kawałkach po kilka sekund tylko wtedy, gdy ruch nie wymaga pętli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scena-wideo` · danaco-id-1168 · plik `references/koncepcje-i-jakosc.md`
