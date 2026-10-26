---
skill: ocr-vlm
danaco-id: danaco-id-0422
program: ocr-vlm
plik: references/pomiary-i-scenariusze.md
temat: "Pomiary trzech modeli na formularzach, tabelach, zabrudzonych kopiach i stronach obróconych; scenariusze akt"
---

# Pomiary i scenariusze ocr-vlm

## Kiedy czytać ten plik

Sięgnij tu, gdy wybierasz model do konkretnego materiału (pismo odręczne, tabela z uciętą cyfrą,
zabrudzona kserokopia, kilka dokumentów na karcie), planujesz czas pracy na wielu stronach albo
musisz uzasadnić klientowi, dlaczego wynik wymaga weryfikacji. Pomiary z 28.09.2026 na danaco-nexus,
`nice -n 19`, 16–28 z 32 wątków; próbki syntetyczne (HTML → `weasyprint` → `pdftoppm -r 300`, pismo
odręczne krojami Caveat i Kalam, maszynopis krojem Special Elite) oraz obserwacje koordynatora
z prawdziwych akt.

## Pismo odręczne i formularze

| Próba | Model | Czas | Wynik |
|---|---|---|---|
| formularz z 5 odręcznymi polami (imię, data, miejscowość, sygnatura, podpis) | `szybki` | 12,1 s | wszystkie pola poprawnie, także „14.04.2015” i „KM 3391/26” |
| wycinek z datą, `--polecenie "Free OCR."` | `szybki` | 5,4 s | „14.04.2015” |
| ten sam wycinek | `dokladny` | 9,5 s | „14.04.2015” — poprawnie, ale prawie 2 razy wolniej |

Wniosek: dla pojedynczego pola wytnij fragment (`magick obraz.png -crop SZERxWYS+X+Y +repage
wycinek.png`) i skróć prompt — dwa razy szybciej niż cała strona z promptem domyślnym.
Krój Homemade Apple nie ma polskich znaków — nie używaj go do próbek.

## Tabele i cyfry ucięte na brzegu kartki

Tabela połączeń z ostatnią cyfrą każdego wiersza uciętą w połowie (184, 63, 512, 27):

| Model | Czas | Wynik |
|---|---|---|
| `tabele` | 30,6 s | wszystkie cztery liczby poprawnie |
| `szybki` | 7,5 s | wszystkie cztery poprawnie; raz tabela HTML, raz Markdown |

Koordynator na prawdziwych wydrukach list połączeń zaobserwował odwrotnie: `szybki` i `dokladny`
oddały ucięty znak jako „€”, `tabele` odtworzył cyfrę. Wynik zależy od tego, ile kształtu cyfry
zostało; całkowicie uciętej cyfry nie odtworzy żaden model. Format tabeli z modelu `szybki` nie
jest stały — normalizuj `pandoc -f html -t gfm` albo wymuś `--polecenie`.

## Zabrudzona kserokopia (szum, rozmycie, niski kontrast, JPEG)

| Silnik | Czas | Wynik |
|---|---|---|
| `szybki`, `Free OCR.` | 7,4 s | tekst czytelny, ale prawie wszystkie ogonki zgubione (ą→a, ł→l, ś→s…) |
| `tabele` | 13,9 s | zgubione tylko „ą” |
| `dokladny`, `--tokeny 800` | 23,2 s | zgubione jedno „ą” i jedna końcówka |
| `tesseract -l pol` surowy | — | dwa ostatnie wiersze dobrze, pierwszy bełkot |
| `tesseract` po `magick -level 0%,65% -threshold 55%` | — | gorzej niż surowy na tej próbce |

`scripts/ocen-slowa.py` dał 100% „poprawnych” słów dla wyniku bez ogonków — słowo bez ogonka często
trafia w inne hasło słownika. Recepta progowania z jednego skanu nie przenosi się na inny: wypróbuj
2–3 warianty. Na prawdziwych, mocno zabrudzonych aktach koordynator widział 1 poprawne słowo z
modelu `szybki` i zapętlenie `dokladny` (77 wierszy, 19 unikalnych) — tam zostaje `tesseract` po
obróbce.

## Konfabulacja pod znakiem wodnym

Akapit maszynopisu z ukośnym, półprzezroczystym napisem „KOPIA – POUFNE” przecinającym górny
wiersz. `ocr-vlm --model szybki --polecenie "Free OCR."` (7,2 s i 6,7 s, wynik identyczny w obu
uruchomieniach) zwrócił jako pierwszy wiersz zdanie „są to jedynie położenia, po których można było
się” — poprawne gramatycznie, z prawdziwych słów, **nieobecne w źródle**. `ocen-slowa.py`: 100%.
`tesseract` w tym miejscu dał widoczny bełkot — gorszy, ale rozpoznawalnie fałszywy.

Zabezpieczenia: drugi silnik i `scripts/sprawdz-liczby.py` na polach krytycznych; podejrzliwość
wobec wierszy stykających się ze znakiem wodnym, pieczęcią, zagięciem; zdanie niepasujące tematycznie
do sąsiednich jest sygnałem ostrzegawczym. Powtórne uruchomienie z tymi samymi ustawieniami daje ten
sam błąd.

## Liczba wątków zmienia wynik

Ten sam formularz z 28 wątkami dał „Żyrardów”, z 16 — „Żygardów” (kolejność sumowania
zmiennoprzecinkowego). Przy tej samej liczbie wątków wynik jest powtarzalny. Ustal jedną liczbę
wątków na zadanie; zmiana wątków nie jest „drugą opinią”.

## Strony obrócone, kilka dokumentów na karcie

- Strona obrócona o 90°: `tesseract strona.png - --psm 0` zwraca `Rotate: 270` (kąt do zastosowania),
  `magick strona.png -rotate 270 prosta.png`, potem `ocr-vlm` — odczyt jak dla prostej strony.
- Dwa dokumenty na jednej karcie skanu: `szybki` (8,9 s) zachował osobne nagłówki i treści.

## Pełny łańcuch na dwustronicowym PDF

`scripts/przetworz-strone.sh --model szybki --tokeny 2000 dwie-strony.pdf wyniki/` (22 s na obie
strony; druga obrócona o 90°): obrót wykryty i poprawiony, `sprawdz-liczby.py` zgłosił sygnaturę
„3391” (`ocr-vlm`, poprawnie) wobec „3341” (`tesseract`) i REGON „000331501” wobec „000531501”.
Skrypt zgłasza rozbieżność, nie rozstrzyga — w innej próbie to `tesseract` miał rację w nazwie
miejscowości. NIP, REGON i PESEL sprawdzaj sumą kontrolną albo usługą (`biala-lista-vat`, `gus-regon`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocr-vlm` · danaco-id-0422 · plik `references/pomiary-i-scenariusze.md`
