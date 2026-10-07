---
skill: copy-naglowki
danaco-id: danaco-id-0382
program: copy-naglowki
plik: references/typy-dlugosci-i-skladniki-oceny.md
temat: "copy-naglowki: typy tekstów i ich długości, składniki oceny 0–100, 4U, kary, fraza kluczowa, rodzaje nagłówków i podobieństwo wariantów"
---

# Typy, długości i składniki oceny w copy-naglowki

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wybierasz opcję `--typ`, chcesz zrozumieć, skąd bierze się ocena nagłówka, dlaczego dostał kary albo jak interpretować uwagi programu. Fakty pochodzą z opisu w rejestrze i z prób z 01.10.2026 (copy-naglowki 1.0, warsztat-copy).

## Rodzaje tekstów i ich zadania

| Rodzaj | Zadanie | Długość |
|---|---|---|
| nagłówek hero (H1) | powiedzieć, co dostaję i dlaczego teraz | 4–12 słów, 25–70 znaków |
| podtytuł hero | dopowiedzieć: dla kogo, jak, dowód | 1–2 zdania, najwyżej 160 znaków |
| nagłówek sekcji (H2) | korzyść konkretnej sekcji | 3–8 słów |
| temat e-maila | otwarcie wiadomości | 25–50 znaków (na telefonie widać 35–45) |
| nagłówek Google Ads | dopasowanie do zapytania i wyróżnik | najwyżej 30 znaków, 3–15 sztuk |
| slogan, tagline marki | pozycjonowanie, zapamiętanie na lata | 2–6 słów, najwyżej 12 sylab |
| hasło kampanii | jedna idea kampanii | 3–8 słów |

Nagłówek zatrzymuje i obiecuje korzyść teraz. Slogan ma być zapamiętany i kojarzony z marką przez lata.

## Długość pod kanał (`--typ`)

| Typ | Idealna długość | Maksimum |
|---|---|---|
| `hero` | 25–70 | 100 |
| `seo` | 40–60 | 65 |
| `ads` | 20–30 | 30 |
| `email` | 25–50 | 70 |
| `social` | 40–90 | 150 |
| `produkt` | 40–75 | 120 |
| `slogan` | 12–40 | 60 |

Długości liczone są w znakach.

## Składniki oceny

Suma daje ocenę od 0 do 100; kary obejmują clickbait, wersaliki i wielokrotne wykrzykniki.

| Składnik | Punkty | Co mierzy |
|---|---|---|
| długość | 15 | zgodność z długością pod kanał |
| korzyść | 15 | obietnica korzyści |
| konkret | 15 | liczba, nazwa, mierzalny element |
| odbiorca | 10 | „Ty” i tryb rozkazujący |
| pilność | 8 | termin lub ograniczenie |
| wyjątkowość | 8 | wyróżnik |
| słowa mocy | 8 | mocne czasowniki i rzeczowniki |
| jasność | 11 | kary za słowa rzadkie, bardzo długie i frazesy |
| brzmienie | 10 | metrum i środki z `rytm` |
| fraza | 10 | obecność i miejsce frazy kluczowej |

## 4U

Program oznacza flagami cztery cechy:

- **Useful**: nagłówek niesie użyteczną obietnicę;
- **Urgent**: sugeruje pilność;
- **Unique**: wyróżnia się;
- **Ultra-specific**: jest konkretny (liczby, nazwy).

## Fraza kluczowa

- Opcja `--fraza "…"` daje punkty za obecność frazy i za jej miejsce w pierwszych 40% nagłówka.
- Dopasowanie idzie po rdzeniu (pierwsze litery), więc zostaw frazę w formie, której ludzie szukają.
- Przykład: fraza „biuro rachunkowe” na początku nagłówka daje najwyższy wynik w teście z Krakowem.

## Uwagi programu

Program wypisuje uwagi, między innymi:

- frazes (na przykład „kompleksowe”, „na najwyższym poziomie”);
- słowo rzadkie (na przykład „odkamieniania”, „parzeniem”);
- brak konkretu;
- więcej niż jeden wykrzyknik, słowa spamowe, wersaliki, clickbait;
- claim do sprawdzenia (superlatyw, gratis, eko): użyj `copy-claimy --tekst "…"`;
- zbyt podobne warianty (para o podobieństwie od 0,6).

## Podobieństwo wariantów

- Program wypisuje pary „zbyt podobne (≥ 0,6)”.
- Test „Kawa jak z kawiarni” i „Kawa jak z kawiarni w domu” niczego nie nauczy.
- Testuj kąty: korzyść, ból, dowód, ciekawość.

## Opcje

| Opcja | Działanie |
|---|---|
| `"wariant" …` albo `--plik plik.txt` | warianty; w pliku jeden w wierszu, `#` to komentarz |
| `--typ` | hero, seo, ads, email, social, produkt, slogan |
| `--fraza "…"` | fraza kluczowa |
| `--en` | język angielski |
| `--json` | wynik maszynowy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-naglowki` · danaco-id-0382 · plik `references/typy-dlugosci-i-skladniki-oceny.md`
