---
name: copy-naglowki
description: "Ocenia i układa w ranking warianty nagłówków, haseł hero, tematów e-maili, nagłówków Google Ads, pierwszych linii postów, tytułów produktów i sloganów po polsku i angielsku: długość pod kanał, 4U (Useful, Urgent, Unique, Ultra-specific), korzyść, konkret, perspektywa Ty, jasność, brzmienie, fraza kluczowa, kary za clickbait i wersaliki, ostrzeżenia o claimach i zbyt podobnych wariantach. Używaj zawsze, gdy pada: który nagłówek najlepszy, wybierz temat e-maila, oceń warianty przed testem A/B, nagłówki do Google Ads, tytuł produktu, czy warianty testują różne kąty."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0382
  program: copy-naglowki
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# copy-naglowki — ranking wariantów nagłówków

Każdy wariant dostaje ocenę 0–100 z rozbiciem na składniki, flagi 4U i uwagi; na końcu program
wypisuje pary zbyt podobnych wariantów (podobieństwo ≥ 0,6). Język wykrywa sam, `--en` go wymusza.
Ranking jest filtrem przed testem — o zwycięzcy decyduje test na ruchu (`copy-ab`), nie ocena.

## Kiedy copy-naglowki, a kiedy inny program

- **copy-naglowki** — wybór 2–4 finalistów z 10–40 wariantów, kontrola kątów, długości i frazy.
- **rytm** — brzmienie sloganu (sylaby, akcent, metrum, aliteracje); **rymy** — rymy do hasła.
- **copy-limity** — twarde limity znaków kanału (RSA 30, temat e-maila, Allegro).
- **copy-serp** — title w pikselach z podglądem wyniku Google.
- **copy-claimy** — finalista z uwagą „claim do sprawdzenia prawnie”.
- **copy-ab** — próba i wynik testu finalistów.
- Tekst ciągły (akapity) — `copy-styl` i `czytelnosc`.

## Zasady pracy

1. **Ustaw `--typ` zgodnie z kanałem** — od niego zależy długość idealna i maksymalna
   (domyślnie `hero`). Zła wartość obniża składnik długości i zaburza ranking.
2. **Oceny porównuj tylko w jednym wywołaniu albo przy tych samych opcjach.** Z `--fraza` suma
   jest dzielona przez 110 zamiast 100, więc ten sam nagłówek ma inną ocenę z frazą i bez niej.
3. **Fraza jest szukana po rdzeniach słów** (słowo bez ostatnich 3 liter, min. 4 znaki) i premiowana,
   gdy zaczyna się w pierwszych 40% nagłówka (10 pkt, dalej 6). Odmiana zwykle przechodzi, szyk nie.
4. **Testuj kąty, nie przecinki**: ostrzeżenie „zbyt podobne” znaczy, że test niczego nie nauczy.
5. **Liczba w nagłówku musi mieć pokrycie** w danych — inaczej to claim wprowadzający w błąd.
6. Kod wyjścia jest zawsze 0 przy poprawnym wywołaniu (2 przy braku wariantów); jakość czytaj z oceny.

## Przepisy

Nagłówek hero usługi z frazą kluczową — wygrywa wariant z frazą na początku i konkretem:

```bash przepis
copy-naglowki "Księgowość bez stresu dla firm z Krakowa" "Oszczędź 10 godzin miesięcznie na księgowości" "Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie" "Kompleksowe usługi księgowe na najwyższym poziomie" --fraza "biuro rachunkowe"
# oczekiwane: 1. [ 66] Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie
# oczekiwane: uwaga: frazes: kompleksowe, na najwyższym poziomie
# oczekiwane: uwaga: brak frazy „biuro rachunkowe”
```

Tematy e-maili z pliku (wiersze z `#` są komentarzami) — kary za clickbait, wersaliki i spam:

```bash przepis
cat > tematy.txt <<'EOF'
# tematy kampanii jesiennej
Anna, Twoja kawa czeka – -15% do niedzieli
Ostatni dzień darmowej dostawy!!!
Nowości w sklepie
NIE UWIERZYSZ, co zrobiliśmy z kawą
EOF
copy-naglowki --plik tematy.txt --typ email
# oczekiwane: 1. [ 62] Anna, Twoja kawa czeka
# oczekiwane: słowa spamowe w temacie e-maila
# oczekiwane: clickbait — obniża zaufanie
# oczekiwane: WERSALIKI: UWIERZYSZ
```

Warianty różniące się o jedno słowo — ostrzeżenie przed bezużytecznym testem:

```bash przepis
copy-naglowki "Kawa jak z kawiarni" "Kawa jak z kawiarni w domu" "Oszczędź 1200 zł rocznie na kawie"
# oczekiwane: zbyt podobne (0.75): „Kawa jak z kawiarni” ~ „Kawa jak z kawiarni w domu”
```

Nagłówek Google Ads ponad 30 znaków z claimem prawnym:

```bash przepis
copy-naglowki "Najlepszy ekspres w Polsce, gratis dostawa" --typ ads
# oczekiwane: uwaga: 42 znaków > 30 (limit/obcięcie dla „ads”)
# oczekiwane: claim do sprawdzenia prawnie: gratis, najlepszy
```

Wynik maszynowy — składniki i flagi 4U (język wykryty automatycznie):

```bash przepis
copy-naglowki "Save 10 hours a month on bookkeeping" --json > n.json
python3 -c "import json; d = json.load(open('n.json')); r = d['ranking'][0]; print(d['jezyk'], r['ocena'], r['4U'])"
# oczekiwane: en 56 {'useful': True, 'urgent': False, 'unique': False, 'ultra_specific': True}
```

## Opcje

| Opcja | Działanie |
|---|---|
| `"wariant" …` | warianty w wierszu poleceń |
| `--plik PLIK` | jeden wariant w wierszu, `#` na początku = komentarz |
| `--typ hero\|seo\|ads\|email\|social\|produkt\|slogan` | długość idealna/maks.: hero 25–70/100, seo 40–60/65, ads 20–30/30, email 25–50/70, social 40–90/150, produkt 40–75/120, slogan 12–40/60 |
| `--fraza "…"` | fraza kluczowa: do 10 pkt, uwaga „brak frazy” |
| `--en` | wymusza angielski |
| `--json` | `typ`, `jezyk`, `ranking[]` (`tekst`, `znakow`, `ocena`, `skladniki`, `4U`, `uwagi`), `zbyt_podobne` |

Składniki: długość 15, korzyść 15, konkret 15, odbiorca 10, pilność 8, wyjątkowość 8, słowa mocy 8,
jasność 11, brzmienie 10 (z modułu `rytm`), fraza 10. Kary: clickbait −15, wersaliki −5, więcej
niż jeden wykrzyknik −5.

## Pułapki

- Heurystyka liczy cechy, nie rozumie oferty: „Anna, Twoja kawa czeka” ma korzyść 0/15, a wygrywa
  konkretem i personalizacją. Czytaj składniki, zanim odrzucisz wariant.
- Słowo rzadkie (np. „odkamieniania”) obniża jasność — w B2C zamień je, w niszy zostaw świadomie.
- Ostrzeżenie o claimie wynika z listy słów („gratis”, „najlepszy”, „darmowy”, „eko”); brak
  ostrzeżenia nie zwalnia z `copy-claimy`.

## Weryfikacja wyniku

Do testu idą 2–4 warianty różnych kątów bez par „zbyt podobne”, mieszczące się w limicie kanału
(`copy-limity`), z claimami sprawdzonymi w `copy-claimy` i liczbami popartymi danymi. Proces od
briefu do zwycięzcy i przykłady rankingów: `references/proces-i-przyklady.md`.

## Pliki paczki

- `references/proces-i-przyklady.md` — czytaj, gdy piszesz warianty od zera (bank kątów, liczba
  wariantów), budujesz sekcję hero, zestaw 15 nagłówków RSA albo temat z preheaderem i chcesz
  zobaczyć, jak czytać ranking jak copywriter.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-naglowki` · danaco-id-0382 · plik `SKILL.md`
