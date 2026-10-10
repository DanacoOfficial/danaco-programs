---
name: yamllint
description: "Sprawdza składnię i styl plików YAML (yamllint 1.38.0): duplikaty kluczy, które parsery przepuszczają po cichu, wartości yes/no/on w przebraniu, ukryte liczby ósemkowe, wcięcia, spacje w nawiasach, długość linii, brak ---, tabulatory, kotwice i aliasy; konfiguracja .yamllint (extends default lub relaxed), formaty parsable i github, kody 0/1/2. Używaj zawsze przy tworzeniu albo zmianie docker-compose, workflow CI, manifestów Kubernetes, Ansible i plików konfiguracyjnych YAML, przed wdrożeniem i w CI oraz gdy wartość wczytana z YAML nie zgadza się z plikiem."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/yamllint, Python 3.13), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0920
  program: yamllint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.38.0"
---

# yamllint — składnia i styl plików YAML

Czyta YAML jako tekst i strumień tokenów, potem sprawdza reguły. Najcenniejsze są błędy, które
parsery **przepuszczają bez słowa**: powtórzony klucz (PyYAML bierze ostatnią wartość, pierwsza
przepada), `DEBUG: yes` wczytane jako `true`, `kod: 01234` wczytane jako liczba ósemkowa 668.
Do tego styl: wcięcia, nawiasy, spacje na końcu, długie linie. Tylko raportuje — niczego nie poprawia.

## Kiedy sięgać, a kiedy po inny program

- `docker-compose.yml`, `.github/workflows/*.yml`, manifesty Kubernetes, Ansible, OpenAPI, konfiguracje
  aplikacji — przed wdrożeniem, w haku i CI.
- Semantyka workflow GitHub Actions (wyrażenia, wejścia akcji, skrypty `run:`) — `actionlint`;
  dla workflow uruchamiaj oba.
- Polityki bezpieczeństwa manifestów i compose — `checkov`; Dockerfile — `hadolint`.
- Automatyczne formatowanie (wcięcia, nawiasy) — `prettier --write`, potem yamllint; duplikatów
  i wartości prettier nie rozstrzygnie.
- Odczyt i zmiana wartości — `yq`; podpowiedzi w edytorze — `yaml-language-server`.

## Sposób użycia

```bash przepis
printf 'services:\n  web:\n    image: nginx:1.27\n    environment:\n      TRYB: produkcja\n      DEBUG: yes\n      TRYB: test\n    ports: [ "80:80" ]\n' > dc.yml
yamllint dc.yml || echo "kod=$?"
# oczekiwane: 7:7       error    duplication of key "TRYB" in mapping  (key-duplicates)
# oczekiwane: warning  truthy value should be one of [false, true]  (truthy)
# oczekiwane: too many spaces inside brackets  (brackets)
# oczekiwane: kod=1
```

Kody wyjścia: 0 — brak błędów (ostrzeżenia dozwolone), 1 — są błędy, 2 — same ostrzeżenia przy
`-s` (`--strict`). `--no-warnings` pokazuje tylko błędy. Katalog jako argument jest przeszukiwany
rekurencyjnie (także katalogi ukryte jak `.github`), `-` czyta stdin.

```bash przepis
printf -- '---\na: yes\n' > w.yaml
yamllint w.yaml && echo "bez -s kod=0"
yamllint -s w.yaml || echo "z -s kod=$?"
# oczekiwane: bez -s kod=0
# oczekiwane: z -s kod=2
```

### Konfiguracja projektu

Plik `.yamllint` (albo `.yamllint.yaml`, `.yamllint.yml`) w katalogu uruchomienia lub wyżej; jawnie
`-c plik`, jednorazowo `-d 'YAML'`. Wzór w `assets/yamllint.yaml`: limit 120 znaków jako ostrzeżenie,
`truthy` bez sprawdzania kluczy (klucz `on:` w GitHub Actions przestaje być zgłaszany), zakaz liczb
ósemkowych, bez wymogu `---`.

```bash przepis
cp "$SKILL_DIR/assets/yamllint.yaml" .yamllint
printf 'on: push\njobs: {}\nkod_pocztowy: 01234\n' > ci.yml
yamllint ci.yml || echo "kod=$?"
# oczekiwane: forbidden implicit octal value "01234"  (octal-values)
# oczekiwane: kod=1
```

`-d relaxed` to wbudowany łagodny zestaw (bez `document-start`, `truthy`, z łagodniejszymi nawiasami
i wcięciami) — dobry pierwszy krok przy wdrażaniu do starego repozytorium: najpierw błędy
merytoryczne, potem styl.

```bash przepis
printf 'a: 1\nb: [ 1 ]\na: 2\n' > r.yaml
yamllint -d relaxed -f parsable r.yaml || true
# oczekiwane: r.yaml:3:1: [error] duplication of key "a" in mapping (key-duplicates)
```

### Formaty i lista plików

`-f parsable` daje `plik:wiersz:kolumna: [poziom] opis (reguła)` — do `grep` i skryptów; `-f github`
— adnotacje `::warning file=…` w widoku zmian PR. `--list-files` wypisuje pliki, które zostałyby
sprawdzone (z uwzględnieniem `yaml-files` i `ignore`), bez sprawdzania.

```bash przepis
mkdir -p vendor && printf -- '---\na: 1\n' > dobry.yaml && cp dobry.yaml vendor/
printf 'ignore: |\n  vendor/\n' > .yamllint
yamllint --list-files .
# oczekiwane: ./dobry.yaml
```

Pliki o innych rozszerzeniach (`.yaml.dist`, `.clang-format`) dopisz do `yaml-files` w konfiguracji.

### Wyłączenia w pliku

`# yamllint disable-line rule:trailing-spaces` na końcu linii, blok
`# yamllint disable rule:key-duplicates` … `# yamllint enable rule:key-duplicates`,
`# yamllint disable-file` na początku pliku. Każde wyłączenie opisz komentarzem obok.

## Pułapki

- Szablony Jinja i Helm (`{{ zmienna }}`) dają fałszywe błędy `braces` — lintuj wynik renderowania
  (`helm template … | yamllint -`), nie surowy szablon.
- Tabulator w YAML to błąd składni (`found character '\t' that cannot start any token`).
- Wszystko, co ma być napisem (kody krajów `NO`, godziny `12:30`, wersje `1.10`, kody pocztowe,
  uprawnienia `0755`), bierz w cudzysłów — tabela pułapek YAML 1.1 w pliku referencyjnym.
- Duże pliki generowane (120 tys. linii to kilka sekund) wyklucz w `ignore`.
- Raporty zapisuj w `$TMPDIR` albo katalogu CI; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/reguly-i-pulapki.md` — czytaj, gdy trzeba włączyć reguły domyślnie wyłączone
  (`octal-values`, `quoted-strings`, `empty-values`, `anchors`, `key-ordering`), zrozumieć, jak
  parsery YAML 1.1 i 1.2 różnie czytają te same wartości, albo wpiąć yamllint w hak i CI.
- `assets/yamllint.yaml` — konfiguracja projektu (skopiuj jako `.yamllint`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yamllint` · danaco-id-0920 · plik `SKILL.md`
