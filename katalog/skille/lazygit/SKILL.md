---
name: lazygit
description: "lazygit 0.65.1 to terminalowy interfejs git dla człowieka: dodawanie wybranych linii i fragmentów zmian, interaktywny rebase (squash, fixup, kolejność), cherry-pick, konflikty scalania, cofanie przez reflog, własne polecenia pod klawiszami i diffy przez deltę. Sięgaj po ten skill przy zleceniach: jak to zrobić w lazygit, skonfiguruj lazygit (config.yml, customCommands, diffRenderers), sprawdź plik konfiguracji lazygit, ściąga klawiszy, odpowiednik operacji lazygit w poleceniach git. Interfejs wymaga prawdziwego terminala, więc agent go nie obsłuży i używa git, a poprawność pliku konfiguracji sprawdzi bez terminala przez uruchomienie z -ucd i -ucf. GitHub obsługuje gh."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0770
  program: lazygit
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.65.1"
---

# lazygit — terminalowy interfejs git dla człowieka

lazygit rysuje w jednym oknie terminala panele Status, Files, Branches, Commits i Stash z podglądem diffu;
większość operacji git to jeden klawisz na zaznaczonym elemencie. Jest szybki dla człowieka przy wyborze linii do
commitu, interaktywnym rebase i konfliktach. **Agent bez terminala nie może go obsługiwać** — wykonuje te same czynności
poleceniami `git`, a lazygit służy mu do trzech rzeczy: podania człowiekowi instrukcji „jak to zrobić w lazygit”,
napisania i sprawdzenia pliku konfiguracji oraz przełożenia operacji na polecenia git.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lazygit` → `/danaco-nexus/danaco-programs/bin/lazygit`, wersja 0.65.1, git 2.53.0 |
| domyślny katalog konfiguracji | `~/.config/lazygit` (`lazygit --print-config-dir`); katalog domowy konta jest zamknięty do zapisu |
| własna konfiguracja | `-ucd KATALOG` (katalog) i `-ucf PLIK[,PLIK]` (pliki, późniejsze nadpisują); nakładka `bin/lazygit` bez `-ucd` sama podaje `$DANACO_KONTO/lazygit` (`~/.config` nie powstaje) |
| stan programu | `XDG_STATE_HOME` w pamięci konta (`…/danaco-cache/konta/<konto>/local/state`) |
| pliki tymczasowe | `TMPDIR` konta |
| bez terminala | start kończy się błędem `open /dev/tty: no such device or address` i kodem 1 |

## Zasady pracy

1. **Nie uruchamiaj lazygit do pracy agenta.** Bez terminala kończy się błędem, w pseudoterminalu czeka na odpowiedzi
   terminala. Wynik daje `git` (`references/odpowiedniki-git.md`).
2. **Konfigurację trzymaj poza `~`:** w repozytorium (np. `narzedzia/lazygit.yml`) i wołaj z `-ucd KATALOG_W_TMPDIR
   -ucf PLIK` (ścieżka bezwzględna, bo `-p` przechodzi do repozytorium przed wczytaniem pliku). Bez `-ucd` nakładka podaje katalog konta (`/danaco-nexus/danaco-cache/accounts/<konto>/lazygit`), więc `~` zostaje nietknięty.
3. **Plik konfiguracji sprawdzisz bez terminala:** błędny plik daje komunikat `The config at … has a validation error`
   z opisem klucza, poprawny dochodzi do błędu terminala (przepisy 3 i 4). Komunikat walidacji pojawia się
   przed jakąkolwiek zmianą w repozytorium.
4. **Diffy przez deltę ustawia lista `git.diffRenderers`** (typy `stdinFilter`, `extDiff`, `rawGit`); dawne `git.paging.*`
   usunięto w tej wersji. Wpis `stdinFilter` wymaga `command` i nie przyjmuje `args`.
5. **Wyłącz sprawdzanie aktualizacji:** `update: {method: never}`; program jest instalowany centralnie.
6. **Operacje destrukcyjne (reset, rebase wypchniętej gałęzi, `x`) wymagają uzgodnienia z człowiekiem.** Cofanie `z` działa
   przez reflog i nie przywraca niezatwierdzonych zmian w plikach.

## Procedura: instrukcja dla człowieka

1. Ustal czynność (częściowy commit, squash, cherry-pick, konflikt).
2. Podaj kroki z `references/klawisze-i-przepisy.md`, zaczynając od panelu (`1`–`5`) i klawisza `?` (menu klawiszy
   bieżącego panelu).
3. Dodaj odpowiednik w git dla czynności, które agent ma wykonać sam.

## Przepisy

### Przepis 1: wersja i opcje

```bash przepis
lazygit --version > wersja.txt
lazygit --help > pomoc.txt 2>&1
grep -o 'version=[0-9.]*' wersja.txt
for o in --path --filter --debug --logs; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: version=0.65.1
# oczekiwane: opcja --path
# oczekiwane: opcja --filter
```

### Przepis 2: domyślna konfiguracja jako punkt odniesienia

```bash przepis
lazygit -c > domyslna.yml
grep -c 'diffRenderers' domyslna.yml
grep -m1 'method: prompt' domyslna.yml
# oczekiwane: 1
# oczekiwane: method: prompt
```

### Przepis 3: błędny plik konfiguracji wykrywany bez terminala

```bash przepis
git init -q repo
cat > zly.yml <<'EOF'
customCommands:
  - key: "<c-b>"
    context: "nieistnieje"
    command: "echo x"
