---
name: direnv
description: "Ładuje zmienne środowiska i ścieżki projektu z pliku .envrc (skrypt bash) albo .env (direnv 2.37.1): w powłoce człowieka automatycznie przy cd, w skryptach, CI i sesjach agenta jawnie przez direnv exec KATALOG POLECENIE; każda treść .envrc wymaga zatwierdzenia (direnv allow), biblioteka PATH_add, dotenv, source_up, layout python3, strict_env, eksport do bash, json, systemd i GitHub Actions. Używaj zawsze, gdy projekt ma .envrc, gdy polecenie ma działać w środowisku projektu albo gdy trzeba ustawić zmienne i ścieżki per katalog lub klient."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/direnv), offline, bez okna; zgody w XDG_DATA_HOME konta (pamięć podręczna, nie ~); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0691
  program: direnv
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.37.1"
---

# direnv — środowisko projektu z pliku `.envrc`

Wykonuje `.envrc` (zwykły skrypt bash z biblioteką funkcji direnv) z katalogu projektu albo
najbliższego katalogu nadrzędnego i przenosi wynikowe zmienne do uruchamianego polecenia lub
powłoki. Ponieważ `.envrc` to kod, direnv wykona go dopiero po zatwierdzeniu treści
(`direnv allow`), a każda zmiana pliku — także przez `git pull` — blokuje go ponownie.

## Kiedy sięgać, a kiedy po inny program

- Projekt ma `.envrc`: testy, budowa i skrypty uruchamiaj przez `direnv exec . polecenie`.
- Zmienne i ścieżki per katalog: tryb aplikacji, adres bazy testowej, `bin/` projektu w `PATH`,
  wspólne ustawienia klienta dla wielu repozytoriów (`source_up`).
- Wersje interpreterów i narzędzi per projekt — `mise` (może też ustawiać zmienne w `mise.toml`).
- Jednorazowe uruchomienie z samym plikiem `.env`, odczyt i zmiana wpisów `.env` — `dotenv`.
- Sekrety zaszyfrowane w repozytorium — `sops`; do `.envrc` w gicie sekrety nie trafiają.

## Tryb agenta i tryb człowieka

Sesje agenta, skrypty, CI i cron nie mają haka powłoki — samo `cd` niczego nie ładuje. Zawsze
`direnv exec KATALOG POLECENIE` albo `eval "$(direnv export bash)"`. Człowiek w powłoce
interaktywnej dopisuje `eval "$(direnv hook bash)"` do `.bashrc`; zmienne ładują się przy `cd`
i znikają po wyjściu z katalogu.

Zgody leżą w `$XDG_DATA_HOME/direnv/allow` (na serwerze `~/.local` wskazuje na pamięć podręczną
konta, więc zapis działa), konfiguracja w `$DIRENV_CONFIG` (domyślnie `~/.config/direnv` — nowego
pliku konto tam nie założy; ustaw zmienną na katalog projektu albo `$TMPDIR`). Przepisy niżej
ustawiają obie zmienne na katalog przepisu, żeby nie zostawiać zgód w danych konta.

## Sposób użycia

```bash przepis
export XDG_DATA_HOME="$PWD/dane" DIRENV_CONFIG="$PWD/konf"
mkdir -p proj/bin proj/sub && cd proj
printf '#!/bin/sh\necho narzedzie-projektu\n' > bin/narzedzie && chmod +x bin/narzedzie
printf 'export APP_TRYB=dev\nPATH_add bin\n' > .envrc
direnv exec . printenv APP_TRYB 2>&1 || echo "przed allow kod=$?"
direnv allow .
direnv exec . printenv APP_TRYB 2>/dev/null
direnv exec sub narzedzie 2>/dev/null
# oczekiwane: is blocked. Run `direnv allow` to approve its content
# oczekiwane: przed allow kod=1
# oczekiwane: dev
# oczekiwane: narzedzie-projektu
```

Podkatalog bez własnego `.envrc` korzysta z pliku wyżej. Komunikaty `direnv: loading …` idą na
stderr z kodami kolorów — w skryptach `2>/dev/null`. Kod wyjścia polecenia przechodzi przez
`direnv exec`, więc `direnv exec . danaco-quality-check` czy `direnv exec . pytest` są bezpieczne w CI.

