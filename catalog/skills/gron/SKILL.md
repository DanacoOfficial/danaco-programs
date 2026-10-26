---
name: gron
description: "gron 0.7.1 spłaszcza JSON do wierszy przypisań z pełną ścieżką (json.klient.adres.miasto = \"Łódź\";), które da się przeszukać grep lub rg, zmienić sed i porównać diff, a potem składa wynik z powrotem do JSON (-u). Zachowuje dokładne liczby i polskie znaki, czyta JSON Lines (-s) i adresy URL. Sięgaj po ten skill, gdy nie znasz struktury dużego, zagnieżdżonego JSON i szukasz, gdzie jest pole albo wartość, gdy trzeba wyciąć fragment dokumentu razem ze ścieżkami, wypisać listę wszystkich pól (schemat), porównać dwie wersje JSON wiersz po wierszu. Gdy ścieżka jest znana, zapytania, filtry i obliczenia rób w jq; YAML przepuść najpierw przez yq -o json."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0140
  program: gron
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.7.1"
---

# gron

Zasada: gron do znalezienia ścieżki, jq do zrobienia czegoś z danymi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gron` → `/danaco-nexus/danaco-programs/bin/gron` → `/danaco-nexus/danaco-programs/code/narzedzia/gron/gron` |
| wersja | wydanie 0.7.1 (plik `ZRODLO` obok programu); `gron --version` wypisuje `gron version dev` |
| opcje | `-u` (z powrotem do JSON), `-v` (same wartości), `-s` (JSON Lines), `-j` (ścieżki jako tablice JSON), `-m`/`-c` (kolory), `--no-sort`, `-k` |
| kody wyjścia | 1 brak pliku, 2 błąd odczytu, 3 niepoprawny JSON, 4 błąd pobrania URL, 5 błąd przypisań przy `-u`, 6 błąd kodowania |

Koszt: 19,5 MB JSON spłaszcza się 2,6 s i zajmuje około 1,1 GB RAM (około 60 razy rozmiar wejścia).
Duży plik spłaszcz raz do `$TMPDIR` i przeszukuj wynik; liczenie i agregacje rób w `jq` (to samo
zapytanie 0,29 s) albo `duckdb`.

W sesji Danaco Code CLI `… | grep` w potoku woła funkcję ugrep; na wierszach gron z potoku działa tak
samo jak GNU grep, różnice dotyczą tylko przeszukiwania plików (skill `grep`).

## Przepisy

### Gdzie jest wartość i jaka jest struktura

```bash przepis
echo '{"klient":{"adres":{"miasto":"Łódź"},"nip":"1234567890"},"poz":[{"sku":"A","cena":1.50},{"sku":"B","cena":2}]}' > z.json
gron z.json | grep -F 'Łódź'
gron z.json | grep -E '= (\{\}|\[\]);$' | paste -sd' '
# oczekiwane: json.klient.adres.miasto = "Łódź";
# oczekiwane: json = {}; json.klient = {}; json.klient.adres = {};
```

Ścieżka z wyniku to gotowy filtr jq: `.klient.adres.miasto`.

### Wycięcie fragmentu jako poprawny JSON i same wartości

```bash przepis
echo '{"poz":[{"sku":"A","cena":1.50},{"sku":"B","cena":2}],"uwagi":null}' > z.json
gron z.json | grep -E 'poz\[[0-9]+\]\.(sku|cena)' | gron -u | jq -c .
gron z.json | grep '\.sku' | gron -v | paste -sd,
# oczekiwane: {"poz":[{"cena":1.50,"sku":"A"},{"cena":2,"sku":"B"}]}
# oczekiwane: A,B
```

Liczba `1.50` przechodzi bez zaokrąglenia, klucze wychodzą posortowane.

### Pułapka: wybrany element tablicy zostawia `null` przed sobą

```bash przepis
echo '{"poz":[{"sku":"A"},{"sku":"B"},{"sku":"C"}]}' > z.json
gron z.json | grep 'poz\[2\]\.sku' | gron -u | jq -c .
jq -c '.poz[2]' z.json
# oczekiwane: {"poz":[null,null,{"sku":"C"}]}
# oczekiwane: {"sku":"C"}
```

### Schemat dokumentu: wszystkie pola bez indeksów

```bash przepis
echo '{"poz":[{"sku":"A","tagi":["x"]},{"sku":"B","cena":2}],"pola":{"a b":1}}' > z.json
gron z.json | sed -E 's/\[[0-9]+\]/[]/g; s/ = .*;$//' | LC_ALL=C sort -u | paste -sd' '
# oczekiwane: json.poz[].cena json.poz[].sku json.poz[].tagi json.poz[].tagi[]
```

Obcinaj wartość wzorcem ` = .*;$`, nie `cut -d' '` — klucze ze spacją (`json.pola["a b"]`) by się rozpadły.

### Edycja tekstowa i porównanie dwóch wersji

```bash przepis
echo '{"zaplacone":false,"kwota":10}' > a.json
gron a.json | sed 's/^json.zaplacone = false;/json.zaplacone = true;/' | gron -u > b.json
jq -c . b.json
diff <(gron a.json) <(gron b.json) | grep '^>' || true
# oczekiwane: {"kwota":10,"zaplacone":true}
# oczekiwane: > json.zaplacone = true;
```

Sortowanie ścieżek sprawia, że inna kolejność kluczy nie daje różnic. Nie używaj przy tym
`--no-sort` (kolejność nieokreślona). Ta sama ścieżka przypisana dwa razy kończy `gron -u` błędem
`failed to merge statements` (kod 5).

### JSON Lines: indeks to numer wiersza od zera

```bash przepis
printf '{"poziom":"INFO"}\n{"poziom":"BLAD","kod":"E1"}\n' > app.jsonl
gron -s app.jsonl | grep 'poziom = "BLAD"'
# oczekiwane: json[1].poziom = "BLAD";
```

Oryginalny rekord: `sed -n "$((N+1))p" app.jsonl`.

### Niepoprawne wejście: BOM i komentarze

```bash przepis
printf '\xEF\xBB\xBF{"a":1}\n' > bom.json
gron bom.json 2>/dev/null || echo "kod=$? — BOM na początku pliku"
sed '1s/^\xEF\xBB\xBF//' bom.json | gron | tail -1
# oczekiwane: kod=3 — BOM na początku pliku
# oczekiwane: json.a = 1;
```

gron, jq i yq przyjmują tylko ścisły JSON. `tsconfig.json` z komentarzami czytaj przez
`tsc --showConfig -p tsconfig.json | gron`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gron` · danaco-id-0140 · plik `SKILL.md`
