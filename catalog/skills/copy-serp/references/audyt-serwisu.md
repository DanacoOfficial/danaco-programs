---
skill: copy-serp
danaco-id: danaco-id-1070
program: copy-serp
plik: references/audyt-serwisu.md
temat: "Audyt title i opisów całego serwisu: crawl, CSV, priorytety poprawek i raport dla klienta"
---

# Audyt serwisu

Kiedy czytać ten plik: masz do sprawdzenia więcej niż kilkanaście stron, na przykład sklep, blog albo serwis firmowy.

## Zbieranie danych

1. Pobierz adresy i metadane: `advertools crawl https://klient.pl crawl.jl -l 1 -d klient.pl` (kolumny `url`, `title`, `meta_desc` w pliku JSON Lines). `advertools` działa w środowisku SEO serwera, które ma pandas.
2. Zamień plik na CSV o kolumnach `url,title,description` (kolumna `meta_desc` też jest rozpoznawana).
3. Uruchom `copy-serp --csv strony.csv --fraza "fraza główna" --json > serp-audyt.json`, a potem `scripts/streszczenie-json.py serp-audyt.json > tabela.tsv`. Kolumnę z obcięciami i liczbą uwag otwórz w arkuszu i posortuj.

Fraza podana w `--fraza` jest jedna dla całego pliku. Dla serwisu z różnymi tematami podziel CSV na grupy i uruchom program osobno dla każdej.

## Kolejność poprawek

1. Duplikaty title: jeden szablon na dziesiątkach stron to największa strata. Napisz własne title dla stron z ruchem, resztę generuj z szablonu, który zawiera nazwę strony.
2. Title ucięte na komputerze, zwłaszcza stron z największym ruchem (dane z Search Console klienta).
3. Brakujące opisy: strony ważne dostają opis ręcznie, długi ogon szablonowo.
4. Opisy bez wezwania do działania.
5. Opisy bez frazy głównej.

## Raport dla klienta

Raport ma trzy części: skala problemu (ile stron, jaki odsetek ucięty lub zduplikowany), pięć przykładów przed i po z podglądem HTML (`--html`) oraz plan poprawek w kolejności z poprzedniej sekcji. Podgląd HTML jest czytelniejszy niż tabela liczb, bo pokazuje wielokropek tam, gdzie go zobaczy użytkownik.

## Kontrola po wdrożeniu

Po zmianach pobierz title ponownie przez `--url` (albo nowy crawl) i porównaj liczbę ostrzeżeń. Zmiana title w wynikach Google następuje po ponownym zaindeksowaniu strony, zwykle po kilku dniach lub tygodniach, więc nie traktuj braku zmiany natychmiast jako błędu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-serp` · danaco-id-1070 · plik `references/audyt-serwisu.md`
