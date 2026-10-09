---
name: mise
description: "mise 2026.9: odtwarzalne środowisko projektu w jednym pliku mise.toml — przypięte wersje Node, Pythona, Go, Javy i setek narzędzi CLI (backendy core, aqua, npm, cargo), plik blokady z sumami kontrolnymi, zmienne środowiskowe projektu i zadania z zależnościami oraz pomijaniem aktualnych kroków (sources/outputs). Sięgaj przy „przygotuj projekt klienta tak, by każdy miał te same wersje narzędzi”, „projekt wymaga Node 20, a na serwerze jest inny”, „mise.toml”, „mise run”, „zastąp Makefile prostymi zadaniami”."
---

# mise — wersje narzędzi, zmienne i zadania projektu

## 1. Kiedy sięgać, a kiedy nie

mise (dawniej rtx) łączy trzy role: menedżer wersji (jak nvm, pyenv, asdf), zmienne środowiskowe
katalogu (jak direnv) i uruchamiacz zadań (jak make czy just). Konfiguracja to `mise.toml` w
repozytorium projektu.

| Sytuacja | Wybór | Uzasadnienie |
|---|---|---|
| Zwykła praca na serwerze, wersja programu nieistotna | program z `/danaco-nexus/danaco-programs` po nazwie | katalog serwera już go ma; nie instaluj odpowiedników |
| Projekt klienta wymaga konkretnej wersji Node, Pythona, Go, Javy (inna niż na serwerze) | `mise use node@20.18.1` w repozytorium projektu | wersja per katalog, bez zmian w systemie |
| Repozytorium ma już `mise.toml` | `mise trust` → `mise install` → `mise run …` | uszanuj konwencję projektu |
| Tylko Python i jego zależności | `uv` (skill `uv`) | szybszy, zarządza też pakietami |
| Tylko zmienne per katalog | `direnv` (skill `direnv`) | mniej mechanizmu |
| Zadania bez wersjonowania narzędzi | `just` (skill `automatyzacja-zadan-repo`) albo `make` | prostsze, jeśli mise nie jest i tak potrzebne |
| Izolacja procesów, usługi | kontenery | mise nie izoluje, tylko podmienia `PATH` |

Zasada serwera Danaco: narzędzia dla agentów i modeli są w `/danaco-nexus/danaco-programs`; narzędzia, z
których powstaje produkt lub usługa, w `/danaco/uslugi/<usluga>`. mise służy do odtworzenia
środowiska **konkretnego projektu**, nie do instalowania programów na serwerze.

## 2. Uruchamianie i katalogi na danaco-nexus

```bash
mise --version          # 2026.9.15 linux-x64 (2026-09-27); ostrzega o nowszej 2026.9.18 — nie aktualizuj (self-update)
```

`mise` to nakładka `/danaco-nexus/danaco-programs/bin/mise` → `/danaco-nexus/danaco-programs/kod/mise/program/mise`.
Domyślne katalogi konta trafiają poza `~`, bo `~/.local` i `~/.cache` są dowiązaniami do
`/danaco-nexus/danaco-cache/konta/<konto>` (sprawdzone 01.10.2026). Na próby albo zadanie jednorazowe
odizoluj wszystko w katalogu tymczasowym — po pracy usuwasz jeden katalog:

```bash
P="$TMPDIR/mise-proba"; mkdir -p "$P"
export MISE_DATA_DIR=$P/dane MISE_CACHE_DIR=$P/cache MISE_STATE_DIR=$P/stan MISE_CONFIG_DIR=$P/config
mise doctor | sed -n '/^dirs:/,/^$/p'      # wszystkie ścieżki w $P
```

Sieć: serwer ma bezpośredni dostęp do internetu (sprawdzone 01.10.2026), żaden pośrednik nie
jest potrzebny. Gdy klient każe pracować za pośrednikiem, mise honoruje `https_proxy`/`http_proxy`.

Nigdy `mise self-update` ani `mise activate` w plikach konta — wersję mise zmienia właściciel
serwera, a `~` jest zamknięty do zapisu.

## 3. Model działania (co trzeba rozumieć)

