---
name: sd
description: "Wyszukuje i zamienia tekst w plikach albo w strumieniu prostszą składnią niż sed (sd 1.0.0): regex silnika Rust z grupami ${1} i ${nazwa} albo tekst dosłowny (-F), bez ucieczek ukośników, z podglądem -p, limitem -n, flagami -f i/w/m/s i trybem całego pliku -A dla wzorców przez kilka wierszy. Używaj zawsze przy „zamień napis we wszystkich plikach”, „search and replace”, „zmień adres, domenę albo wersję w repozytorium”, „usuń powtarzalny fragment”, „zamiana z grupami bez składni sed”. Z nazwami plików zapisuje w miejscu bez kopii. Nie myl z sd-cpp (generowanie obrazów)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/sd), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0875
  program: sd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0.0"
---

# sd — wyszukaj i zamień bez składni sed

Składnia: `sd [OPCJE] SZUKAJ ZAMIEŃ [PLIKI…]`. Z plikami zapisuje zmiany **w miejscu,
natychmiast i bez kopii**; bez plików czyta stdin i pisze na stdout. Statyczna binarka, bez
konfiguracji i zmiennych środowiska.

## Kiedy sięgać, a kiedy po inny program

- Masowa zamiana napisu, adresu, wersji, nazwy stałej w plikach znalezionych przez `rg -l` — `sd`.
- Tekst dosłowny ze znakami `( ) $ . [ ] /` — `sd -F`, bez ucieczek i zmiany ogranicznika.
- Zmiana świadoma składni (tylko kod, nie komentarze i napisy; argumenty wywołania) — `ast-grep`,
  dla języków bez gramatyki `comby`.
- Podgląd zamiany z numerami wierszy bez dotykania plików — `rg -n WZORZEC -r ZAMIANA`.
- Adresy wierszy, wiele poleceń w jednym przebiegu — `sed`; pola i rekordy — `awk`.
- Odwołania wsteczne we wzorcu (`\1`) i lookaround — silnik sd ich nie ma; `sed -E` albo `perl -pe`.
- JSON i YAML — `jq`, `yq`; zamiana tekstowa psuje strukturę i cudzysłowy.

## Sposób użycia

```bash przepis
printf 'kwota_stara = 100\ninny_kwota_stara = 200\n' > w.txt
sd -p kwota_stara kwota_nowa w.txt | head -1
grep -c kwota_stara w.txt
sd -f w kwota_stara ZMIENIONE w.txt && cat w.txt
# oczekiwane: kwota_nowa = 100
# oczekiwane: 2
# oczekiwane: ZMIENIONE = 100
# oczekiwane: inny_kwota_stara = 200
```

`-p` wypisuje treść po zmianie i niczego nie zapisuje (przy kilku plikach z nagłówkami
`----- FILE ścieżka -----`), ale nie zaznacza różnic — przegląd zmian po zapisie daje `git diff`.
Bez `-f w` sd zamienia podciągi, więc zmieniłby też `inny_kwota_stara`; `_` jest znakiem słowa.

### Grupy, tekst dosłowny, nowe wiersze

```bash przepis
echo kwota_stara | sd '(\w+)_stara' '${1}_nowa'
echo kwota_stara | sd '(\w+)_stara' '$1_nowa' 2>&1 | head -1 || true
echo 'cena (100$) + VAT' | sd -F '(100$)' '[100 USD]'
echo 'a,b' | sd ',' '\n' | wc -l
# oczekiwane: kwota_nowa
# oczekiwane: error: The numbered capture group `$1` in the replacement text is ambiguous.
# oczekiwane: cena [100 USD] + VAT
# oczekiwane: 2
```

Zamiennik: `${1}`, `${nazwa}` dla `(?P<nazwa>…)`, `$$` — dosłowny dolar, `\n` i `\t` — znaki
sterujące. `$1` sklejone z literą, cyfrą albo `_` kończy się błędem i kodem 1 (plik nietknięty) —
pisz zawsze `${1}`. Bez `-F` tekst `(100$)` jest regexem (grupa i koniec wiersza): nic nie trafia,
a sd kończy się kodem 0 bez komunikatu. W trybie `-F` zamiennik też jest dosłowny (`\n` to dwa znaki).

