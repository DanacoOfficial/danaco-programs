---
name: stock-szukaj
description: "Wyszukuje wolne materiały w Openverse (zdjęcia z Flickr i Wikimedia na licencjach Creative Commons oraz dźwięki i efekty z Freesound), w bibliotece NASA Image and Video Library (zdjęcia, wideo, nagrania, zwykle domena publiczna) i w Jamendo (muzyka, wymaga klucza), zwracając jeden format JSON z tytułem, autorem, licencją, stroną i adresem pliku; skrypt paczki składa podpis TASL i ostrzega przed NC, ND i SA. Używaj zawsze, gdy zadanie potrzebuje efektu dźwiękowego lub tła audio, materiału NASA (kosmos, rakiety, Ziemia z orbity) albo szybkiego przeglądu licencji CC zdjęć dla tematu, także gdy użytkownik nie wymienia programu. Nie pobiera plików. Zdjęcia na stronę: zdjecia-szukaj, szukaj-zdjec, pixabay; dzieła dawne: muzea-cc0, europeana; oryginały WAV i filmy archive.org: ia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga sieci (api.openverse.org, images-api.nasa.gov, api.jamendo.com); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0609
  program: stock-szukaj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.0 (Danaco)"
---

# stock-szukaj — dźwięki, materiały NASA, zdjęcia CC i muzyka w jednym JSON

`stock-szukaj` (`/danaco-nexus/danaco-programs/zasoby/stock-api/program/stock-szukaj`, Python 3.13
z `httpx`) pyta jedno z czterech źródeł i wypisuje listę JSON o stałych polach: `tytul`, `autor`,
`licencja`, `strona`, `plik`, `zrodlo`. Plików nie pobiera — adres z `plik` ściągasz `curl`.
Zapytanie trwa 1–2 s.

## Który program do czego

| Potrzeba | Pierwszy wybór | Dlaczego ten |
|---|---|---|
| zdjęcie na stronę (hero, tło, wpis): krajobraz, miasto, jedzenie; bez sieci, natychmiast | `zdjecia-szukaj` | lokalny indeks 25 000 zdjęć Unsplash Lite, plik 1920 px bez sieci |
| zdjęcie z licencją CC i gotowym podpisem, temat polski (miejsca), oryginał do druku | `szukaj-zdjec` | Openverse i Wikimedia z filtrem orientacji i rozmiaru, pole `uznanie`, pobieranie z `.json` |
| współczesne zdjęcie stockowe z ludźmi i biznesem, ilustracja, wektor, film | `pixabay` | wektory i filmy MP4; licencja bez obowiązku podpisu |
| **dźwięk i efekt, materiał NASA, muzyka Jamendo** | **`stock-szukaj`** | jedyny z audio i NASA; jeden JSON dla wszystkich źródeł |
| dzieło sztuki, ornament, plakat, grafika dawna z muzeów amerykańskich | `muzea-cc0` | Met, AIC, Smithsonian; wyłącznie domena publiczna |
| dzieło z europejskich zbiorów: Rijksmuseum, polskie biblioteki cyfrowe, archiwalne widokówki | `europeana` | filtry kraju i instytucji |
| pozycja archive.org: film archiwalny, nagranie, skan książki, oryginał WAV | `ia` | pliki źródłowe pozycji |

Do zdjęć `szukaj-zdjec` jest lepszy niż `stock-szukaj openverse-obrazy`: ma filtry rozmiaru
i orientacji, Wikimedia w oryginale i pobiera pliki. `stock-szukaj` wybieraj dla dźwięku, NASA
i Jamendo albo gdy potrzebny jest sam przegląd licencji zdjęć. Efekty dźwiękowe z pełnym API Freesound
(oryginały WAV, filtry czasu trwania) ma program `freesound`.

## Opcje

```
stock-szukaj {openverse-audio,openverse-obrazy,nasa,jamendo} ZAPYTANIE [--komercyjne] [--typ image|video|audio] [--ile N]
```

| Opcja | Znaczenie i uwagi |
|---|---|
| `--komercyjne` | tylko Openverse: odrzuca licencje NC (zostawia ND i SA); na `nasa` i `jamendo` nie działa |
| `--typ` | tylko NASA; domyślnie `image` (bez opcji wideo i nagrania nie są przeszukiwane) |
| `--ile N` | liczba wyników, domyślnie 10; Openverse bez tokenu przyjmuje najwyżej 20 |

Zmienne: `OPENVERSE_TOKEN` (opcjonalny token Openverse, większe limity), `JAMENDO_CLIENT_ID`
(wymagany dla `jamendo`; program czyta tylko zmienną, nie plik — na serwerze klucza nie ma).

## Co jest w polu `plik`

| Źródło | `plik` | Pełna jakość |
|---|---|---|
| `openverse-obrazy`, Flickr | JPEG 1024 px (`_b.jpg`) | strona Flickr, jeśli autor udostępnił oryginał |
| `openverse-obrazy`, Wikimedia | oryginał | — |
| `openverse-audio`, Freesound | podgląd MP3 (`-hq.mp3`) | strona Freesound (konto) albo `freesound` |
| `nasa --typ image` | `~medium.jpg` | `~orig.jpg` z `https://images-api.nasa.gov/asset/<nasa_id>` (przepis 3) |
| `nasa --typ video` | miniatura JPG, nie film | lista plików z adresu `asset/<nasa_id>` (MP4) |
| `nasa --typ audio` | `null` | lista plików z adresu `asset/<nasa_id>` |

## Przepisy

Przepisy pytają API Openverse i NASA (sieć); przepis 4 działa offline.

### 1. Zdjęcia do użytku komercyjnego bez NC

