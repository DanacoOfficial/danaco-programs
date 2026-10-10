---
name: copy-konkurencja
description: "copy-konkurencja rozbiera strony konkurencji pod kątem copywritingu: title, meta description, H1 i hasło pod nim, H2 i H3, przyciski wezwania do działania, treść główną (liczba słów, czytelność FOG-PL, perspektywa my kontra Ty), obietnice z liczbami, claimy, ceny, dowody społeczne i typy JSON-LD, a dla kilku stron porównuje słownictwo: stół kategorii i wyróżniki każdej. Przyjmuje adresy, plik z adresami albo zapisane pliki HTML. Używaj zawsze przed pisaniem strony ofertowej, nagłówka lub briefu: jak piszą konkurenci, czym się wyróżnić, jakie obietnice i CTA stosuje branża."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1068
  program: copy-konkurencja
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-konkurencja

Dobry tekst sprzedażowy nie powtarza tego, co mówi cała kategoria, tylko zajmuje wolne miejsce. Program pokazuje oba: co konkurenci mówią wszyscy (stół kategorii) i co mówi tylko jeden z nich (jego wyróżnik). Pobiera wyłącznie wskazane adresy, bez pająka, i nie kopiuje treści: wynik to analiza do briefu.

Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/konkurencja.py`, nakładka `copy-konkurencja`, środowisko `warsztat-copy` (trafilatura, lxml). Adresy URL wymagają sieci, pliki `--html` działają offline.

## Opcje (sprawdzone w `copy-konkurencja --help`)

| Opcja | Działanie |
|---|---|
| `adresy ...` | adresy stron; każdy pobierany jednokrotnie |
| `--plik adresy.txt` | adresy z pliku, jeden w wierszu; wiersze zaczynające się od `#` są pomijane |
| `--html plik.html ...` | zapisane strony (np. z `single-file`); w polu `url` jest ścieżka pliku |
| `--z-trescia` | w JSON zostaw pełną treść główną (do 20 000 znaków) |
| `--json` | wynik maszynowy: `{strony: [...], porownanie: {wspolne_slownictwo, unikalne}}`; `porownanie` jest `null` dla jednej strony |

## Co program wyciąga

- `title`, `meta_description`, `og_title`, `h1`, `hero_podtytul` (pierwszy niepusty akapit po H1), `h2`, `h3`.
- `cta`: elementy `<button>`, `<input type=submit>`, odnośniki z klasą zawierającą `btn`, `button` lub `cta` albo `role=button`, oraz odnośniki zaczynające się od czasownika wezwania (kup, zamów, sprawdź, zapisz, umów, załóż, zapytaj i podobne).
- Treść główna przez trafilatura: `slow_tresci_glownej`, `fog_pl` i `srednia_dlugosc_zdania` (dla polskiego tekstu dłuższego niż 30 słów), `perspektywa` (`my` i `ty`).
- `obietnice_z_liczbami`, `claimy` (najlepszy, gwarancja, darmowy, certyfikat, eko i podobne), `ceny`, `dowody_spoleczne` (liczba klientów, opinii, ocena), `json_ld` (typy danych strukturalnych), `frazy` (dwu- i trzywyrazowe powtarzane co najmniej dwa razy).
- Dla dwóch i więcej stron: `wspolne_slownictwo` (frazy obecne u co najmniej dwóch) i `unikalne` (frazy powtarzane co najmniej dwa razy na jednej stronie i nieobecne na pozostałych).

## Przepływ pracy

1. Wybierz 3–5 stron: konkurenci z pierwszych wyników dla frazy głównej oraz jedna strona wzorcowa spoza branży. Zbierz adresy ofertowe, nie strony główne, gdy produkt jest na podstronie.
2. Uruchom program na wszystkich naraz, żeby powstało porównanie. Dla stron renderowanych JavaScriptem zapisz je najpierw `single-file` i użyj `--html`.
3. Przeczytaj wynik według `references/czytanie-wynikow.md`: stół kategorii, wyróżniki, poziom FOG-PL, rodzaje dowodów, wolne miejsce.
4. Wypełnij `assets/szablon-briefu.md`, a obietnicę główną zbuduj z wolnego miejsca, które Twój klient potrafi udowodnić.
5. Gotowy tekst sprawdź programami `copy-styl`, `copy-claimy` i `copy-analiza`.

## Przepisy

Przepisy używają dwóch stron próbnych z `assets/` (zmyślone biura rachunkowe), więc działają offline.

### Rozbiór dwóch stron i stół kategorii

```bash przepis
copy-konkurencja --html "$SKILL_DIR/assets/strona-a.html" "$SKILL_DIR/assets/strona-b.html" > wynik.txt
grep -E "H1:|CTA:|claimy:|ceny:|Wspólne|Tylko u" wynik.txt
# oczekiwane: H1:    Księgowość, która zajmuje się Tobą
# oczekiwane: CTA:   Załóż darmowe konto | Umów rozmowę
# oczekiwane: ceny:   99 zł, 249 zł
# oczekiwane: osobisty księgowy
# oczekiwane: kadry i płace
```