1. **Zaufanie per plik.** Każdy nowy `mise.toml`, `mise.local.toml`, `mise.<env>.toml` wymaga
   `mise trust`. Przed zaufaniem mise odmawia każdego polecenia w katalogu („Config files … are
   not trusted. Trust them with `mise trust`”). To ochrona przed `run =` i `[env]` z cudzego
   repozytorium — **przeczytaj plik przed `trust`**.
2. **`install` ≠ `use`.** `mise install x@1` tylko pobiera; `mise use x@1` pobiera i dopisuje
   do `[tools]`. Narzędzie zainstalowane, ale nie zadeklarowane, nie trafi na `PATH`.
3. **Backend decyduje o koszcie.** `mise registry ripgrep` → `aqua:BurntSushi/ripgrep
   asdf:… cargo:ripgrep`. Bez prefiksu wygrywa pierwszy (zwykle `core:` lub `aqua:` — gotowa
   binarka, sekundy). `cargo:`/`go:` kompilują ze źródeł (minuty, CPU) — wybieraj je tylko,
   gdy nie ma binarki, i uruchamiaj przez `nice -n 19 ionice -c3 timeout …`.
4. **Aktywacja bez powłoki interaktywnej.** Agent nie ma `mise activate`; używa
   `mise exec -- polecenie` (jedno wywołanie), `eval "$(mise env)"` (skrypt) albo
   `mise run zadanie`.
5. **Kolejność konfiguracji** (od najsłabszej): globalny `config.toml` w `MISE_CONFIG_DIR` →
   `mise.toml` (w repozytorium) → `mise.local.toml` (w `.gitignore`) → zmienne środowiska.
   `mise config` pokazuje wszystkie aktywne pliki naraz.

## 4. Przepis: odtwarzalne środowisko projektu

Sprawdzone 01.10.2026 (katalog z sekcji 2):

```bash
cd projekt
cat > mise.toml <<'EOF'
[tools]
jq = "1.8.1"
node = "22.23.3"

[env]
NAZWA = "demo"
_.file = ".env"              # zmienne z .env (sekrety — .env w .gitignore)

[tasks.gen]
description = "Generuje wynik z danych"
sources = ["dane.json"]
outputs = ["wynik.txt"]
run = "jq -r .x dane.json > wynik.txt"

[tasks.test]
depends = ["gen"]
run = "test \"$(cat wynik.txt)\" = 7 && echo test OK"
EOF
mise trust
mise install          # node@22.23.3 1,1 s, razem 2 narzędzia w 1,3 s (gotowe binarki)
mise lock             # mise.lock: 14 wpisów platform z sha256 i adresem pobrania
mise ls               # wersja zainstalowana obok żądanej; „(missing)” = brak na dysku
```

Decyzje:

- **Wersje dokładne (`22.23.3`), nie `22` ani `latest`**, w każdym pliku, który trafia do
  repozytorium klienta. `latest` jest dobre tylko w próbie.
- **`mise.lock` do repozytorium.** Zawiera sumy sha256 i adresy dla wszystkich platform (także
  macOS, arm64), więc kolega na laptopie dostanie te same pliki. W CI: `mise install --locked`
  (albo `MISE_LOCKED=1`) — odmowa instalacji spoza lockfile.
- **Sekrety nigdy w `mise.toml`.** `_.file = ".env"` albo `mise.local.toml`, oba w `.gitignore`.
  Uwaga: `mise env` wypisuje także zmienne z `.env` — nie pokazuj jego wyniku w raporcie,
  sprawdzaj `mise env | grep -c NAZWA`.
- **Rozmiar:** jq + Node 22 = 205 MB w `MISE_DATA_DIR`; pełne środowiska języków to setki MB.
  Instaluj tylko to, czego projekt naprawdę używa.

## 5. Przepis: zadania (zamiast Makefile)

Na pliku z sekcji 4 (sprawdzone 01.10.2026):

```bash
mise run test     # [gen] $ jq … → [test] … → test OK   (depends uruchamia gen najpierw)
mise run test     # [gen] sources up-to-date, skipping   (sources/outputs jak w make)
touch dane.json
mise run gen      # [gen] $ jq …                           (źródło nowsze → wykonuje)
echo '{"x":8}' > dane.json; mise run test; echo $?   # 1 — błąd zadania przechodzi na kod wyjścia
mise tasks        # lista z opisami = dokumentacja poleceń projektu
```

Jak projektować zadania:

- **Jedno zadanie = jedna czynność z sensownym kodem wyjścia.** CI i agent opierają się na kodzie
  wyjścia, nie na tekście.
- **`sources`/`outputs` dla kroków kosztownych** (generowanie, budowa) — inaczej każdy `test`
  przebudowuje wszystko. Dla kroków z efektem ubocznym (wdrożenie) nie dawaj `outputs`.
- **`depends` zamiast łańcucha `&&` w `run`.** mise ustali kolejność i uruchomi niezależne
  zależności równolegle (`--jobs`).
- **Polecenia odwołują się do narzędzi z `[tools]`**, nie do ścieżek bezwzględnych — dzięki temu
  zadanie działa identycznie u klienta.
- Zadanie dłuższe niż kilka wierszy — osobny skrypt w `scripts/` wywoływany z `run`.

## 6. Przepis: jednorazowe użycie wersji bez zmian w projekcie

```bash
mise exec node@20 -- node --version            # pobiera, jeśli trzeba, i uruchamia raz
mise exec -- jq --version                      # narzędzia z mise.toml bieżącego katalogu
eval "$(mise env)" && node --version           # w skrypcie: PATH i [env] projektu na resztę skryptu
```

`-g` (zakres globalny) istnieje tylko przy `use`/`install`; `mise exec -g …` kończy się błędem
„unexpected argument '-g'”. `mise exec` sam nic nie zapisuje do `mise.toml`.

## 7. Diagnoza: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Config files in … are not trusted` (także jako „error parsing config file”) | nowy lub zmieniony plik bez `trust` | przeczytaj plik, `mise trust` |
| `WARN x installed but not activated` | `install` zamiast `use` | `mise use x@wersja` |
| narzędzie nadal z `/usr/bin` | brak `mise exec`/`mise env` w tym wywołaniu | `mise exec -- …`, `type -a x` sprawdza kolejność |
| `mise ls` pokazuje `(missing)` | wpis w `mise.toml`, brak plików | `mise install` |
| instalacja trwa minuty i zjada CPU | backend `cargo:`/`go:` | `mise registry x`, wybierz `aqua:`/`ubi:`; inaczej `nice … timeout` |
| różne wersje u różnych osób | `latest`/`22` w `[tools]` albo brak lockfile | wersje dokładne + `mise lock` + `--locked` w CI |
| `mise run` przebudowuje za każdym razem | brak `sources`/`outputs` | dodaj je do kosztownych zadań |
| zadanie nic nie robi mimo zmian | `outputs` nowsze niż źródła (np. po `git checkout`) | `mise run --force zadanie` albo `touch` źródła |
| `Permission denied` przy zapisie | próba zapisu do `~` albo `/danaco-nexus/danaco-programs` | zmienne `MISE_*_DIR` z sekcji 2 |

## 8. Weryfikacja przed oddaniem projektu

1. Świeży klon w `$TMPDIR` z pustymi `MISE_*_DIR` → `mise trust && mise install --locked` — kod 0.
2. `mise ls` — brak `(missing)`, wersje zgodne z `[tools]`.
3. `mise run test` (albo główne zadanie) — kod 0; drugie uruchomienie pomija kroki aktualne.
4. `git status --ignored` — `.env` i `mise.local.toml` ignorowane, `mise.lock` śledzony.
5. `grep -nE 'latest|= "[0-9]+"$' mise.toml` — brak wersji pływających.
6. Sprzątanie: `rm -r "$TMPDIR/mise-proba"` (kosz).

## 9. Łączenie z innymi programami

- `uv`, `node`, `go`, `jdk-21` — po wybraniu wersji języka przez mise zależności projektu
  nadal instaluje jego własny menedżer (`npm ci`, `uv sync`, `go mod download`).
- `direnv` — gdy człowiek pracuje w terminalu: w `.envrc` wpis `eval "$(mise env)"` daje
  aktywację przy wejściu do katalogu.
- `lefthook` — hak może wołać `mise run lint`, wtedy wersje linterów są te z `mise.toml`.
- `just`/`make` — gdy repozytorium już ich używa, nie przenoś zadań do mise bez powodu; mise może
  tylko dostarczyć wersje narzędzi (`mise exec -- just test`).

Licencja: mise — MIT. Pobierane narzędzia mają własne licencje; przy przekazaniu binarek
klientowi sprawdź każdą osobno.
