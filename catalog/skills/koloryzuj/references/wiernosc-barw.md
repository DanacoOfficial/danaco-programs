---
skill: koloryzuj
danaco-id: danaco-id-0975
program: koloryzuj
plik: references/wiernosc-barw.md
temat: "Wierność barw koloryzacji DDColor: pomiar względem kolorowego wzorca, wpływ --rozmiar, typowe pomyłki i granice zastosowania"
---

# Wierność barw koloryzacji

## Kiedy czytać ten plik

Gdy trzeba zdecydować, czy koloryzacja nadaje się do danego materiału, dobrać `--rozmiar` dla
archiwum albo uczciwie opisać wynik klientowi.

## Pomiar względem wzorca (02.10.2026)

Cztery kolorowe zdjęcia 800 px zamieniono na szarość, pokolorowano i porównano z oryginałem
(`scripts/ocena-koloryzacji.py`):

| `--rozmiar` | czas (4 zdjęcia, 8 wątków) | RAM | barwność wynik / oryginał | ΔE2000 średnio |
|---|---|---|---|---|
| 256 | 4,6 s | 2,2 GB | 0,5–2,4× | 7,6–14,6 |
| 512 (domyślnie) | 8,1 s | 2,4 GB | 0,9–2,5× | 11,5–17,4 |
| 1024 | 23,0 s | 5,0 GB | 1,1–1,9× | 12,6–21,3 |
| kontrola: sama szarość | — | — | 0 | 4,1–12,3 |

Próba z 10.10.2026 (zdjęcie palmy na tle nieba, 400 px, `--rozmiar 256`): barwność 67 wobec 86
wzorca, ΔE2000 średnio 9,0 wobec 19,9 dla samej szarości, różnica jasności względem wejścia 0,09.

## Wnioski

- **Jasność zostaje nietknięta** — model zmienia tylko barwę.
- **Barwy są wiarygodne, nie prawdziwe.** Portret w niebiesko-fioletowych neonach wyszedł ciepły,
  pomarańczowy; nocny tramwaj z żółto-niebieskimi smugami — czerwono-pomarańczowy. Skóra, niebo,
  roślinność — trafnie. Błędny kolor bywa „dalej” od oryginału niż jego brak (ΔE wyższe niż dla szarości).
- **Częste przesycenie** (do 2,5× barwności oryginału). Wyższy `--rozmiar` nie poprawia wierności,
  a zwiększa czas i pamięć — do archiwów 256–512.

## Zastosowanie

Ożywienie archiwalnych zdjęć jako ilustracji z opisem „koloryzacja cyfrowa”: historia firmy, kronika,
strona „O nas”. Nie nadaje się, gdy kolor jest informacją — barwy produktu, mundury, flagi, logotypy,
dokumentacja; tam koloryzuj ręcznie według źródeł (`gimp`, `krita`). Wynik zawsze ogląda człowiek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `koloryzuj` · danaco-id-0975 · plik `references/wiernosc-barw.md`
