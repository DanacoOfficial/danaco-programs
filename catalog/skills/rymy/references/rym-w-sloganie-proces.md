---
skill: rymy
danaco-id: danaco-id-0447
program: rymy
plik: references/rym-w-sloganie-proces.md
temat: "Użycie rymów w sloganie: proces od briefu do rymu, rym niosący sens, nazwy własne i marki, techniki sloganu, integracja z rytm i copy-claimy"
---

# Rym w sloganie: proces i dobre praktyki

**Kiedy czytać ten plik.** Sięgnij po niego, gdy budujesz slogan, hasło kampanii lub nazwę produktu opartą na rymie, szukasz rymu do marki albo musisz sprawdzić, czy rym nie psuje sensu. Przykłady sprawdzono 01.10.2026.

## Proces

1. **Brief w jednym zdaniu.** Dla kogo, jaki problem, jaka obietnica, jaki dowód.
2. **Kąty komunikacji.** Korzyść, ból, wynik liczbowy, szybkość, emocja, dowód społeczny, nowość, przeciwnik, ciekawość, oszczędność.
3. **Słowa kluczowe obietnicy.** Dwa lub trzy rzeczowniki lub przymiotniki, które niosą sens.
4. **Rymy do słów kluczowych.** `rymy SŁOWO --rodzaj dokladne --limit 20`, potem `przyblizone` i `asonanse`.
5. **Złożenie wariantów.** Slogan dwuczłonowy: pierwszy człon obietnica, drugi człon rym.
6. **Ocena brzmienia.** `rytm "wariant"` lub `rytm --plik warianty.txt --sortuj`.
7. **Kontrole.** Claimy prawne, limity znaków i ton marki innymi programami.

## Rym, który niesie sens

Najlepsze rymy reklamowe łączą dwie strony obietnicy: problem i rozwiązanie, cenę i jakość, produkt i efekt.

```
rymy cena --rodzaj dokladne --min-zipf 2 --limit 20
rymy zdrowie --rodzaj dokladne --limit 20
```

- Wśród rymów do „cena” jest „ocena”, co daje hasło „Niska cena, wysoka ocena”.
- Wśród rymów do „zdrowie” jest „głowie”, co daje hasło „Zdrowie zaczyna się w głowie”.

Potem sprawdź brzmienie. Wariant „Niska cena, wysoka ocena” dostał w `rytm` 77/100: rym między członami, ale człony po 4 i 6 sylab (symetria 5/15). Wariant „Niska cena, świetna ocena” dostał 82/100, bo człony mają 4 i 5 sylab.

Na koniec `copy-claimy`: „wysoka ocena” wymaga źródła oceny.

## Rym z marką

```
rytm "Aroma – kawa jak poema" --marka Aroma
rymy aroma --rodzaj dokladne przyblizone asonanse --limit 15
```

- Wynik hasła: 61/100, „marka: jest”, brak rymu (Aroma to -oma, poema to -ema, czyli tylko asonans po akcencie).
- Słowa rymujące się z marką dają najsilniejszy efekt pamięciowy, ale nie wymuszaj rymu kosztem sensu.
- Sprawdź, czy marka stoi w miejscu akcentowanym, na początku albo na końcu frazy.

## Nazwa produktu, która się rymuje

- Użyj `rymy NAZWA --nazwy`, jeśli nazwa jest imieniem lub nazwą miejscowości.
- Dla nazw obcych użyj `--obce`.
- Nazwę, która się rymuje, oceń także wzrokiem i na głos: rym musi działać w mowie.

## Techniki z rymem

| Technika | Przykład kierunku | Narzędzie |
|---|---|---|
| Rym | „Mocna kawa, dobra sprawa” | `rymy`, `rytm` (rym między członami) |
| Aliteracja | „Kawa, która koi” | `rytm` (aliteracja) |
| Paralelizm (równe człony) | „Mały łyk, wielki smak” | `rytm` (symetria) |
| Antyteza | „Zamiast hałasu — cisza 39 dB” | synonimy (antonimy) |
| Gra frazeologizmem | „Wykładamy kawę na ławę” | kolokacje z frazeologią |

## Zasady rzemiosła

- Slogan marki ma 2–6 słów i najwyżej 12 sylab.
- Wystarczy jeden środek brzmieniowy.
- Rym nie może zaciemniać oferty.
- Czytaj na głos: `rytm` pokaże zderzenia akcentów.
- Każdy finalista przechodzi `copy-claimy`.

## Integracja z innymi programami

| Program | Zastosowanie |
|---|---|
| `rytm` | ocena brzmienia i regularności wariantów |
| `copy-naglowki` | ranking nagłówków pod kanał |
| `synonimy` | słowo o innej liczbie sylab, by wyrównać rytm |
| `copy-claimy` | ocena prawna haseł |
| `copy-ton` | zgodność z tonem marki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rymy` · danaco-id-0447 · plik `references/rym-w-sloganie-proces.md`
