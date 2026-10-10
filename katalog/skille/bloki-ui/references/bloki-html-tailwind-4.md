---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/bloki-html-tailwind-4.md
temat: "Biblioteka bloków HTML z Tailwind 4: piętnaście bloków (hero, cennik, stopka), tokeny ról, sposób użycia i dodawania własnych"
---

# Bloki HTML z Tailwind 4

Kiedy czytać ten plik: gdy projekt jest statyczny (HTML, Hugo, Zola, Astro, Django, szablony serwerowe) i potrzebna jest sekcja,
którą da się wkleić bez frameworka. Po wycofaniu przestarzałych kitów (Tailwind 3, kity z lat 2020–2023) HTML-owych bloków w
kolekcji było mało; biblioteka `bloki-html-tailwind-4` uzupełnia je piętnastoma blokami: pięć hero, pięć cenników, pięć stopek.
Bloki pisano ręcznie dla tej kolekcji, z tekstem po polsku i z tokenami ról, a nie z kolorami wpisanymi w klasy.

## Co wyróżnia te bloki

- **Tokeny ról** (`assets/tokeny.css`): `paper`, `ink`, `line`, `accent`, `night` i pochodne. Blok nigdy nie zawiera `bg-blue-600`;
  przeróbka na markę to zmiana jednego pliku tokenów (sprawdzone w `przyklad-ceramika.md`).
- **Pięć różnych kierunków na kategorię**, nie pięć wariantów jednego układu: różnią się przekazem (`dobor-blokow.md`).
- **Interakcje bez JavaScriptu:** przełącznik okresu cennika w CSS (`has-checked`), tabela przewijana z fokusem.
- **Pomiar zero błędów** w 375, 768 i 1280 px, kontrast ≥ 4,5:1 (najsłabsza para 5,85:1), cele dotyku ≥ 24 px.
- **Prawdziwa treść:** polskie ceny z `&nbsp;`, dane prawne, godziny, brak lorem i emoji.

## Wykaz

| Blok | Kierunek | Użyj, gdy | Zależności |
|---|---|---|---|
| `hero/hero-typograficzny` | zaufanie słowa | biuro, kancelaria, ekspert | krój display (Newsreader w tokenach) |
| `hero/hero-okno-aplikacji` | „zobacz, jak działa” | SaaS, panel, aplikacja | ciemne role `night*` |
| `hero/hero-rysunek-techniczny` | precyzja | rzemiosło, projektowanie, budownictwo | rysunek SVG wbudowany |
| `hero/hero-liczby` | autorytet danych | raport, instytucja, wyniki | ciemne role `night*`, `accent-night` |
| `hero/hero-formularz` | jedno działanie | zapis, lead, usługi osobiste | brak |
| `pricing/pricing-trzy-plany` | plany z wyróżnionym | produkt z planami | `ok-night`, przełącznik w CSS |
| `pricing/pricing-tabela-porownawcza` | porównanie funkcji | ≥ 5 różnic między planami | brak |
| `pricing/pricing-jedna-cena` | jedna opłata | abonament usługowy | brak |
| `pricing/pricing-progi` | cena od wolumenu | usage-based, hurt | brak |
| `pricing/pricing-lista-pakietow` | pakiety usług | kursy, rzemiosło, biuro | brak |
| `footer/footer-wielki-znak` | marka | mocna nazwa | ciemne role `night*` |
| `footer/footer-minimalna` | wizytówka | strona jedno-ekranowa | brak |
| `footer/footer-mapa-serwisu` | serwis z treścią | duża nawigacja, newsletter | brak |
| `footer/footer-kontakt` | firma lokalna | telefon i adres jako bohater | brak |
| `footer/footer-aplikacji` | ekran aplikacji | pasek stanu | `ok` |

Wyszukiwanie: `bloki-ui szukaj cennik --biblioteka bloki-html-tailwind-4`, arkusz: `bloki-ui arkusz stopka --framework html`,
kod: `bloki-ui pokaz bloki-html-tailwind-4/pricing/pricing-progi`.

## Użycie w projekcie

```bash
cp $SKILL_DIR/assets/tokeny.css projekt/css/wejscie.css          # tokeny: zmień kolory i kroje marki
bloki-ui kopiuj bloki-html-tailwind-4/hero/hero-typograficzny projekt/sekcje
printf '@source "../sekcje";\n' >> projekt/css/wejscie.css
cd projekt && tailwindcss -i css/wejscie.css -o css/style.css --minify
```

Strona dołącza `css/style.css` i wkleja sekcje w `<body>`. Kroje z tokenów (`Newsreader`, `Inter`, `IBM Plex Mono`) muszą być
dostępne: wczytaj WOFF2 `@font-face` albo zmień trzy zmienne `--font-*` na krój marki. Jeden `h1` na stronę: bloki hero
mają `h1`, więc cennik i stopka używają `h2`/`h3`.

## Zmiana tokenów na markę

Sześć decyzji w `tokeny.css`: `--font-display`, `--font-sans`, `--color-paper`, `--color-ink`, `--color-accent` i (dla ciemnych
sekcji) `--color-night`. Po każdej zmianie zmierz `podglad-bloku.sh blok.html --tokeny wejscie.css`: najsłabsze pary to
`ink-2` na `paper-2`, `on-accent` na `accent` i `night-text` na `night-2`. Wzór pełnej zmiany: `assets/przyklad-ceramika/`.

## Dodawanie własnego bloku do biblioteki

1. Napisz blok jako fragment `<section>` lub `<footer>` bez `<html>`, klasy tylko z ról tokenów, teksty po polsku.
2. `podglad-bloku.sh blok.html` i obejrzyj zrzuty w trzech szerokościach; popraw do zera błędów.
3. `kontrola-gotowca.py blok.html`: 0 błędów i uzasadnione ostrzeżenia.
4. Dodaj plik do `kolekcja/bloki/bloki-html-tailwind-4/html/<kategoria>/`, wpis do `indeks.json` (id, kategoria, nazwa, plik,
   rodzaj `html`), miniaturę 640×400 WebP do `miniatury/<kategoria>/<nazwa>.webp`, potem `bloki-ui indeksuj` (zapis w katalogu
   programów wymaga administratora).
5. Sprawdź w arkuszu (`bloki-ui arkusz <kategoria>`), czy blok jest widoczny wśród pozostałych.

## Czego te bloki nie robią

- Nie mają ciemnego motywu przełączanego klasą: sekcje „night” są ciemne z założenia; pełny ciemny motyw to osobna para ról
  (`tryb ciemny` zmienia wartości ról, nie klasy).
- Nie zawierają zdjęć: dowodem jest rysunek, liczba albo okno produktu z prawdziwymi danymi.
- Nie są kompletną stroną: składasz ją z 5–8 sekcji (`przeplyw-pracy.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/bloki-html-tailwind-4.md`
