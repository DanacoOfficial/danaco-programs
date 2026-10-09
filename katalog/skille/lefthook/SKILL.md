---
name: lefthook
description: "lefthook 2.1.14 na serwerze Nexusa — menedżer hooków Gita (odpowiednik pre-commit z ekosystemu Pythona, ale bez zależności językowej): równoległe formatowanie, lintowanie, wykrywanie literówek i sekretów oraz testy uruchamiane automatycznie przy `git commit`/`git push`, z gotowym wzorcem konfiguracji dla repozytoriów Danaco. Sięgaj po ten skill zawsze, gdy zakładasz nowy projekt (obowiązkowy krok — rejestr programów oznacza go `obowiazkowy_dla: nowy-projekt`), gdy trzeba wpiąć bramkę jakości w commit/push, gdy pada „pre-commit\", „git hooks\", „bramka przed commitem\", albo gdy commit przechodzi mimo oczywistych błędów lintera i trzeba sprawdzić/naprawić konfigurację hooków."
---

# lefthook na serwerze Nexusa

## Do czego służy i kiedy sięgać

lefthook uruchamia zestaw poleceń (formatowanie, lintowanie, testy, wykrywanie sekretów) automatycznie w
odpowiedzi na zdarzenia Gita — najczęściej `pre-commit` (przed zapisaniem commita) i `pre-push` (przed
wysłaniem do zdalnego repozytorium). To odpowiednik `pre-commit` (Python) albo `husky` (Node), ale
**niezależny od języka projektu** — jeden statyczny plik binarny w Go, jedna konfiguracja YAML działająca
tak samo dla repozytorium Python, Go, TypeScript czy mieszanego. Na serwerze Nexusa jest to **obowiązkowy
krok zakładania nowego projektu** (rejestr: `obowiazkowy_dla: nowy-projekt`) — każde nowe repozytorium
powinno dostać `lefthook.yml` i `lefthook install` zanim padnie pierwszy prawdziwy commit.

Sięgaj po ten skill, gdy zadanie to:
- zakładanie nowego repozytorium — dociągnięcie i dostosowanie wzorca `lefthook.yml`,
- diagnoza, dlaczego bramka nie zadziałała (hook nie zainstalowany, zła składnia, zły `glob`),
- rozszerzenie istniejącej konfiguracji o nowy krok (kolejny linter, kolejny język w monorepo),
- świadome, jednorazowe pominięcie bramki w wyjątkowej sytuacji (`LEFTHOOK=0`).

### Kiedy NIE używać i czym zastąpić

- **CI/CD uruchamiane na serwerze budowania, niezależnie od lokalnego commita** — lefthook działa **tylko**
  lokalnie, w reakcji na operacje Gita na maszynie dewelopera/agenta; do bramek w potoku CI (GitHub Actions
  itp.) potrzebne są osobne kroki uruchamiające te same narzędzia bezpośrednio, nie przez lefthook.
- **Jednorazowe, ręczne uruchomienie lintera/testów bez związku z commitem** — uruchom narzędzie wprost
  (`ruff check .`, `golangci-lint run`) zamiast owijać to w `lefthook run`.
- **Bramka wymagająca stanu między commitami albo złożonej logiki warunkowej** wykraczającej poza dopasowanie
  plików po glob i sekwencję poleceń powłoki — to już zadanie na własny skrypt wywoływany przez `run:`
  w konfiguracji lefthook, nie na samą konfigurację.

## Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/bin/lefthook --version
→ lefthook version 2.1.14
```
Polecenie `lefthook` jest w PATH przez `/danaco-nexus/danaco-programs/bin`. Program leży pod
`/danaco-nexus/danaco-programs/kod/narzedzia/lefthook` — sam sposób wywołania (`lefthook ...`) się nie zmienia.

**Gotowy wzorzec konfiguracji dla repozytoriów Danaco** leży w `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` —
zestaw kroków `pre-commit` (formatowanie + szybki lint + literówki + sekrety + szybkie testy, równolegle)
i `pre-push` (pełny lint + pełne testy + kontrola granic modułów, sekwencyjnie). Skopiuj go do katalogu
głównego repozytorium, usuń/dostosuj sekcje dla języków, których projekt nie używa, i zainstaluj:
```bash
cp /danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml ./lefthook.yml
lefthook install
```
Klucz `templates.sciezka` we wzorcu ustawia `PATH` na katalogi programów serwera —
**bez tego narzędzia wywoływane przez `run:` nie byłyby widoczne**, bo na serwerze nic nie jest zainstalowane
systemowo poza `/danaco-nexus/danaco-programs` (zasada „bez gotowców" z `programy-serwera-a-agent`). Wzorzec poprawiono 01.10.2026: wcześniej
`templates.sciezka` wskazywał nieistniejące katalogi (`/danaco-nexus/danaco-programs/narzedzia`, `narzedzia-go`,
`kod/go/golangci-lint`); teraz zawiera `/danaco-nexus/danaco-programs/bin` (nakładki wszystkich narzędzi wzorca),
`kod/node/bin`, `kod/go/go/bin` i `bezpieczenstwo` (kopia poprzedniej wersji w katalogu weryfikacji).

## Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `lefthook install` | tworzy/synchronizuje skrypty hooków w `.git/hooks/` na podstawie `lefthook.yml` |
| `lefthook uninstall` | usuwa zainstalowane hooki (konfiguracja YAML zostaje) |
| `lefthook check-install` | sprawdza, czy hooki są zainstalowane i aktualne (do CI/kontroli higieny repo) |
| `lefthook run <hook>` | uruchamia dany hook ręcznie, bez wykonywania faktycznej operacji Gita |
| `lefthook run pre-commit --all-files` | jak wyżej, ale na wszystkich plikach repo, nie tylko zmienionych |
| `lefthook dump` | wypisuje finalną, scaloną konfigurację (przydatne przy `extends`/wielu plikach) |
| `lefthook validate` | sprawdza poprawność składni `lefthook.yml` bez uruchamiania czegokolwiek |
| `lefthook add -d pre-commit` | dodaje katalog `pre-commit/` na skrypty i instaluje hook (alternatywa dla YAML) |

Kluczowe pola w YAML: `glob` (dopasowanie plików po wzorcu, krok pomijany gdy nic nie pasuje),
`run` (polecenie; `{staged_files}` wstawia tylko zmienione, zastagowane pliki), `stage_fixed: true`
(dodaje z powrotem do indeksu pliki poprawione przez formatter), `parallel: true` (kroki hooka biegną
równolegle — szybciej, ale kolejność komunikatów w konsoli się miesza), `exclude` (wyklucza wzorce mimo
dopasowania `glob`), `root` (uruchamia krok w podkatalogu, przydatne w monorepo).

## Przepisy krok po kroku (przetestowane na tym serwerze)

Test wykonano w świeżym repozytorium Git (`git init`) z uproszczoną konfiguracją (`format-sh`/`lint-sh`/
`literowki` — podzbiór wzorca, żeby przepis był szybki do powtórzenia) i plikiem `skrypt.sh` celowo z błędem
literowym i błędem shellcheck.

### 1. Walidacja konfiguracji przed instalacją

```bash
lefthook validate
```
Wynik próby: **`All good`**, <0,01 s. Zawsze pierwszy krok po napisaniu/edycji `lefthook.yml` — łapie błędy
składni YAML i nieznane klucze, zanim `install` w ogóle spróbuje ich użyć.

### 2. Instalacja hooków w świeżym repozytorium

```bash
lefthook install
```
Wynik próby: `sync hooks: ✔️(pre-commit)`, <0,01 s, w `.git/hooks/` pojawił się plik wykonywalny
`pre-commit` (2131 B) — to on faktycznie uruchamia lefthook przy każdym `git commit` od tej pory.

### 3. Kontrola, czy hooki są zainstalowane

```bash
lefthook check-install
```
Brak wyjścia i kod wyjścia 0 oznacza „wszystko zainstalowane poprawnie" — użyteczne jako krok w skrypcie
zakładającym nowy projekt: uruchom po `install` i sprawdź `$?`, zamiast zakładać, że instalacja się udała.

### 4. Ręczne uruchomienie hooka bez commitowania (szybka pętla iteracji)

```bash
lefthook run pre-commit
```
Wynik próby na pliku z błędem literowym i błędem shellcheck: dokładny, czytelny raport per krok —
```
┃  lint-sh ❯
skrypt.sh line 3: SC2086 (info): Double quote to prevent globbing...
exit status 1
┃  literowki ❯
error: `recieve` should be `receive`  (skrypt.sh:2:7)
exit status 2
✔️ format-sh (0.01 s)   🥊 lint-sh (0.00 s)   🥊 literowki (0.01 s)
```
Kod wyjścia całego polecenia: **1** (niezerowy, gdy którykolwiek krok padnie) — dokładnie to sprawdza Git
przed dopuszczeniem commita. `lefthook run` pozwala zobaczyć ten sam wynik bez faktycznego commitowania,
więc jest naturalną pętlą iteracji przy naprawianiu kolejnych zgłoszeń.

### 5. `stage_fixed: true` — formatter naprawia plik i dogrywa poprawkę do indeksu

Krok `format-sh` (`shfmt -w {staged_files}`, `stage_fixed: true`) **faktycznie zmienił plik** w trakcie
`run pre-commit` z przepisu 4 — wejście `if [ $1 = "x" ]\nthen\necho ...\nfi` (wieloliniowe, spacje) zostało
przepisane na `if [ $1 = "x" ]; then\n\techo ...\nfi` (jedna linia, tabulacja) zgodnie ze stylem `shfmt`,
**i ta zmiana trafiła z powrotem do indeksu Gita automatycznie** — nie trzeba było ręcznie robić `git add`
po formatowaniu. To jest sens `stage_fixed: true`: formatter poprawia styl bez przerywania przepływu commita.

### 6. Blokada realnego `git commit` przez niespełnioną bramkę

```bash
git add skrypt.sh
git commit -m "test"
```
Wynik próby: commit **nie powstał** — `git log` po tej próbie nadal pokazywał tylko poprzedni commit;
lefthook wypisał ten sam raport błędów co w przepisie 4 i Git przerwał operację. Dopiero po naprawieniu
literówki (`recieve` → `receive`) **i** poprawieniu cytowania zmiennej (`$1` → `"$1"`, żeby przejść
shellcheck SC2086), `git commit` przeszedł czysto:
```
✔️ format-sh (0.00 s)   ✔️ lint-sh (0.00 s)   ✔️ literowki (0.01 s)
[master bfca08e] poprawka-czysta
```
To jest cała wartość lefthook w codziennej pracy: błędy stylu/literówek/jakości nigdy nie trafiają do
historii repozytorium, bo commit fizycznie się nie tworzy, dopóki wszystkie kroki nie przejdą.

### 7. Świadome pominięcie bramki w wyjątkowej sytuacji

```bash
LEFTHOOK=0 git commit -m "commit z pominieciem bramki"
```
Wynik próby: commit **powstał natychmiast**, żaden krok hooka się nie uruchomił. Używaj tego wyłącznie
świadomie (np. commit WIP na gałęzi roboczej, nigdy niewypychanej) — nadużywanie `LEFTHOOK=0` w codziennej
pracy unieważnia sens posiadania bramki. Analogiczna zmienna `LEFTHOOK_EXCLUDE=nazwa-kroku` pomija
pojedynczy krok, nie cały hook (patrz wzorzec `lefthook.yml`, komentarz na górze pliku).

### 8. Podgląd finalnej, scalonej konfiguracji

```bash
lefthook dump
```
Wynik próby: pełny YAML z rozwiniętymi szablonami (`{sciezka}` podstawione w `run:`) i znormalizowaną
strukturą — przydatne przy debugowaniu, gdy konfiguracja korzysta z `extends`/wielu plików i nie jest od
razu jasne, jaki jest faktyczny, złożony zestaw kroków.

### 9. Odinstalowanie hooków (np. przed przepisaniem konfiguracji od zera)

```bash
lefthook uninstall
```
Wynik próby: plik `.git/hooks/pre-commit` **zniknął** (katalog `hooks/` po tej operacji zawierał tylko
pliki `.sample` dostarczane domyślnie przez Git) — sam plik `lefthook.yml` pozostaje nietknięty, to tylko
odczepienie hooków od Gita, nie usunięcie konfiguracji.

### 10. Zakładanie nowego projektu (pełna sekwencja z wzorca Danaco)

```bash
cd /sciezka/do/nowego/projektu
cp /danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml ./lefthook.yml
# usuń/dostosuj sekcje dla języków, których projekt faktycznie nie ma (Go/TS/Python)
lefthook validate
lefthook install
lefthook check-install
```
Ta sekwencja to **obowiązkowy krok** przy zakładaniu nowego repozytorium na serwerze Nexusa — rób go zaraz
po `git init`, przed pierwszym realnym commitem, żeby żaden wczesny commit nie ominął bramki przez
przeoczenie.

### 11. Pełny wzorzec Danaco na prawdziwym commicie (sprawdzone 01.10.2026)

```bash
git init -q repo && cd repo
cp /danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml . && lefthook validate && lefthook install
# All good / sync hooks: ✔️(pre-commit, pre-push)
printf 'import os\n\n\ndef suma(a,b):\n    return a+b\n' > kod.py
printf 'def test_suma():\n    from kod import suma\n    assert suma(2, 2) == 4\n' > test_kod.py
printf '#!/bin/sh\necho $1\n' > skrypt.sh
git add -A && git commit -m "start"          # kod 1 – commit zablokowany
```

Wynik bramki (0,22 s łącznie, kroki równolegle): ✔️ `format-sh`, `format-python`, `literowki`,
`format-web`, `testy-python` (`1 passed`), `sekrety` (gitleaks: `no leaks found`); 🥊 `lint-python`
(`F401 'os' imported but unused`), 🥊 `lint-sh` (`SC2086 Double quote to prevent globbing`). Po
poprawkach (`echo "$1"`, usunięty import) commit przechodzi. Formatery (`ruff format`, `shfmt`) poprawiły
pliki same i dołożyły je do indeksu (`stage_fixed`).

### 12. `stage_fixed` w praktyce – commit zawiera wersję po formatowaniu

```bash
printf 'def razy(a,b):\n  return a*b\n' > kod2.py && git add kod2.py && git commit -qm "feat: mnozenie"
cat kod2.py                 # def razy(a, b):\n    return a * b   ← w repozytorium już sformatowane
```

Bez `stage_fixed: true` formater zmieniłby plik w katalogu roboczym, ale commit zawierałby starą wersję
(różnica widoczna w `git status`). Uwaga: przy częściowo zaindeksowanych plikach (`git add -p`)
`stage_fixed` dołoży cały plik.

### 13. Hook `commit-msg` – wymuszenie formatu wiadomości (Conventional Commits)

```yaml
commit-msg:
  jobs:
    - name: format-wiadomosci
      run: |
        head -1 {1} | grep -qE '^(feat|fix|docs|refactor|test|chore|perf|build|ci)(\([a-z0-9-]+\))?!?: .{3,72}$' \
          || { echo "Wiadomość musi mieć postać: typ(zakres): opis (feat, fix, docs…)"; exit 1; }