### Wiele wierszy i limit podmian

```bash przepis
printf 'a\na\na\n' > n.txt && sd -n 2 a B n.txt && echo "liniowo: $(tr '\n' ' ' < n.txt)"
printf 'a\na\na\n' > n.txt && sd -A -n 2 a B n.txt && echo "z -A: $(tr '\n' ' ' < n.txt)"
printf 'l1\nl2\nl3\n' > m.txt && sd -A 'l1\nl2' RAZEM m.txt && head -1 m.txt
# oczekiwane: liniowo: B B B
# oczekiwane: z -A: B B a
# oczekiwane: RAZEM
```

Bez `-A` sd podaje silnikowi po jednym wierszu: wzorzec nigdy nie widzi `\n` (nawet z `(?s)`),
a `-n` liczy się **na wiersz**, nie na plik. Pierwsze N wystąpień w pliku i bloki przez kilka
wierszy — z `-A` (cały plik w pamięci, ok. dwukrotność jego rozmiaru). Blok komentarza usuwaj
leniwie: `sd -A '(?s)/\* START.*?END \*/\n' '' plik`.

### Wiele plików bezpiecznie

```bash przepis
mkdir -p src/'z spacja' && printf 'api/v1/x\n' > 'src/z spacja/b.js' && printf 'api/v1/y\n' > src/a.js && printf 'inne\n' > src/c.js
rg -l -0 -F 'api/v1/' src | xargs -0 sd -F 'api/v1/' 'api/v2/'
rg -c -F 'api/v1/' src || echo "api/v1 nie zostało"
cat 'src/z spacja/b.js'
# oczekiwane: api/v1 nie zostało
# oczekiwane: api/v2/x
```

`rg -l -0 | xargs -0` przekazuje nazwy ze spacjami i tylko pliki z trafieniem. `$(rg -l …)`
rozbija ścieżkę `src/z spacja/b.js` i kończy się `error: invalid path: src/z`. sd przepisuje plik
także bez żadnego trafienia (nowy i-węzeł, nowy czas modyfikacji) — dlatego zawężaj listę przez
`rg -l`, inaczej `make` i `watchexec` uznają wszystkie pliki za zmienione.

## Opcje

| Opcja | Działanie |
|---|---|
| `-p` | podgląd wyniku, bez zapisu |
| `-F` | wzorzec i zamiennik dosłownie |
| `-n N` | limit podmian (na wiersz; z `-A` na plik); `0` = bez limitu |
| `-f LITERY` | `c` wielkość liter ma znaczenie (domyślnie), `i` bez znaczenia, `w` całe słowa, `m` wielowierszowe `^`/`$`, `s` kropka łapie `\n`, `e` wyłącza wielowierszowość |
| `-A` | cały plik jako jeden tekst |

Kody wyjścia: 0 — sukces (także bez żadnej zamiany), 1 — zły wzorzec, zamiennik albo ścieżka.

## Pułapki

- Pusty wzorzec pasuje wszędzie: `echo abc | sd '' X` daje `XaXbXcX` z kodem 0. W skryptach
  sprawdzaj zmienne: `[ -n "$STARY" ] || exit 2`, a przed wzorcem stawiaj `--`.
- Zapis w miejscu podmienia plik: znikają wpisy ACL, właścicielem zostaje konto uruchamiające sd.
  W katalogach z ACL (np. `/danaco-nexus/danaco-programs/katalog`) zamieniaj potokiem:
  `sd A B < plik > "$TMPDIR/nowy" && cat "$TMPDIR/nowy" > plik`.
- Pliki z Windows: `$` stoi przed `\n`, więc `\r` zostaje — wzorzec `1(\r?)$`, zamiennik `X${1}`.
- Poza gitem zrób kopię przed masową zmianą w `$TMPDIR` (`cp -a katalog "$TMPDIR/kopia"`), porównaj
  `diff -ru` i usuń ją `rm` (trafia do kosza). W repozytorium kopią jest git.
- Po zamianie w kodzie uruchom formater i linter języka (`ruff`, `prettier`, `gofmt`) — sd nie zna
  składni.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd` · danaco-id-0875 · plik `SKILL.md`
