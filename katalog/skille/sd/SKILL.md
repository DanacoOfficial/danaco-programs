---
name: sd
description: "sd 1.0.0 — wyszukaj i zamień w plikach albo w strumieniu prostszą składnią niż sed: regex Rust z grupami `${1}` i `${nazwa}` albo dosłowny tekst (`-F`), bez ucieczek ukośników, z podglądem `-p`, limitem podmian `-n`, flagami `-f i/w/m/s` i trybem całego pliku `-A` dla wzorców przez kilka linii. Domyślnie zapisuje pliki w miejscu (podmienia plik — traci ACL). Sięgaj po ten skill przy „zamiana napisu w wielu plikach”, „search and replace”, „podgląd zmian przed zapisem”, „zamiana z grupami regex bez składni sed”, „zmień adres/domenę/wersję we wszystkich plikach”, „usuń powtarzalny fragment”, „popraw separator albo cudzysłowy”. Nie do zmian świadomych składni kodu — to ast-grep; nie myl z sd-cpp (Stable Diffusion)."
---

# sd 1.0.0 — wyszukaj i zamień bez składni sed

`sd` robi jedną rzecz: znajduje wzorzec (regex silnika Rust albo dosłowny tekst) i zamienia go na
podany tekst — w plikach (zapis w miejscu) albo w potoku. Na serwerze Danaco to pojedyncza statyczna
binarka. Nazwa bywa mylona z `sd-cpp` (generowanie obrazów, inny skill) — to zupełnie inny program.

## 1. Do czego służy i kiedy go używać

- **Masowa zamiana tekstu w plikach**: stary adres API, domena, numer wersji, nazwa stałej —
  po znalezieniu plików przez `rg -l` (przepis 12).
- **Zamiana z grupami** bez ucieczek: `sd '(\w+)_stara' '${1}_nowa'` zamiast
  `sed -E 's/([[:alnum:]_]+)_stara/\1_nowa/g'`.
- **Dosłowny tekst ze znakami specjalnymi** (`(100$)`, `a.b[0]`, ścieżki z `/`) przez `-F` — bez
  ucieczek i bez wybierania innego ogranicznika jak w `sed 's|…|…|'`.
- **Wzorce przez kilka linii** (`-A`): usunięcie bloku, sklejenie linii.
- **Filtr w potoku**: `polecenie | sd 'x' 'y'` — plik nie jest ruszany.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Zmiana świadoma składni (argument wywołania, tylko kod, nie komentarze i stringi) | `ast-grep` (albo `comby` — szablony rozumiejące nawiasy) |
| Tylko podgląd zamiany w wielu plikach z numerami linii | `rg PATTERN -r ZAMIANA` — nie dotyka plików |
| Edycja strumienia wiersz po wierszu z adresami, usuwaniem linii, wieloma poleceniami | `sed` (GNU sed 4.9) |
| Przekształcenia na polach i rekordach, liczenie | `awk` (gawk 5.3.2) |
| Wzorce z wsteczną referencją `\1` albo lookaround we wzorcu | znalezienie: `rg -P` (PCRE2); zamiana: `sed -E` (wsteczne referencje), `perl -pe` (lookaround; systemowy `/usr/bin/perl`, spoza katalogu programów) — silnik sd ich nie obsługuje |
| Zmiana wartości w JSON / YAML | `jq`, `yq` — zamiana tekstowa psuje cudzysłowy i strukturę |
| Pliki z ACL i cudzym właścicielem (np. `/danaco-nexus/danaco-programs/katalog`) | potok `sd … < plik > tmp` i `cat tmp > plik` (przepis 11) — zapis w miejscu przez sd podmienia plik |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `sd` → `/danaco-nexus/danaco-programs/bin/sd` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/sd` |
| Program | ELF x86-64, `static-pie` — bez bibliotek zewnętrznych, bez nakładki i zmiennych |
| Wersja | `sd --version` → `sd 1.0.0` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, wpis `sd` (dział `kod`); wywołanie z rejestru: `sd -F -p 'api/v1/' 'api/v2/' $(rg -l -F 'api/v1/' src/)` — działa tylko dla ścieżek bez spacji (przepis 12) |
| Konfiguracja | brak plików konfiguracyjnych i zmiennych środowiska |
| Pomoc | `sd --help` (pełna), `sd -h` (skrócona) |

## 3. Pliki tymczasowe i pamięć podręczna

- sd nie ma pamięci podręcznej ani konfiguracji. Przy zapisie w miejscu tworzy obok pliku plik
  tymczasowy i podmienia nim oryginał (sprawdzone: po `sd` plik ma **nowy numer i-węzła**, prawa `640`
  zachowane, lista ACL — utracona, przepis 11).
- Plik jest przepisywany **nawet bez żadnego trafienia**: po `sd NIEMA Y plik` i-węzeł i czas
  modyfikacji się zmieniły, kod wyjścia 0. Narzędzia działające na czasach modyfikacji (make,
  watchexec, bramka z pamięcią zależną od hashy — ta akurat patrzy na treść) mogą uznać plik za
  zmieniony. Zawężaj listę plików przez `rg -l` do tych, które naprawdę zawierają wzorzec.
- Kopie robocze do prób i pliki pośrednie potoku trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`),
  np. `sd 'a' 'b' < plik > "$TMPDIR/plik.nowy"`. Nigdy w `~` (zamknięty do zapisu). sd nie tworzy kopii
  zapasowej — przed masową zmianą poza gitem zrób ją sam: `cp -a katalog "$TMPDIR/kopia-$(date +%s)"`.

