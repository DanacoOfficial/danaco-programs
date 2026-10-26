---
skill: ghost
danaco-id: danaco-id-1081
program: ghost
plik: references/motywy.md
temat: "Motywy Ghost: struktura, kontrola gscanem z błędami zmierzonymi na motywie szkicowym oraz pomiar Lighthouse motywu Casper"
---

# Motywy

## Kiedy czytać ten plik

Gdy klient dostarcza własny motyw, motyw jest modyfikowany albo trzeba ocenić jakość strony przed oddaniem.

## Struktura

Motyw to katalog w `content/themes/NAZWA` z szablonami Handlebars. Obowiązkowe: `package.json`, `index.hbs`, `post.hbs`, `default.hbs` (układ) i style obsługujące klasy kart edytora. Instancja z archiwum ma dwa motywy: `casper` (domyślny) i `source`.

```
content/themes/NAZWA/
  package.json     nazwa, wersja, autor (z adresem e-mail), engines.ghost, config
  default.hbs      układ wspólny, {{{body}}}
  index.hbs        lista wpisów
  post.hbs         wpis
  page.hbs         strona
  assets/          style, skrypty, czcionki
  partials/        fragmenty
```

## Kontrola gscanem

Instancja zawiera `gscan` (`current/node_modules/gscan`), więc działa bez sieci, w ułamku sekundy:

```bash
node24 KATALOG/current/node_modules/gscan/bin/cli.js KATALOG/content/themes/NAZWA
```

Zmierzone: Casper dostaje `Your theme is compatible with Ghost 6.x`. Motyw szkicowy z samymi `package.json`, `default.hbs` i `index.hbs` dał kod 1 i cztery błędy:

| Błąd | Naprawa |
|---|---|
| brak pliku `post.hbs` | dodaj szablon wpisu |
| `package.json` bez `author.email` | dopisz autora z adresem |
| brak klasy `.kg-width-wide` | styl dla szerokich kart edytora |
| brak klasy `.kg-width-full` | styl dla kart na całą szerokość |

oraz ostrzeżenia (`keywords` bez `ghost-theme`, karty `card_assets` dołączane domyślnie). Wyjście ma kolory ANSI; do raportu dodaj `--no-color` w terminalu, który ich nie obsługuje, lub oczyść sekwencje. Opcje `--fatal` (tylko błędy blokujące aktualizację) i `--verbose` zawężają albo rozszerzają listę. Każdy motyw od klienta przechodzi gscan przed wgraniem; błędy z klasą „fatal” blokują aktywację lub aktualizację Ghost.

## Aktywacja

Motyw wgrywa się w panelu (Ustawienia, Wygląd, plik ZIP) albo Admin API (`POST /themes/upload/`); ręczne skopiowanie katalogu do `content/themes/` wymaga `ghost restart`, żeby silnik go wykrył.

## Pomiar jakości strony

Lighthouse na wpisie Caspera (instancja deweloperska, jeden wpis, profil mobilny z symulowanym dławieniem, 10.10.2026): wydajność 0,70, dostępność 0,90, dobre praktyki 1, SEO 1; LCP 7,8 s, CLS 0,064, czas odpowiedzi serwera 110 ms. Audyty dostępności do poprawy w motywie: `color-contrast`, `heading-order`, `link-name`. Czas odpowiedzi serwera jest mały, więc wolne LCP to sprawa motywu i zasobów (obrazy, czcionki), nie Ghost. Progi do oddania: wydajność co najmniej 0,90 po optymalizacji obrazów, dostępność co najmniej 0,95, SEO 1, CLS poniżej 0,1.

```bash
lighthouse URL --quiet --chrome-flags="--headless=new --no-sandbox" --only-categories=performance,accessibility,seo,best-practices --output=json --output-path=lh.json
```

## Własny wygląd bez własnego motywu

Kod wstrzyknięty (nagłówek i stopka serwisu, style) ustawia panel (Ustawienia, Code injection) albo pole `codeinjection_head` i `codeinjection_foot` w ustawieniach przez Admin API. Zmiany kolorów akcentu i kroju w motywie Casper mieszczą się w ustawieniach panelu, bez zmiany szablonów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghost` · danaco-id-1081 · plik `references/motywy.md`