EOF
mkdir konf
timeout 20 lazygit -ucd "$PWD/konf" -ucf "$PWD/zly.yml" -p repo < /dev/null > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'has a validation error' wynik.txt
grep -m1 -o "Unknown context 'nieistnieje'" wynik.txt
# oczekiwane: kod=1
# oczekiwane: has a validation error
# oczekiwane: Unknown context 'nieistnieje'
```

### Przepis 4: poprawny plik przechodzi walidację i zatrzymuje się dopiero na braku terminala

```bash przepis
git init -q repo
cat > ok.yml <<'EOF'
gui:
  language: pl
update:
  method: never
git:
  diffRenderers:
    - type: stdinFilter
      command: cat
customCommands:
  - key: "<c-b>"
    context: "global"
    command: "echo ok"
    output: popup
EOF
mkdir konf
timeout 20 lazygit -ucd "$PWD/konf" -ucf "$PWD/ok.yml" -p repo < /dev/null > wynik.txt 2>&1 || echo "kod=$?"
grep -c 'validation error' wynik.txt || true
grep -m1 -o 'open /dev/tty' wynik.txt
# oczekiwane: kod=1
# oczekiwane: 0
# oczekiwane: open /dev/tty
```

### Przepis 5: częściowy commit bez lazygit (odpowiednik wyboru fragmentu)

```bash przepis
git init -q repo && cd repo
git config user.email agent@example.invalid
git config user.name agent
seq 1 30 > liczby.txt && git add liczby.txt && git commit -qm liczby
sed -i '2s/.*/DWA/; 28s/.*/DWADZIESCIA_OSIEM/' liczby.txt
printf 'y\nn\n' | git add -p liczby.txt > /dev/null
echo "w indeksie:"; git diff --cached | grep -E '^[-+][^-+]'
echo "w katalogu roboczym:"; git diff | grep -E '^[-+][^-+]'
# oczekiwane: +DWA
# oczekiwane: +DWADZIESCIA_OSIEM
```

### Przepis 6: cofnięcie pomyłki przez reflog (odpowiednik `z`)

```bash przepis
git init -q repo && cd repo
git config user.email agent@example.invalid
git config user.name agent
echo a > a.txt && git add a.txt && git commit -qm pierwszy
echo b > b.txt && git add b.txt && git commit -qm drugi
git reset -q --hard HEAD~1
echo "po resecie: $(git log --oneline | wc -l) commit"
git reset -q --hard 'HEAD@{1}'
echo "po cofnięciu: $(git log --oneline | wc -l) commity"
# oczekiwane: po resecie: 1 commit
# oczekiwane: po cofnięciu: 2 commity
```

### Przepis 7: fixup i autosquash bez edytora (odpowiednik `f` na commicie)

```bash przepis
git init -q repo && cd repo
git config user.email agent@example.invalid
git config user.name agent
echo a > f.txt && git add f.txt && git commit -qm funkcja
echo b >> f.txt && git commit -qam "fixup! funkcja"
GIT_SEQUENCE_EDITOR=true git rebase -q -i --autosquash --root
git log --oneline | wc -l
# oczekiwane: 1
```

### Przepis 8: uzupełnianie w powłoce

```bash przepis
lazygit completion bash > uzupelnianie.bash
head -n 1 uzupelnianie.bash
# oczekiwane: # bash completion for lazygit
```

### Przepis 9: uruchomienie interfejsu

```bash przepis-bez-uruchomienia
# powód: interfejs pełnoekranowy wymaga prawdziwego terminala
lazygit -ucd "$PWD/konf" -ucf narzedzia/lazygit.yml -p /sciezka/repo
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `open /dev/tty: no such device or address` | brak terminala | nie uruchamiaj w automatyzacji, użyj `git` |
| proces wisi w pseudoterminalu | program czeka na odpowiedzi terminala | przerwij, użyj `git` |
| `The config at … has a validation error` | zły klucz lub wartość w YAML | popraw według treści komunikatu |
| delta nie działa po aktualizacji | stary klucz `git.paging.*` | `git.diffRenderers` z `type: stdinFilter` |
| `~/.config/lazygit` nie powstaje, a konfiguracja leży w katalogu konta | nakładka dodaje `-ucd` | własny katalog: `-ucd KATALOG_W_TMPDIR` (ma pierwszeństwo przed nakładką) |
| commit bez haków niechcący | klawisz `w` zamiast `c` | `z` albo `git reset --soft HEAD~1` |
| pytanie o aktualizację | `update.method: prompt` | `update: {method: never}` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/klawisze-i-przepisy.md](references/klawisze-i-przepisy.md) | gdy podajesz człowiekowi instrukcję obsługi: panele, klawisze i kroki typowych czynności |
| [references/odpowiedniki-git.md](references/odpowiedniki-git.md) | gdy czynność z lazygit musisz wykonać sam poleceniami git |
| [references/konfiguracja.md](references/konfiguracja.md) | gdy piszesz lub sprawdzasz config.yml: diffRenderers, customCommands, język, aktualizacje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lazygit` · danaco-id-0770 · plik `SKILL.md`