Wspólne: osobisty księgowy, jedna aplikacja, faktury i KSeF, czyli stół kategorii. Wyróżnik pierwszej strony to darmowe konto i terminowość, drugiej kadry i płace oraz rekomendacja 97% klientów.

### JSON i perspektywa my kontra Ty

```bash przepis
copy-konkurencja --html "$SKILL_DIR/assets/strona-a.html" "$SKILL_DIR/assets/strona-b.html" --json > wynik.json
python3 - <<'PYEOF'
import json
d = json.load(open("wynik.json"))
for s in d["strony"]:
    print(s["title"][:30], "| ty:", s["perspektywa"]["ty"], "my:", s["perspektywa"]["my"], "| json-ld:", ",".join(s["json_ld"]))
print("wspólnych fraz:", len(d["porownanie"]["wspolne_slownictwo"]))
PYEOF
# oczekiwane: ty: 10 my: 1 | json-ld: Organization
# oczekiwane: ty: 6 my: 4 | json-ld: Product
# oczekiwane: wspólnych fraz: 6
```

Strona pierwsza mówi do klienta (ty 10, my 1), druga częściej o sobie (my 4). Przy tekście konkurencji pisanym głównie o firmie perspektywa klienta jest wolnym miejscem.

### Tabela do briefu

```bash przepis
copy-konkurencja --html "$SKILL_DIR/assets/strona-a.html" "$SKILL_DIR/assets/strona-b.html" --json > wynik.json
python3 "$SKILL_DIR/scripts/tabela-konkurencji.py" wynik.json tabela.csv
head -c 400 tabela.csv
# oczekiwane: stron: 2, wspólnych fraz: 6
# oczekiwane: url,h1,hero,cta,slow,fog_pl,ty_do_my,claimy,ceny,dowody,json_ld
```

### Adresy z sieci pod kontrolą

```bash przepis
cp "$SKILL_DIR/assets/strona-a.html" a.html && cp "$SKILL_DIR/assets/strona-b.html" b.html
timeout 40 jwebserver -d "$PWD" -p 20881 -o none > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 3
printf '# konkurenci próbni\nhttp://127.0.0.1:20881/a.html\nhttp://127.0.0.1:20881/b.html\nhttp://127.0.0.1:20881/nie.html\n' > adresy.txt
copy-konkurencja --plik adresy.txt
# oczekiwane: H1:    Księgowość i kadry w jednej aplikacji
# oczekiwane: BŁĄD: HTTP Error 404
```

Adres, który zwraca błąd, nie przerywa analizy pozostałych: dostaje wiersz `BŁĄD` (w JSON pole `blad`), a porównanie liczy się z poprawnych stron.

## Pułapki

- `unikalne` pokazuje tylko frazy powtórzone co najmniej dwa razy na jednej stronie. Krótka strona (poniżej kilkuset słów) daje `—`, co nie znaczy, że nie ma wyróżników: czytaj wtedy `h1`, `h2`, `claimy` i `dowody_spoleczne`.
- Strona renderowana JavaScriptem albo za ścianą zgód zwraca mało treści (kilkadziesiąt słów, brak H2). Zapisz ją `single-file` i użyj `--html`.
- Odpowiedzi 403 i 429 oznaczają ochronę antybotową: zapisz stronę w przeglądarce i analizuj plik; nie obchodź zabezpieczeń.
- `fog_pl` jest puste dla tekstu krótszego niż 30 słów albo nie-polskiego.
- Wyniki konkurencji to materiał do analizy: nie kopiuj sformułowań ani struktury w sposób, który wprowadza w błąd co do pochodzenia oferty. Porównania z konkurentem w reklamie podlegają zasadom reklamy porównawczej.

## Pliki paczki

- `references/czytanie-wynikow.md`: jak z wyniku wyciągnąć stół kategorii, wyróżniki i wolne miejsce, z rozpracowanym przykładem; czytaj po pierwszym uruchomieniu.
- `references/zrodla-i-ograniczenia.md`: strony dynamiczne, ochrona antybotowa, rozmiar próby, powtarzalność badania; czytaj, gdy wynik jest ubogi albo ma być powtarzany.
- `assets/strona-a.html`, `assets/strona-b.html`: dwie strony próbne do przepisów i prób.
- `assets/szablon-briefu.md`: szablon briefu SEO-copy do wypełnienia po analizie.
- `scripts/tabela-konkurencji.py`: zamienia wynik `--json` na tabelę CSV z jednym wierszem na stronę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-konkurencja` · danaco-id-1068 · plik `SKILL.md`