## 4. Przegląd opcji i podkomend

Składnia: `sd [OPCJE] SZUKAJ ZAMIEŃ [PLIKI…]` — bez plików czyta stdin i pisze na stdout.

| Opcja | Działanie (sprawdzone na 1.0.0) |
|---|---|
| (pliki podane) | zapis w miejscu natychmiast, bez pytania |
| `-p`, `--preview` | nic nie zapisuje; wypisuje treść pliku po zmianie (w potoku bez kolorów i oznaczeń), przy kilku plikach z nagłówkami `----- FILE ścieżka -----` |
| `-F`, `--fixed-strings` | SZUKAJ i ZAMIEŃ dosłownie; `$1` i `\n` w ZAMIEŃ też dosłownie |
| `-n`, `--max-replacements N` | limit podmian — **w trybie liniowym na linię**, z `-A` na plik (przepis 7); `0` = bez limitu |
| `-f`, `--flags LITERY` | `c` wielkość liter ma znaczenie (domyślnie), `i` bez znaczenia, `w` całe słowa, `m` wielowierszowe `^`/`$`, `s` kropka łapie `\n`, `e` wyłącza wielowierszowość; łączone, np. `-f iw` |
| `-A`, `--across` | cały plik jako jeden tekst — wzorce przez granice linii; więcej pamięci, bez strumieniowania |
| `-h`, `--help`, `-V`, `--version` | pomoc, wersja |

Składnia zamiennika (tryb regex): `$1`, `${1}`, `${nazwa}` dla `(?P<nazwa>…)`, `$$` — dosłowny `$`,
`\n`, `\t` — znak nowej linii i tabulator. Przy `$1` sklejonym z literą lub `_` sd 1.0 odmawia pracy:
`error: The numbered capture group $1 in the replacement text is ambiguous` (kod 1, plik nietknięty).

Silnik regex (Rust `regex`): klasy `\w \d \s \b`, Unicode (kropka łapie „ż”, `-f i` działa na „Ł/ł”),
kwantyfikatory leniwe `*?`, grupy nazwane, flagi w linii `(?i)`, `(?s)`. **Brak** wstecznych referencji
we wzorcu (`\1`) i lookaround (`(?=…)`, `(?<=…)`) — błąd `invalid regex … not supported`, kod 1.

Kody wyjścia: `0` — sukces (także gdy nic nie zamieniono); `1` — błąd wzorca, zamiennika albo ścieżki
(`error: invalid path: …`, `Is a directory (os error 21)`).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 na sd 1.0.0 w katalogu `$TMPDIR/sd` na pliku `wzor.txt`:

```text
kwota_stara = 100
inny_kwota_stara = 200
# TODO: przelicz kwota_stara na EUR
lista = [kwota_stara, inny_kwota_stara]
```

### Przepis 1. Zamiana z podglądem, potem zapis

```bash
sd -p kwota_stara kwota_nowa wzor.txt        # nic nie zapisuje
cp wzor.txt a.txt && sd kwota_stara kwota_nowa a.txt && cat a.txt
```

Podgląd w potoku wypisał gotową treść pliku (4 linie, bez oznaczeń zmian), `cmp` potwierdził, że plik
się nie zmienił. Zapis zamienił **wszystkie** wystąpienia, także wewnątrz `inny_kwota_stara` →
`inny_kwota_nowa` — sd dopasowuje podciągi. Do przeglądu różnic użyj `diff` albo `git diff`, bo `-p`
nie zaznacza, co się zmieniło.

### Przepis 2. Tylko całe słowa (`-f w`)

```bash
cp wzor.txt a.txt && sd -f w kwota_stara ZMIENIONE a.txt && cat a.txt
```

Wynik: `ZMIENIONE = 100`, `inny_kwota_stara = 200` bez zmian, w liście tylko pierwszy element. `_` jest
znakiem słowa, więc `inny_kwota_stara` nie ma granicy słowa przed `kwota`. Przy zmianie nazw
identyfikatorów zaczynaj od `-f w`.

### Przepis 3. Grupy przechwytujące i pułapka `$1_`

```bash
cp wzor.txt a.txt && sd '(\w+)_stara' '${1}_aktualna' a.txt           # dobrze
sd '(\w+)_stara' '$1_aktualna' a.txt; echo $?                          # błąd, kod 1
echo 'kwota_stara' | sd '(?P<pref>\w+)_stara' '${pref}_v2'             # kwota_v2
echo 'cena 5' | sd '(\d+)' '$$${1}'                                    # cena $5
```

Wynik: `kwota_aktualna`, `inny_kwota_aktualna`. Wersja bez klamer kończy się komunikatem
`The numbered capture group $1 in the replacement text is ambiguous. hint: Use curly braces…` i nie
zmienia pliku. Zawsze pisz `${1}`. Dosłowny znak dolara to `$$`.

### Przepis 4. Tekst ze znakami specjalnymi (`-F`)

```bash
echo 'cena (100$) + VAT' | sd -F '(100$)' '[100 USD]'      # cena [100 USD] + VAT
echo 'cena (100$) + VAT' | sd '(100$)' '[100 USD]'         # bez zmian!
```

