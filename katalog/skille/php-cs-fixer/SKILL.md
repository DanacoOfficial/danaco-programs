---
name: php-cs-fixer
description: "Formatuje kod PHP według zestawów reguł PER-CS, PSR-12, Symfony i PhpCsFixer (PHP CS Fixer 3.95): wcięcia, klamry, spacje, importy, składnia tablic; tryb check z różnicą jako kontrola w CI (kod 8), raporty json, checkstyle, junit, gitlab, reguły ryzykowne zmieniające zachowanie (strict_comparison, declare_strict_types) za --allow-risky. Używaj zawsze, gdy pada „php-cs-fixer”, „sformatuj kod PHP”, „PSR-12”, „PER-CS”, „styl PHP w CI”, „popraw formatowanie PHP przed commitem”, „dlaczego php-cs-fixer utworzył .php-cs-fixer.dist.php”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/php-cs-fixer); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0814
  program: php-cs-fixer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.95.27"
---

# php-cs-fixer — formatowanie kodu PHP

PHP CS Fixer zmienia wygląd kodu do zgodności z zestawem reguł, nie zmieniając jego zachowania —
chyba że świadomie włączysz reguły ryzykowne. Błędów typów nie szuka (`phpstan`, `psalm`), a
składni nie modernizuje (`rector`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `php-cs-fixer` → nakładka `bin/php-cs-fixer` → `php kod/php-cs-fixer/program/php-cs-fixer.phar` |
| wersja | PHP CS Fixer 3.95.27 na PHP 8.5.4 |
| równoległość | domyślnie analiza na 31 rdzeniach — na współdzielonym serwerze zawsze `--sequential` |
| pamięć podręczna | `.php-cs-fixer.cache` w katalogu projektu; jednorazowo `--using-cache=no` |

Kody wyjścia `check` (oraz `fix --dry-run`): **0** zgodny, **8** są zmiany do wprowadzenia,
inne — błąd konfiguracji albo składni.

## Najpierw reguły — inaczej sam założy konfigurację

Bez `--rules` i bez pliku `.php-cs-fixer.php` / `.php-cs-fixer.dist.php` polecenie tworzy w
bieżącym katalogu `.php-cs-fixer.dist.php` i `.gitignore` („Config file created, re-run the
command”) i niczego nie sprawdza. W cudzym repozytorium najpierw sprawdź, czy konfiguracja już
jest; jednorazowo podawaj `--rules=@PER-CS`.

## Przepisy

### Kontrola z różnicą (kontrola w CI)

```bash przepis
mkdir src
printf '<?php\nfunction suma($a,$b) {\nreturn $a+$b;}\n' > src/zle.php
php-cs-fixer check src --rules=@PER-CS --using-cache=no --sequential --diff > roznica.txt 2>/dev/null || echo "kod=$?"
grep -E '^\+(function|\{|    return)' roznica.txt
ls -A
# oczekiwane: kod=8
# oczekiwane: +function suma($a, $b)
# oczekiwane: +    return $a + $b;
```

`check` nie zapisuje plików; `ls -A` pokazuje, że z `--rules` i `--using-cache=no` nie powstały żadne
pliki pomocnicze.

### Zapis poprawek i kontrola składni

```bash przepis
mkdir src
printf '<?php\nfunction suma($a,$b) {\nreturn $a+$b;}\n' > src/zle.php
php-cs-fixer fix src --rules=@PER-CS --using-cache=no --sequential > /dev/null 2>&1 && echo "fix kod=0"
cat src/zle.php
php -l src/zle.php
php-cs-fixer check src --rules=@PER-CS --using-cache=no --sequential > /dev/null 2>&1 && echo "check kod=0"
# oczekiwane: fix kod=0
# oczekiwane: function suma($a, $b)
# oczekiwane: No syntax errors detected
# oczekiwane: check kod=0
```

`fix` nadpisuje pliki od razu — pracuj na czystym drzewie git i przeglądaj `git diff`.

### Reguły ryzykowne osobno

```bash przepis
mkdir src
printf '<?php\n\nif ($a == $b) {\n    echo 1;\n}\n' > src/r.php
php-cs-fixer check src --rules=@PER-CS --using-cache=no --sequential > /dev/null 2>&1 && echo "styl bez zmian"
php-cs-fixer check src --rules=@PER-CS,strict_comparison,declare_strict_types --allow-risky=yes \
  --using-cache=no --sequential --diff 2>/dev/null | grep -E '^\+(if|declare)' || true
# oczekiwane: styl bez zmian
# oczekiwane: +if ($a === $b) {
# oczekiwane: +declare(strict_types=1);
```

`strict_comparison` zmienia `==` na `===` (`"1" == 1` było prawdą, teraz fałsz), a
`declare_strict_types` sprawia, że wywołania z niezgodnym typem rzucają `TypeError`. Takie zmiany
wprowadzaj osobnym commitem, po testach.

### Raport do CI i opis reguły

```bash przepis
mkdir src
printf '<?php\necho  1 ;\n' > src/a.php
php-cs-fixer check src --rules=@PSR12 --using-cache=no --sequential --format=json 2>/dev/null > raport.json || true
python3 -c "import json; print('pliki', [f['name'] for f in json.load(open('raport.json'))['files']])"
php-cs-fixer describe strict_comparison 2>/dev/null | grep -m1 -o 'Comparisons should be strict'
# oczekiwane: pliki ['src/a.php']
# oczekiwane: Comparisons should be strict
```

Formaty: `txt`, `json`, `xml`, `checkstyle`, `junit`, `gitlab`. `list-sets` pokazuje zestawy,
`list-rules` reguły, `describe` — opis z przykładem.

## Konfiguracja projektu

```php
<?php
return (new PhpCsFixer\Config())
    ->setRules(['@PER-CS' => true, 'array_syntax' => ['syntax' => 'short']])
    ->setFinder(PhpCsFixer\Finder::create()->in(__DIR__ . '/src')->in(__DIR__ . '/tests'))
    ->setParallelConfig(new PhpCsFixer\Runner\Parallel\ParallelConfig(4, 20));
```

Plik `.php-cs-fixer.dist.php` trzymaj w repozytorium; `->setRiskyAllowed(true)` tylko świadomie.
`--rules` w wierszu poleceń nadpisuje reguły z pliku.

## Pułapki

- **Brak `composer.json`** daje ostrzeżenie „Unable to determine minimum PHP version” — nie blokuje.
- **Zestawy migracyjne** (`@PHP84Migration`) zmieniają składnię pod wersję PHP; trzymaj je osobno od
  formatowania.
- **Formatowanie nie upraszcza logiki** — `if (...) { return true; } return false;` zostaje; to
  zadanie `rector`.

## Kiedy nie php-cs-fixer

- błędy typów, martwy kod — `phpstan`, `psalm`; skażone dane (SQL, XSS) — `psalm --taint-analysis`;
- modernizacja składni i refaktoryzacja regułami — `rector`; lint składni — `php -l`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `php-cs-fixer` · danaco-id-0814 · plik `SKILL.md`
