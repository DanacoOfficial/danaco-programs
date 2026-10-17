---
name: shfmt
description: "Formatuje skrypty powłoki bash, POSIX sh, mksh, bats i zsh (shfmt 3.14.1): wcięcia, then i do w tej samej linii, odstępy przy przekierowaniach, gałęzie case; -d pokazuje różnicę, -l listę niesformatowanych plików, -w zapisuje, styl czyta z .editorconfig. Używaj zawsze, gdy skrypt .sh lub .bash ma trafić do repozytorium, gdy trzeba ujednolicić styl katalogu skryptów, w haku pre-commit i CI (shfmt -d) oraz po wygenerowaniu skryptu przez agenta, nawet jeśli użytkownik mówi tylko o porządkowaniu skryptu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/shfmt), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0882
  program: shfmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.14.1"
---

# shfmt — formater skryptów powłoki

Parsuje skrypt do drzewa składni i wypisuje go w jednej, deterministycznej postaci — dla powłoki
to samo, co `gofmt` dla Go. Styl domyślny: tabulator na poziom wcięcia, `then` i `do` w linii
`if`/`for`, spacja przed operatorem przekierowania, ale nie po nim. Statyczne binarium Go, offline,
bez pamięci podręcznej; setki plików w ułamku sekundy. Na serwerze Danaco obowiązkowy dla
skryptów trafiających do repozytorium.

## Kiedy sięgać, a kiedy po inny program

- Skrypt `.sh`, `.bash`, `.bats` przed commitem; ujednolicenie stylu katalogu skryptów; kontrola stylu
  w CI i haku.
- Błędy logiki, cytowanie, `rm` na pustej zmiennej — `shellcheck`. Kolejność: najpierw shellcheck
  (błędy), potem shfmt (styl).
- `shfmt -p` nie jest walidatorem POSIX (przepuszcza `[[ ]]`) — przenośność sprawdza `shellcheck -s dash`.
- JS, CSS, JSON, YAML, Markdown — `prettier`; Go — `gofmt`; Python — `ruff format`.
- `danaco-quality-check` nie wywołuje shfmt — wpinaj go obok niej w `lefthook` albo `pre-commit`.

## Sposób użycia

Bez flag wynik idzie na stdout, plik zostaje nietknięty — najbezpieczniejszy podgląd. `-d`
pokazuje różnicę i kończy się kodem 1, `-l` wypisuje tylko nazwy plików do poprawy (kod 1),
`-w` zapisuje w miejscu (bez kopii zapasowej, więc pracuj na czystym drzewie git).

```bash przepis
printf '#!/bin/bash\nif true\nthen\n    echo hi>out.txt\nfi\n' > m.sh
shfmt -d m.sh || echo "kod=$?"
shfmt -w m.sh && shfmt -d m.sh && echo "po -w: czysto"
# oczekiwane: +if true; then
# oczekiwane: +	echo hi >out.txt
# oczekiwane: kod=1
# oczekiwane: po -w: czysto
```

shfmt jest idempotentny — powtórne `-w` niczego nie zmienia, więc nie daje „migoczących” różnic
w hakach.

### Styl: spacje, case, przekierowania

`-i N` — wcięcie N spacji (0 = tabulator), `-ci` — wcięte gałęzie `case`, `-sr` — spacja po
operatorze przekierowania, `-bn` — `&&` i `|` na początku kolejnej linii (tylko w wyrażeniach już
wieloliniowych), `-fn` — klamra funkcji w osobnej linii (przełącznik bez wartości), `-kp` —
zachowuje ręczne wyrównanie kolumn, `-s` — bezpieczne uproszczenia (`$(($j))` → `$((j))`).

```bash przepis
printf 'case $1 in\na) echo a;;\nesac\necho x>plik\n' > c.sh
shfmt -i 2 -ci -sr c.sh
# oczekiwane:   a) echo a ;;
# oczekiwane: echo x > plik
```

Styl ustal raz w `.editorconfig` (sekcja `[*.sh]`, wzór w `assets/editorconfig`), a nie flagami
rozsianymi po hakach i CI — wtedy lokalne uruchomienie i CI dają ten sam wynik. Flagi stylu
podane w wywołaniu wyłączają odczyt `.editorconfig`.

```bash przepis
cp "$SKILL_DIR/assets/editorconfig" .editorconfig
printf 'case $1 in\na) echo a;;\nesac\n' > e.sh
shfmt e.sh | sed -n 2p | sed 's/ /_/g'
# oczekiwane: __a)_echo_a_;;
```

### Całe drzewo i błędy składni

Katalog jako argument: shfmt sam znajduje skrypty po rozszerzeniu i po shebangu (także pliki
bez rozszerzenia); `-f` tylko wypisuje znalezione ścieżki. Pliku z błędem składni nie formatuje
— wypisuje `plik:wiersz:kolumna: opis` na stderr, przetwarza pozostałe pliki i kończy się kodem 1.

```bash przepis
mkdir -p drzewo/pod
printf 'echo  a\n' > drzewo/a.sh
printf '#!/bin/bash\necho  b\n' > drzewo/pod/bez-rozszerzenia
printf 'if [ 1 -eq 1\n' > drzewo/zly.sh
echo notatka > drzewo/n.txt
shfmt -l -w drzewo 2>bledy.txt || echo "kod=$?"
cat bledy.txt; cat drzewo/pod/bez-rozszerzenia
# oczekiwane: drzewo/pod/bez-rozszerzenia
# oczekiwane: zly.sh:1:1: `if <cond>` must be followed by `then`
# oczekiwane: echo b
```

Kod 1 oznacza więc albo różnicę formatu, albo błąd składni — rozróżnisz po treści: różnica ma
nagłówek `diff`, błąd składni postać `plik:wiersz:kolumna:`.

### Stdin

Bez argumentów (albo z `-`) czyta stdin — przydatne do normalizacji skryptu generowanego
programowo. `--filename nazwa.sh` nadaje wejściu nazwę w komunikatach i dopasowanie do
`.editorconfig`.

```bash przepis
printf 'arr=(a b)\n' | shfmt -p --filename s.sh || echo "kod=$?"
printf 'if true;then echo a;fi\n' | shfmt
# oczekiwane: s.sh:1:5: arrays are a bash/mksh/zsh feature; tried parsing as posix
# oczekiwane: if true; then echo a; fi
```

## Pułapki

- Nigdy na plikach `.md`: shfmt parsuje Markdown jako skrypt, potrójne odwrotne apostrofy zamienia
  w `$()` i kończy się kodem 0 — z `-w` cicho niszczy dokument.
- Treść heredoców (`<<EOF`, `<<-EOF`) zostaje bajt w bajt — to dane, nie kod.
- `-mn` (minifikacja) usuwa komentarze bezpowrotnie; tylko do skryptów wstrzykiwanych inline,
  nigdy do plików repozytorium.
- `-w` nadpisuje bez kopii; na nieznanym pliku najpierw podgląd albo `-d`. Na serwerze `rm`
  przenosi do kosza, ale nadpisanie przez `-w` jest nieodwracalne poza gitem.
- Próby rób w `$TMPDIR`, nie w katalogu projektu ani w `~` (zamknięty do zapisu; shfmt sam nic
  tam nie zapisuje).

## Pliki paczki

- `assets/editorconfig` — wzorcowy `.editorconfig` ze stylem skryptów (2 spacje, wcięte `case`);
  skopiuj do korzenia repozytorium jako `.editorconfig`, gdy ustalasz styl projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shfmt` · danaco-id-0882 · plik `SKILL.md`
