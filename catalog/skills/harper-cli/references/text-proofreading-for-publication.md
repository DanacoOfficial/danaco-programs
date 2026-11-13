---
skill: harper-cli
danaco-id: danaco-id-0404
program: harper-cli
plik: references/text-proofreading-for-publication.md
temat: "Pokrycie błędów harper i LanguageTool, procedura korekty angielskiego tekstu do publikacji, kontrola w CI"
---

# Korekta angielskiego tekstu do publikacji

## Kiedy czytać ten plik

Sięgnij tu, gdy angielski tekst idzie do klienta albo na stronę (oferta, artykuł, opis produktu)
i trzeba zdecydować, czy wystarczy harper, czy dołożyć LanguageTool i lekturę, albo gdy wpinasz
harper jako kontrolę w CI dokumentacji.

## Pokrycie błędów (pomiar z 02.10.2026, 20 zdań z typowymi błędami)

| Błąd | harper | LanguageTool en-US |
|---|---|---|
| recieve, alot | tak | tak |
| Their going → They're | tak | nie |
| it's/its, the the, He don't, a important, could of, then/than, loose/lose | tak | tak |
| less people → fewer | nie | tak |
| The results was | nie | tak |
| I am agree, between you and I | nie | tak |
| Your welcome, suggested him to, please advice, each … have | nie | nie |
| zdania z wykrytym błędem | 13/20 | 15/20 |
| razem oba narzędzia | 17/20 | |

Harper sam znajduje około dwóch trzecich błędów, z LanguageTool około 85%. Błędy znaczeniowe
przechodzą przez oba.

## Procedura

1. Ustal z klientem wariant (`us` albo `uk`) i zapisz go w projekcie; mieszanie wariantów to błąd.
2. Harper: `harper-cli lint --format json --quiet -d uk -u slownik-en.txt tekst.md > harper.json`.
3. LanguageTool (`languagetool`, język `en-GB` albo `en-US`) na tym samym tekście.
4. Każde zgłoszenie rozstrzygnij: popraw, zignoruj z uzasadnieniem albo dopisz poprawną nazwę do
   słownika projektu (marki, produkty, akronimy — po sprawdzeniu pisowni u źródła).
5. Przeczytaj tekst pod kątem błędów, których automaty nie łapią: your/you're, advice/advise,
   suggest + bezokolicznik (popr. *suggested that he use*), each/every z liczbą pojedynczą, kalki
   z polskiego (*I am agree*, *discuss about*, *on the photo*), rodzajniki.
6. Ponowny lint do zera zgłoszeń albo z listą świadomie pozostawionych; liczba zgłoszeń przed i po
   w raporcie dla klienta.

## Kontrola w CI

```bash
git diff --name-only -- '*.md' | xargs -r harper-cli lint --format compact --quiet -d us \
  -u docs/slownik-en.txt --ignore ExpandTimeShorthands > harper.txt || {
  echo "Błędy językowe: $(grep -c . harper.txt)"; cat harper.txt; exit 1; }
```

Wydajność: 20 zdań 0,33 s, 64 200 słów 4,5 s w jednym procesie — przy dużym repozytorium lintuj
tylko zmienione pliki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `harper-cli` · danaco-id-0404 · plik `references/text-proofreading-for-publication.md`