Bez `--komercyjne` połowa wyników dla „forest” miała NC. Filtr usuwa NC, ale ND i SA zostają —
oceń je skryptem (przepis 4).

```bash przepis
stock-szukaj openverse-obrazy "forest" --komercyjne --ile 10 > zdjecia.json
grep -c '"tytul"' zdjecia.json | sed 's/^/wyników: /'
grep -c '"licencja": "[^"]*nc' zdjecia.json | sed 's/^/z NC: /' || true
# oczekiwane: wyników: 10
# oczekiwane: z NC: 0
```

### 2. Dźwięk tła z Freesound przez Openverse

```bash przepis
stock-szukaj openverse-audio "rain ambience" --ile 3 > deszcz.json
grep -o '"zrodlo": "[a-z]*"' deszcz.json | sort -u
grep -o '"plik": "[^"]*\.mp3"' deszcz.json | head -1 | grep -o '\.mp3'
# oczekiwane: "zrodlo": "freesound"
# oczekiwane: .mp3
```

### 3. NASA: oryginał zamiast podglądu

```bash przepis
stock-szukaj nasa "apollo 11" --typ image --ile 1 > nasa.json
id=$(grep -o 'details/[^"]*' nasa.json | cut -d/ -f2)
curl -s "https://images-api.nasa.gov/asset/$id" | grep -o '[^/]*~orig\.[a-z]*' | head -1 | sed 's/^.*~/plik: ~/'
# oczekiwane: plik: ~orig.
```

### 4. Podpis TASL i ostrzeżenia licencji

`scripts/atrybucja.py` czyta wynik (plik albo potok) i dla każdej pozycji wypisuje podpis z adresem
licencji oraz ostrzeżenia: NC, ND (z `--uzycie modyfikacja` — „ODRZUĆ”), SA, NASA, brak licencji.

```bash przepis
cat > wynik.json <<'JSON'
[{"tytul": "Las", "autor": "Anna", "licencja": "by-nd 2.0", "strona": "https://example.org/1", "plik": "", "zrodlo": "flickr"},
 {"tytul": "Jezioro", "autor": "Jan", "licencja": "cc0 1.0", "strona": "https://example.org/2", "plik": "", "zrodlo": "wikimedia"}]
JSON
python3 "$SKILL_DIR/scripts/atrybucja.py" wynik.json --uzycie modyfikacja
# oczekiwane: licencja BY-ND 2.0 (https://creativecommons.org/licenses/by-nd/2.0/)
# oczekiwane: ND: zakaz zmian (napis, kolaż, filtr): ODRZUĆ
# oczekiwane: bez obowiązku podpisu
```

### 5. Granice: limit Openverse i brak klucza Jamendo

`--ile` powyżej 20 bez tokenu kończy się śladem stosu `httpx.HTTPStatusError: 401 Unauthorized`
(kod 1) — to limit API, nie awaria sieci.

```bash przepis
kod=0; stock-szukaj openverse-obrazy forest --ile 21 2> blad.txt > /dev/null || kod=$?
grep -o '401 Unauthorized' blad.txt | head -1; echo "kod: $kod"
stock-szukaj jamendo piano 2>&1 | grep -o 'Brak JAMENDO_CLIENT_ID' || true
# oczekiwane: 401 Unauthorized
# oczekiwane: kod: 1
# oczekiwane: Brak JAMENDO_CLIENT_ID
```

### Jamendo z kluczem

```bash przepis-bez-uruchomienia
# powód: na serwerze nie ma klucza Jamendo (darmowy: devportal.jamendo.com); program czyta tylko zmienną JAMENDO_CLIENT_ID
JAMENDO_CLIENT_ID="$(cat "$PLIK_Z_KLUCZEM")" stock-szukaj jamendo "piano calm" --ile 5
```

## Licencje zdjęć — szybka ocena

| Skrót w `licencja` | W projekcie klienta | Przeróbka | Podpis |
|---|---|---|---|
| `cc0`, `pdm` | tak | tak | zalecany |
| `by` | tak | tak | obowiązkowy |
| `by-sa` | tak | tylko na tej samej licencji | obowiązkowy |
| `by-nd` | tak | **nie** (napis, kolaż, filtr) | obowiązkowy |
| zawiera `nc` | **nie** | zależnie od reszty | obowiązkowy |
| tekst NASA | zwykle tak | tak | zalecany; bez logo NASA i wizerunków osób w reklamie |

Kolejność preferencji zdjęć do materiałów klienta: CC0/PDM, potem BY, potem BY-SA; ND i NC odrzucaj.
Licencję potwierdź na `strona` — agregator może mieć nieaktualny stan. Pobrany plik nie niesie
autora ani licencji w metadanych: zapisz podpis obok pliku (`zdjecie.jpg.txt`) albo w dokumentacji.

## Pułapki

- Puste `[]` z kodem 0 to brak trafień, nie błąd; błąd nazwy źródła to kod 2 (argparse).
- Zapytania po angielsku dają najwięcej wyników; polskie trafiają głównie w Wikimedia Commons
  (dla „las jesienią” wszystkie 5 wyników z Wikimedia, BY-SA).
- Błędy HTTP (limit, awaria API) kończą się śladem stosu Pythona — szukaj w nim kodu HTTP.
- Openverse ma limity zapytań dla anonimowych klientów; przy wsadzie rób przerwy albo ustaw
  `OPENVERSE_TOKEN`.
- Pobieraj do katalogu projektu albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

## Pliki paczki

- `scripts/atrybucja.py` — podpis TASL i ostrzeżenia licencyjne dla wyniku (przepis 4); użyj przed
  oddaniem zdjęcia z licencją CC.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stock-szukaj` · danaco-id-0609 · plik `SKILL.md`