```bash przepis
export XDG_DATA_HOME="$PWD/dane" DIRENV_CONFIG="$PWD/konf"
printf 'export A=1\n' > .envrc && direnv allow .
echo 'export B=2' >> .envrc
direnv exec . printenv B 2>/dev/null || echo "po zmianie zablokowany kod=$?"
direnv allow . && direnv exec . sh -c 'exit 7' 2>/dev/null || echo "kod polecenia=$?"
# oczekiwane: po zmianie zablokowany kod=1
# oczekiwane: kod polecenia=7
```

### Wzorcowy `.envrc` i `.env` z sekretami

Wzór w `assets/envrc`: `strict_env` (błąd w pliku zatrzymuje ładowanie — połowiczne środowisko
jest gorsze niż żadne), `source_up_if_exists` (ustawienia klienta z katalogu wyżej),
`dotenv_if_exists .env.lokalne` (sekrety i ustawienia osobiste poza gitem), `watch_file`,
`PATH_add bin`, wartość domyślna nadpisywalna z zewnątrz.

```bash przepis
export XDG_DATA_HOME="$PWD/dane" DIRENV_CONFIG="$PWD/konf"
cp "$SKILL_DIR/assets/envrc" .envrc
printf 'BAZA_NAZWA=sklep\n' > .env.lokalne
direnv allow . && direnv exec . sh -c 'echo "$APP_TRYB $BAZA_NAZWA"' 2>/dev/null
APP_TRYB=test direnv exec . printenv APP_TRYB 2>/dev/null
# oczekiwane: dev sklep
# oczekiwane: test
```

### `strict_env` i wymagane zmienne

`env_vars_required NAZWA` przy braku zmiennej tylko wypisuje komunikat — polecenie i tak się
wykonuje z kodem 0. Gdy brak ma zatrzymać skrypt, sprawdź zmienną w poleceniu (`${X:?}`).
`strict_env` zamienia błąd w `.envrc` w porażkę całego `direnv exec`.

```bash przepis
export XDG_DATA_HOME="$PWD/dane" DIRENV_CONFIG="$PWD/konf"
printf 'env_vars_required KLUCZ_API\n' > .envrc && direnv allow .
direnv exec . true 2>&1 && echo "mimo braku kod=0"
direnv exec . sh -c ': "${KLUCZ_API:?brak KLUCZ_API}"' 2>&1 || echo "własne sprawdzenie kod=$?"
printf 'strict_env\nexport A=1\nfalse\n' > .envrc && direnv allow .
direnv exec . printenv A 2>/dev/null || echo "strict_env kod=$?"
# oczekiwane: env var KLUCZ_API is required but missing/empty
# oczekiwane: mimo braku kod=0
# oczekiwane: własne sprawdzenie kod=2
# oczekiwane: strict_env kod=1
```

### Eksport i diagnostyka

`direnv export bash|json|systemd|gha` wypisuje różnicę środowiska w danym formacie (systemd jako
`EnvironmentFile`, gha do `$GITHUB_ENV`). `direnv status` pokazuje znaleziony plik i stan zgody
(`Found RC allowed 0` — zatwierdzony, `2` — zablokowany przez `deny`; plik zablokowany jest
pomijany po cichu). `direnv prune` usuwa zgody plików, których już nie ma.

## Pułapki

- Przed `direnv allow` przeczytaj `.envrc`, zwłaszcza w cudzym repozytorium — to kod wykonywany
  przez bash.
- `direnv export bash` wypisuje wartości na ekran — przy sekretach wykonuj (`eval`), nie wyświetlaj;
  obecność sprawdzaj bez wartości (`[ -n "$KLUCZ" ] && echo jest`).
- `layout python3` tworzy `.direnv/python-3.13` w projekcie (pierwsze wejście kilka sekund) —
  dopisz `.direnv/` do `.gitignore`.
- Ciężkie operacje w `.envrc` spowalniają każde wejście do katalogu (ostrzeżenie po 5 s) —
  przenieś je do jawnych poleceń.
- Nie nadpisuj w `.envrc` zmiennych serwera (`TMPDIR`, katalogi pamięci podręcznej).

## Pliki paczki

- `references/biblioteka-i-konfiguracja.md` — czytaj, gdy potrzebujesz funkcji biblioteki
  (`source_up`, `find_up`, `expand_path`, `layout`, `on_git_branch`, własne `use_…`), konfiguracji
  `direnv.toml` (zaufane katalogi, sam `.env` bez `.envrc`) albo eksportu do CI i systemd.
- `assets/envrc` — wzorcowy `.envrc` projektu (skopiuj jako `.envrc`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `direnv` · danaco-id-0691 · plik `SKILL.md`