```

`{1}` to pierwszy argument hooka – ścieżka pliku z wiadomością. Po `lefthook install`: `git commit -m
"poprawki"` → kod 1 i komunikat; `git commit -m "feat(kod): funkcja suma"` → przechodzi (sprawdzone).
Format Conventional Commits pozwala potem generować dziennik zmian (`git-cliff`) i numer wersji.

### 14. Wyjątki lokalne, pomijanie kroków, uruchamianie wybranych

```yaml
# lefthook-local.yml (w .gitignore, nie w repozytorium) – nadpisuje lefthook.yml tylko u Ciebie
pre-commit:
  jobs:
    - name: testy-python
      skip: true
```

```bash
git commit -m "chore: …"                                   # │ testy-python (skip) by condition
LEFTHOOK_EXCLUDE=sekrety,testy-python lefthook run pre-commit --all-files   # 0,08 s, bez dwóch kroków
lefthook run pre-commit --job lint-python --all-files --no-tty            # tylko jeden krok
```

Kroki bez pasujących plików pokazują `(skip) no files for inspection` – to nie błąd. `LEFTHOOK=0`
wyłącza wszystko (wyjątek, nie norma), `LEFTHOOK_EXCLUDE` – wybrane kroki lub tagi. `--no-tty`
(i brak terminala w zadaniach agenta) daje prostsze wyjście, ale ramki i kody kolorów zostają –
`NO_COLOR=1` ich nie usuwa; do czytelnych dzienników filtruj linie `✔️`/`🥊`.

### 15. Ta sama bramka w CI i w skrypcie agenta

```bash
lefthook run pre-commit --all-files --no-tty && lefthook run pre-push --all-files --no-tty
echo $?          # 0 = wszystkie kroki przeszły
```

W CI (Forgejo/GitHub Actions) nie instaluj hooków – uruchamiaj `lefthook run … --all-files`, żeby
sprawdzić całe repozytorium tymi samymi regułami co lokalnie. Agent przed oddaniem pracy robi to samo:
jedno polecenie zamiast pamiętania listy linterów i testów projektu.

### 16. Monorepo – osobne kroki dla podkatalogów (`root`)

```yaml
pre-commit:
  parallel: true
  jobs:
    - name: api-lint
      root: "apps/api/"
      glob: "*.py"
      run: "ruff check {staged_files}"
    - name: web-format
      root: "apps/web/"
      glob: "*.ts"
      run: "prettier --check {staged_files}"