Bez `-F` nawiasy tworzą grupę, a `$` oznacza koniec linii — wzorzec nie trafił i sd niczego nie zgłosił
(kod 0). Tekst z `.`, `(`, `)`, `$`, `*`, `+`, `?`, `[`, `]`, `\` zamieniaj z `-F`. W trybie `-F` także
zamiennik jest dosłowny: `sd -F x '\n'` wstawia dwa znaki `\` i `n`, nie nową linię.

### Przepis 5. Nowe linie i tabulatory w zamienniku

```bash
echo 'a,b,c' | sd ',' '\n'                  # a / b / c w trzech liniach
echo 'klucz=wartość' | sd '=' '\t'
```

W trybie regex `\n` i `\t` w zamienniku to prawdziwe znaki sterujące (sprawdzone: `a|b|c|` po zamianie
nowych linii na `|`). Łączenie linii działa w drugą stronę tylko z `-A` (przepis 6).

### Przepis 6. Wzorzec przez kilka linii (`-A`)

```bash
printf 'linia1\nlinia2\nlinia3\n' > ml.txt
sd '(?s)linia1.linia2' POLACZONE ml.txt       # bez -A: nic się nie zmienia
sd -A '(?s)linia1.linia2' POLACZONE ml.txt    # POLACZONE / linia3
printf 'linia1\nlinia2\n' > ml2.txt && sd -A 'linia1\nlinia2' RAZEM ml2.txt
```

Bez `-A` sd podaje silnikowi po jednej linii, więc wzorzec nigdy nie widzi znaku nowej linii — nawet
z `(?s)`. Z `-A` zadziałały oba zapisy: `(?s)…` i jawne `\n`. Blok komentarza usuniesz np.
`sd -A '(?s)/\* START.*?END \*/\n' '' plik` (leniwe `.*?`, inaczej zjesz wszystko do ostatniego END).

### Przepis 7. Limit podmian — na linię albo na plik

```bash
echo 'a a a a' | sd -n 2 a B                                 # B B a a
printf 'a\na\na\n' > n.txt && sd -n 2 a B n.txt && cat n.txt # B B B  (!)
printf 'a\na\na\n' > n.txt && sd -A -n 2 a B n.txt          # B B a
```

Pomoc mówi „per file”, ale w trybie liniowym limit działa **na każdą linię osobno**: trzy linie po
jednym `a` dały trzy zamiany mimo `-n 2`. Żeby zmienić tylko pierwsze N wystąpień w pliku, dodaj `-A`.

### Przepis 8. Wielkość liter i polskie znaki

```bash
echo 'Ala ALA ala' | sd ala X          # Ala ALA X   (domyślnie rozróżnia)
echo 'Ala ALA ala' | sd -f i ala X     # X X X
printf 'Łódź łódź\n' | sd -f i 'łódź' X
printf 'zażółć\n' | sd 'ż.ł' 'ZZZ'     # zaZZZć
```

Domyślnie wielkość liter ma znaczenie (flaga `c`), bez „inteligentnego” trybu. Unicode działa:
`-f i` zrównało `Łódź` z `łódź`, a kropka dopasowała `ó` jako jeden znak.

### Przepis 9. Usuwanie fragmentu i linie CRLF

```bash
sed -n 3p wzor.txt | sd '# TODO: ' ''           # przelicz kwota_stara na EUR
printf 'x=1\r\n' | sd '1$' 'JEDEN' | od -c        # bez zmian: $ stoi po \r
printf 'x=1\r\n' | sd '1(\r?)$' 'JEDEN${1}' | od -c
```

Pusty zamiennik usuwa trafienie. W plikach z Windows (`\r\n`) `$` dopasowuje się przed `\n`, więc `\r`
zostaje między wzorcem a końcem linii — dopisz `\r?` do wzorca i oddaj go w zamienniku. Zamiana `-F`
w środku linii zachowała `\r\n` bez zmian.

### Przepis 10. Pułapka: pusty wzorzec ze zmiennej

```bash
echo abc | sd '' X            # XaXbXcX — kod 0!
STARY=""; [ -n "$STARY" ] || { echo "pusty wzorzec"; exit 1; }
```

Pusty wzorzec pasuje między każdymi dwoma znakami i sd go przyjmuje. Skrypt z `sd "$STARY" "$NOWY" plik`
przy pustej zmiennej zniszczy plik — zawsze sprawdzaj zmienne przed wywołaniem.

### Przepis 11. Pliki z ACL i cudzym właścicielem — zamiana bez podmiany pliku

```bash
cp wzor.txt acl.txt && setfacl -m u:agent:rw acl.txt
sd kwota_stara Z acl.txt && getfacl -p acl.txt | grep 'user:agent'   # brak — ACL utracona
cp wzor.txt acl2.txt && setfacl -m u:agent:rw acl2.txt
sd kwota_stara Z < acl2.txt > "$TMPDIR/acl2.nowy" && cat "$TMPDIR/acl2.nowy" > acl2.txt && rm "$TMPDIR/acl2.nowy"
getfacl -p acl2.txt | grep 'user:agent'                                # user:agent:rw- — zachowana
```

Zapis w miejscu podmienia plik: nowy i-węzeł, właścicielem zostaje konto, które uruchomiło sd, wpisy
ACL znikają. Na serwerze Danaco dotyczy to np. `/danaco-nexus/danaco-programs/katalog` (`root:programy-zapis`
z ACL) — tam używaj potoku i `cat > plik` (i-węzeł bez zmian, ACL zostaje). Dowiązania symboliczne sd
obsługuje poprawnie: zmienia plik docelowy, dowiązanie zostaje dowiązaniem.

### Przepis 12. Wiele plików: `rg -l` + `xargs -0`

```bash
cd repo
rg -l -0 -F 'api/v1/' src/ | xargs -0 sd -F -p 'api/v1/' 'api/v2/'    # podgląd z nagłówkami plików
rg -l -0 -F 'api/v1/' src/ | xargs -0 sd -F 'api/v1/' 'api/v2/'
rg -c 'api/v1/' src/; echo $?                                          # 1 = nic nie zostało
sd -F -p 'api/v2/' 'api/v3/' $(rg -l -F 'api/v2/' src/)               # ŹLE przy spacjach
```

Wynik: podgląd `----- FILE src/z spacja/b.js -----` i `----- FILE src/a.js -----`; po zapisie `rg -c`
znalazł `api/v2/` w obu plikach, a `api/v1/` już nigdzie (kod 1). Wersja z `$(rg -l …)` — jak
w wywołaniu z rejestru — rozbiła ścieżkę `src/z spacja/b.js` i zakończyła się `error: invalid path: src/z`.
`rg -l` wybiera tylko pliki z trafieniem, więc sd nie przepisuje niepotrzebnie pozostałych (sekcja 3).

### Przepis 13. Bezpieczny skrypt zamiany w katalogu

```bash
cat > "$TMPDIR/zamien.sh" <<'EOF'
#!/bin/bash
# zamien.sh STARY NOWY KATALOG - dosłowna zamiana tylko w plikach z trafieniem, z raportem
set -euo pipefail
[ $# -eq 3 ] && [ -n "$1" ] && [ -d "$3" ] || { echo "użycie: zamien.sh STARY NOWY KATALOG (STARY niepusty)" >&2; exit 2; }
licz() { { rg -F -c --no-filename -- "$1" "$2" || true; } | awk '{s+=$1} END{print s+0}'; }
przed=$(licz "$1" "$3")
[ "$przed" -gt 0 ] || { echo "brak trafień"; exit 0; }
rg -F -l -0 -- "$1" "$3" | xargs -0 sd -F -- "$1" "$2"
echo "trafień przed: $przed, po: $(licz "$1" "$3")"
EOF
chmod +x "$TMPDIR/zamien.sh"
"$TMPDIR/zamien.sh" 1.4.2 1.5.0 repo2
```

Wynik na katalogu z `docs/a.md` (dwa trafienia), `src/v.py` (jedno) i `src/x.py` (bez trafień):
`trafień przed: 3, po: 0`, kod 0; `x.py` zachował czas modyfikacji. Pusty pierwszy argument — komunikat
użycia i kod 2; brak trafień — `brak trafień`, kod 0. Dwie rzeczy, które wyszły w próbach: `--` przed
wzorcem chroni przed tekstem zaczynającym się od `-`, a `rg` bez trafień zwraca kod 1, co przy
`set -o pipefail` przerywało pierwszą wersję skryptu — stąd `|| true` w funkcji `licz`.

### Przepis 14. Katalog poza gitem: kopia i przegląd różnic

```bash
cp -a repo2 "$TMPDIR/sd-kopia-repo2"
rg -F -l -0 1.4.2 repo2 | xargs -0 sd -F 1.4.2 1.5.0
diff -ru "$TMPDIR/sd-kopia-repo2" repo2 | grep '^[-+][^-+]'
rm -rf "$TMPDIR/sd-kopia-repo2"          # po akceptacji zmian
```

Wynik: `diff -ru` pokazał dokładnie trzy pary linii (`-wersja 1.4.2` / `+wersja 1.5.0`,
`-zobacz 1.4.2` / `+zobacz 1.5.0`, `-VERSION = "1.4.2"` / `+VERSION = "1.5.0"`). Kopia w `$TMPDIR` zniknie
sama po 2 dniach nieużywania; przy odrzuceniu zmian przywróć ją `cp -a` z powrotem.

## 6. Integracja z innymi programami serwera

- **`rg`** (ripgrep 15.2): wyszukanie i policzenie trafień przed zmianą (`rg -c`), podgląd zamiany
  z numerami linii bez zapisu (`rg -n WZORZEC -r ZAMIANA plik`), lista plików do `xargs -0 sd`
  (przepis 12) i kontrola po zmianie. `rg` ma PCRE2 (`-P`), więc znajdzie też to, czego sd nie wyrazi.
- **`fd`** 10.5: lista plików po nazwie i rozszerzeniu: `fd -e yml -0 | xargs -0 sd -F 'v1' 'v2'`.
- **`git diff`** / **`difft`**: przegląd zmian po masowej zamianie; w repozytorium to także kopia
  zapasowa (`git checkout -- plik`).
- **`ast-grep`**: gdy zamiana tekstowa trafia w komentarze, stringi albo fragmenty dłuższych nazw,
  a potrzebna jest zmiana konstrukcji języka.
- **`sed`/`awk`**: wiele operacji w jednym przebiegu, adresy linii, pola rekordów.
- **`jq`/`yq`**: zmiany w JSON/YAML z zachowaniem struktury.
- **Formatery i lintery po zamianie w kodzie** (`ruff`, `eslint`, `prettier`, `gofmt`) — sd nie zna
  składni i może ją zepsuć.
- **`bramka`** nie uruchamia sd (brak odwołań w `/danaco-nexus/danaco-programs/kod/bramka/bramka/*.py`). Po zamianie
  w kodzie uruchom `bramka` — wybierze testy dotknięte zmienionymi plikami.

## 7. Wydajność

Plik 88 MB, 2 mln linii `rekord N kwota_stara=… status=ok`, zamiana we wszystkich liniach (29.09.2026):

| Wariant | Czas | Pamięć |
|---|---|---|
| `sd kwota_stara kwota_nowa plik` | 0,60 s | 3,8 MB |
| `sd -F …` | 0,59 s | 3,9 MB |
| `sd -A …` (cały plik w pamięci) | 0,37 s | 173 MB |
| `sd '(\w+)_stara=(\d+)' '${1}_nowa=$2'` (grupy) | 1,64 s | 3,9 MB |
| `sd … < plik > nowy` (potok) | 1,21 s | 3,9 MB |
| `sed -i 's/kwota_stara/kwota_nowa/g'` | 0,72 s | 2,5 MB |

- Tryb liniowy ma stałą, małą pamięć; `-A` jest szybszy, ale bierze około dwukrotności rozmiaru pliku —
  na plikach wielogigabajtowych używaj go tylko, gdy wzorzec naprawdę przechodzi przez linie.
- Grupy przechwytujące kosztują wyraźnie więcej niż dosłowny tekst — gdy wystarczy `-F`, użyj go.
- Przy wielu plikach koszt to głównie przepisywanie plików; `rg -l` zawęża zbiór do plików z trafieniem.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Zmieniły się też fragmenty dłuższych nazw (`inny_kwota_stara`) | dopasowanie podciągu | `-f w` (przepis 2) |
| `The numbered capture group $1 … is ambiguous`, kod 1 | `$1` sklejone z literą lub `_` | `${1}` (przepis 3) |
| Nic się nie zmieniło, kod 0, tekst zawiera `( ) $ .` | znaki specjalne regexu | `-F` (przepis 4) |
| Wzorzec przez dwie linie nie działa mimo `(?s)` | tryb liniowy | `-A` (przepis 6) |
| `-n 2` zamieniło więcej niż 2 razy | limit liczony na linię | `-A -n 2` (przepis 7) |
| `backreferences are not supported` / `look-around … not supported`, kod 1 | ograniczenia silnika Rust | przebuduj wzorzec (grupy w zamienniku) albo użyj `sed -E` / `perl -pe` |
| Plik zamienił się w `XaXbXcX…` | pusty wzorzec (pusta zmienna w skrypcie) | walidacja zmiennych (przepis 10) |
| Po zamianie plik stracił ACL / zmienił właściciela | zapis w miejscu tworzy nowy plik | potok + `cat > plik` (przepis 11) |
| `error: invalid path: src/z` | `$(rg -l)` rozbiło ścieżkę ze spacją | `rg -l -0 | xargs -0 sd` (przepis 12) |
| `Is a directory (os error 21)`, kod 1 | katalog zamiast plików | `fd`/`rg -l` do listy plików |
| Wszystkie pliki mają nowy czas modyfikacji, choć zmieniły się dwa | sd przepisuje plik także bez trafień | podawaj tylko pliki z trafieniem (`rg -l`) |
| `1$` nie trafia w plikach z Windows | `\r` przed końcem linii | `\r?$` we wzorcu (przepis 9) |
| JSON/YAML niepoprawny po zamianie | zamiana tekstowa w danych strukturalnych | `jq`/`yq` |

## 9. Checklista

- [ ] Liczba trafień znana przed zmianą (`rg -c` / `rg -n … -r …`).
- [ ] Wzorzec z `-F`, jeśli nie potrzebujesz regexu; z `-f w` przy nazwach identyfikatorów.
- [ ] Grupy w zamienniku jako `${1}`/`${nazwa}`; dolar jako `$$`.
- [ ] Zmienne ze wzorcem i zamiennikiem sprawdzone (niepuste).
- [ ] Lista plików z `rg -l -0 | xargs -0`, nie `$(…)`; tylko pliki z trafieniem.
- [ ] Podgląd `-p` na jednym pliku, potem zapis; poza gitem — kopia w `$TMPDIR`.
- [ ] Pliki z ACL albo cudzym właścicielem: potok i `cat > plik`, nie zapis w miejscu.
- [ ] Po zmianie: `git diff`/`difft`, `rg` na stary wzorzec (kod 1 = nic nie zostało), formater lub lint,
      w kodzie — `bramka`.

## 10. Ścieżka nauki

1. **Podstawy.** Przepisy 1 i 4 na kopii `wzor.txt` w `$TMPDIR`: zamiana podciągu, podgląd, `-F`.
   Ćwiczenie: zamień `(100$)` na `[100 USD]` bez `-F` — zobacz, że nic się nie dzieje, i wyjaśnij dlaczego.
2. **Regex Rust.** Przepisy 2, 3 i 8: granice słów, grupy numerowane i nazwane, `$$`, `-f i` na polskich
   znakach. Ćwiczenie: zamień daty `2026-09-29` na `29.09.2026` jednym poleceniem
   (`sd '(\d{4})-(\d{2})-(\d{2})' '${3}.${2}.${1}'`).
3. **Linie i limity.** Przepisy 5–7 i 9: `\n` w zamienniku, `-A` dla bloków, różnica `-n` z i bez `-A`, CRLF.
4. **Praca na repozytorium.** Przepis 12: `rg -l -0 | xargs -0 sd`, kontrola `rg -c`, `git diff`;
   potem to samo w katalogu z plikami ze spacjami w nazwach.
5. **Bezpieczeństwo zapisu.** Przepisy 10–11: walidacja zmiennych w skrypcie, zachowanie ACL i i-węzła,
   dowiązania symboliczne. Ćwiczenie: skrypt `zamien.sh STARY NOWY KATALOG`, który odmawia pustych
   argumentów, zmienia tylko pliki z trafieniem i wypisuje liczbę trafień przed i po.
6. **Granice narzędzia.** Porównaj z `ast-grep` (zmiana tylko w kodzie, nie w komentarzach) i `sed`
   (adresy linii) na tym samym zadaniu i zapisz, kiedy które wybierasz.

## 11. Licencja

sd — licencja MIT (projekt `chmln/sd`; w katalogu `/danaco-nexus/danaco-programs/kod/narzedzia` jest tylko binarka,
bez pliku licencji — informacja z poprzedniej wersji tego skilla, niesprawdzona na serwerze).
