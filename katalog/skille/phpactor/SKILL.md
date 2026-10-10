---
name: phpactor
description: "Serwer języka PHP (LSP po stdio) i refaktoryzacje z wiersza poleceń (Phpactor 2026.06): przejście do definicji, odwołania, podpowiedzi, opis symbolu, a w CLI wyszukanie klasy, odwołania do klasy i składowej, przeniesienie klasy do innej przestrzeni nazw z poprawą wszystkich use, nowa klasa z szablonu PSR-4, transformacje klas. Używaj zawsze, gdy pada „phpactor”, „LSP dla PHP”, „gdzie jest zdefiniowana klasa PHP”, „kto używa tej klasy”, „przenieś klasę PHP i popraw odwołania”, „zmień przestrzeń nazw klasy”, „podłącz edytor albo agenta do kodu PHP”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/phpactor); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0815
  program: phpactor
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2026.06.23.0"
---

# phpactor — nawigacja i refaktoryzacja PHP

Phpactor rozumie projekt PHP przez autoloader Composera: wie, w którym pliku leży klasa, kto jej
używa i jak zmienić jej przestrzeń nazw bez psucia odwołań. Działa jako serwer LSP
(`phpactor language-server`) i jako zestaw poleceń CLI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `phpactor` → nakładka `bin/phpactor` → `php kod/phpactor/program/phpactor.phar` (PHP 8.5.4) |
| wersja | Phpactor 2026.06.23.0 |
| wymagania | `composer.json` i `vendor/autoload.php` (`composer dump-autoload` wystarczy, bez sieci) |
| pamięć | `~/.cache/phpactor` (pamięć konta); konfiguracja `~/.config/phpactor/phpactor.json` (zwykle brak) i `.phpactor.json` projektu |

`phpactor status` pokazuje wykryte filesystemy (git, composer) i ostrzeżenia — pierwszy krok na
nieznanym projekcie. Konfiguracja z `.phpactor.json` ładuje się dopiero po `phpactor config:trust`.

## Przepisy

### Wyszukanie klasy i odwołania do niej

```bash przepis
mkdir src
printf '<?php\nnamespace App;\n\nfinal class Kalkulator\n{\n    public function dodaj(int $a, int $b): int { return $a + $b; }\n}\n' > src/Kalkulator.php
printf '<?php\nnamespace App;\n\nfinal class Uzycie\n{\n    public function x(): int { return (new Kalkulator())->dodaj(1, 2); }\n}\n' > src/Uzycie.php
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json && composer dump-autoload -n -q
phpactor class:search Kalkulator
phpactor references:class 'App\Kalkulator' 2>&1 | tail -1
# oczekiwane: class:App\Kalkulator
# oczekiwane: reference(s)
```

`references:member 'App\Kalkulator' dodaj` szuka wywołań metody. Nazwy poleceń sprawdzaj
`phpactor list` — `class:list` ani `worse:reflect:class` nie istnieją.

### Przeniesienie klasy do innej przestrzeni nazw

```bash przepis
mkdir src
printf '<?php\nnamespace App;\n\nfinal class Kalkulator\n{\n}\n' > src/Kalkulator.php
printf '<?php\nnamespace App;\n\nfinal class Uzycie\n{\n    public function k(): Kalkulator { return new Kalkulator(); }\n}\n' > src/Uzycie.php
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json && composer dump-autoload -n -q
phpactor class:move src/Kalkulator.php src/Liczenie/Kalkulator.php > /dev/null 2>&1
grep -h '^namespace\|^use' src/Liczenie/Kalkulator.php src/Uzycie.php
# oczekiwane: namespace App\Liczenie;
# oczekiwane: use App\Liczenie\Kalkulator;
```

`class:move` przenosi plik, zmienia `namespace` zgodnie z PSR-4 i poprawia odwołania w całym
projekcie — od razu, bez trybu próby. Uruchamiaj na czystym drzewie git i przeglądaj `git diff`.
`class:copy`, `class:new src/Raport.php` (pusta klasa z poprawnym namespace), `class:transform`
działają podobnie.

### Serwer LSP: definicja, odwołania, opis

```bash przepis
mkdir src
printf '<?php\nnamespace App;\n\nfinal class Kalkulator\n{\n    public function dodaj(int $a, int $b): int { return $a + $b; }\n}\n' > src/Kalkulator.php
printf '<?php\nnamespace App;\n\nfinal class Uzycie\n{\n    public function x(): int { return (new Kalkulator())->dodaj(1, 2); }\n}\n' > src/Uzycie.php
printf '{"name":"d/p","autoload":{"psr-4":{"App\\\\":"src/"}}}' > composer.json && composer dump-autoload -n -q
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/Uzycie.php --definicja 6:47 --odwolania 6:47 --hover 6:47 \
  --czekaj 3 --limit 120 -- phpactor language-server
# oczekiwane: serwer: phpactor/phpactor 2026.06.23.0
# oczekiwane: definicja: Kalkulator.php:4:1
# oczekiwane: odwołanie: Uzycie.php:6:44
# oczekiwane: hover: ### App\Kalkulator
```

Pozycje `wiersz:kolumna` liczone od 1. Dokument musi mieć `languageId` `php` — z pustym albo
`plaintext` serwer zwraca pustą definicję (skrypt ustawia go z rozszerzenia `.php`).

### Diagnoza projektu

```bash przepis
printf '{"name":"d/p"}' > composer.json && composer dump-autoload -n -q
phpactor status 2>&1 | grep -E 'Version|Composer detected'
# oczekiwane: Version: 2026.06.23.0
# oczekiwane: Composer detected
```

Brak gita w projekcie oznacza, że refaktoryzacje obejmą też `vendor/` — na projektach bez
repozytorium zawężaj ścieżki.

## Pułapki

- **Bez `vendor/autoload.php`** refaktoryzacje nie znajdą przestrzeni nazw — `composer dump-autoload`.
- **`complete`** z CLI jest oznaczone jako przestarzałe (przyjmuje dosłownie `stdin` i treść
  przez `<`); podpowiedzi pobieraj przez LSP.
- **`.phpactor.json` projektu** działa dopiero po `phpactor config:trust` w katalogu projektu.
- **Index** (`index:build`) przyspiesza duże projekty, ale bez niego wystarcza autoloader Composera.

## Kiedy nie phpactor

- analiza błędów typów i skażeń — `psalm`, `phpstan`; formatowanie — `php-cs-fixer`;
- masowe przepisywanie kodu regułami (np. modernizacja PHP) — `rector`; szukanie tekstu — `rg`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--jezyk ID] [--czekaj S] [--limit S] -- POLECENIE`; uruchamiaj w
  katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `phpactor` · danaco-id-0815 · plik `SKILL.md`