```

Próba: commit z `apps/api/a.py` i `apps/web/b.ts` – krok `api-lint` dostał `./a.py`, `web-format` –
`./b.ts` (ścieżki **względem `root`**, polecenie uruchomione w tym katalogu, więc działa konfiguracja
narzędzi z podprojektu: `pyproject.toml`, `.prettierrc`). Plik spoza `root` nie uruchamia kroku.
Do repozytoriów z wieloma zespołami: `extends:` z plikami `lefthook.yml` w podkatalogach albo osobne
kroki z `root` jak wyżej.

## Jakość na poziomie studia i wydajność

- `parallel: true` w `pre-commit` (jak we wzorcu) skraca czas bramki — kroki formatowania/lintowania/
  literówek/sekretów biegną naraz zamiast po kolei; koszt to wymieszana kolejność wypisywanych komunikatów,
  co jest akceptowalne, bo lefthook i tak grupuje wynik na końcu w czytelne podsumowanie per krok.
- `pre-push` sekwencyjnie (`parallel: false` we wzorcu) jest świadomym wyborem: pełne testy i pełny lint
  są cięższe i lepiej nie obciążać maszyny wieloma ciężkimi procesami naraz tuż przed wypchnięciem, gdy i tak
  liczy się poprawność wyniku bardziej niż czas.
- Test na małym pliku (3 kroki) to rzędu **10–20 ms** łącznie — narzut samego lefthook jest pomijalny,
  realny czas bramki determinują uruchamiane narzędzia (testy, pełny lint), nie sam menedżer hooków.

## Pułapki i typowe błędy

- **`run:` wywołuje polecenie spoza PATH** — bez sekcji `templates.sciezka` (albo równoważnego ustawienia
  `PATH` na początku `run:`) narzędzia z `/danaco-nexus/danaco-programs/*` nie będą widoczne wewnątrz hooka, bo powłoka
  hooka nie dziedziczy interaktywnego PATH powłoki — zawsze zaczynaj `run:` od `{sciezka}` jak we wzorcu.
- **Zapomniany `lefthook install` po sklonowaniu repozytorium** — plik `lefthook.yml` w repo **nie** aktywuje
  się sam; każdy, kto klonuje repo (człowiek albo agent), musi wykonać `lefthook install` osobno. Rozważ
  dopisanie tego kroku do skryptu bootstrapującego projekt (`zbuduj.sh` czy podobny).
- **`glob` nie dopasowuje niczego, krok cicho pomijany** — to zamierzone zachowanie (krok bez pasujących
  plików nie uruchamia się wcale, nie „przechodzi pusto"), ale bywa mylone z błędem konfiguracji; sprawdzaj
  przez `lefthook run <hook> --all-files`, czy krok w ogóle się odpala na pełnym repozytorium.
- **`core.hooksPath` ustawione przez inne narzędzie (np. husky)** – `lefthook install` kończy się kodem 1:
  `core.hooksPath is set locally to '.husky' … Custom hooks paths are not supported by default.` Wybór:
  `lefthook install --reset-hooks-path` (przejęcie hooków), `git config --unset-all --local core.hooksPath`
  albo `lefthook install --force` (instalacja do `.husky/` – dwa menedżery naraz, unikaj). Sprawdzone.
- **Narzut** pustego commita z hookiem `commit-msg`: 0,016 s – lefthook sam w sobie nie spowalnia pracy;
  wolne są dopiero uruchamiane narzędzia (testy, pełny lint, `gitleaks` ok. 0,1–0,2 s).
- **`lefthook-local.yml` trafia do repozytorium** – dopisz go do `.gitignore`; inaczej Twoje wyłączenia
  kroków obowiązują cały zespół.
- **Formatery na plikach częściowo zaindeksowanych** (`git add -p`) – `stage_fixed` doda cały plik do
  commita; przy pracy porcjami uruchom formatowanie przed `git add -p`.
- **Nadużywanie `LEFTHOOK=0`** zamiast naprawy — bramka istnieje po to, żeby błędy nie trafiały do historii;
  traktuj pominięcie jako wyjątek do udokumentowania w commicie, nie jako standardowy tryb pracy.

## Łączenie z innymi programami i sprawdzanie wyniku

- Wzorzec `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` łączy w jednym pliku: `goimports`, `ruff`, `prettier`,
  `shfmt` (formatowanie), `ruff check`, `eslint`, `golangci-lint`, `shellcheck` (lint), `typos` (literówki),
  `gitleaks` (sekrety), `go test`/`vitest`/`pytest` (testy), `tsc`/`depcruise` (typy i granice modułów w
  `pre-push`) — lefthook jest tu warstwą spinającą, nie zastępuje żadnego z tych narzędzi.
- `git-cliff` – dziennik zmian (`CHANGELOG.md`) z wiadomości w formacie wymuszonym przez `commit-msg` (przepis 13).
- `gitleaks` – skan sekretów w `pre-commit` (zaindeksowane) i `pre-push` (historia od ostatniego wypchnięcia);
  wynik z `--redact`, więc sekret nie trafia do dziennika.
- `serena`, agenci kodu – po edycjach agent uruchamia `lefthook run pre-commit --all-files` jak człowiek.
- **Sprawdzanie wyniku**: kod wyjścia `lefthook run <hook>` (0 = wszystko przeszło); po `install` sprawdź
  `check-install`; po zmianie konfiguracji zawsze `validate` przed `install`.

## Checklista

- [ ] `lefthook.yml` z wzorca Danaco, dostosowany do języków projektu; `lefthook validate`.
- [ ] `lefthook install` po każdym sklonowaniu (także przez agenta); `lefthook check-install` w skrypcie startowym.
- [ ] `pre-commit` szybki i równoległy (formatowanie, lint zmienionych plików, sekrety, testy powiązane),
      `pre-push` pełny i sekwencyjny; `commit-msg` z formatem wiadomości.
- [ ] `lefthook-local.yml` w `.gitignore`; pominięcia (`LEFTHOOK=0`) opisane w commicie.
- [ ] W CI `lefthook run … --all-files --no-tty` – te same reguły co lokalnie.
- [ ] Po zmianie wzorca lub narzędzi: próbny commit w kopii repozytorium (przepis 11).

## Ścieżka nauki

1. Przepisy 1–4 i 11 – instalacja, kontrola, ręczne uruchamianie, wzorzec na prawdziwym commicie.
2. Przepisy 5–7, 12 – formatowanie z `stage_fixed`, blokada commita, świadome pominięcie.
3. Przepisy 8–10, 13–14 – konfiguracja scalona, `commit-msg`, wyjątki lokalne.
4. Przepisy 15–16 – ta sama bramka w CI i u agenta, monorepo.

Zasada: bramka ma być szybka (sekundy) – wszystko, co trwa dłużej, przenieś do `pre-push` albo CI,
inaczej ludzie i agenci zaczną ją omijać.

## Licencja

lefthook — MIT (wolne oprogramowanie, użycie komercyjne bez ograniczeń).
