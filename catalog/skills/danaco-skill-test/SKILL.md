---
name: danaco-skill-test
description: "danaco-skill-test: kontrola paczki skilla katalogu programów Danaco według standardu 2 (catalog/skill-standard.md): walidacja skill-creatora, nazwa katalogu = polecenie i pole skill wpisu rejestru, frontmatter z danaco-id w metadata, nagłówki i stopki wszystkich plików, akapit Kiedy czytać w references, sekcja Pliki paczki, zakazane katalogi i pliki, opcje programu obecne w jego pomocy, styl skryptów, oraz uruchomienie przepisów w pustych katalogach tymczasowych z porównaniem wierszy # oczekiwane. Sięgaj po ten skill przy zleceniach: sprawdź paczkę skilla, czy skill jest zgodny ze standardem, dlaczego przepis nie przechodzi, przed zapisem wpisu w standardzie 2 albo commitem paczki do danaco-programs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-skill-test; pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1196
  program: danaco-skill-test
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "agenci/narzedzia-danaco 2026-10"
---

# danaco-skill-test — kontrola paczki skilla

Każdy program katalogu ma własną paczkę `catalog/skills/<nazwa>/` (`SKILL.md`, opcjonalnie
`references/`, `scripts/`, `assets/`). `danaco-skill-test` sprawdza ją maszynowo: najpierw budowę
i treść, potem — tylko gdy nie ma błędów budowy — uruchamia pomoc programu i wszystkie przepisy.
Wynik ZGODNY jest warunkiem wpisu `"standard": 2` w rejestrze i commitu paczki.

## 1. Co sprawdza

| Obszar | Wymaganie |
|---|---|
| budowa | `SKILL.md` do 500 wierszy, tylko `references/`, `scripts/`, `assets/`; bez `README.md`, `proby/`, `examples/`, `evals/`, kopii |
| frontmatter | `name` = katalog, `description` 200–1024 znaki w jednym wierszu w cudzysłowie, `license`, `compatibility`, `metadata` z `danaco-id`, `program`, `dziedzina`, `plik` |
| rejestr | pole `skill` wpisu wskazuje tę paczkę; polecenie nie jest aliasem |
| pliki | nagłówek z `danaco-id` (YAML w `.md`, komentarz w skryptach i danych), stopka praw autorskich Danaco z nazwą pliku |
| odwołania | każdy plik z `references/`, `scripts/`, `assets/` wymieniony w `SKILL.md`; `references/*.md` z akapitem „Kiedy czytać ten plik” |
| język | proza po polsku (co najmniej 2% polskich liter) |
| przepisy | co najmniej 3 bloki `bash przepis`, każdy z `# oczekiwane:`; bez `sudo` w treści; wszystkie przechodzą |
| opcje | każda `--opcja` z przepisów jest w pomocy programu albo ma komentarz `# opcja-spoza-pomocy:` |
| zapisy o prawach | pole `license` dokładnie w postaci ze standardu (rozdział „Frontmatter `SKILL.md`”); w treści żadnych zapisów z rozdziału „Zapisy licencyjne” standardu (identyfikatory, słowa, sekcje); wyjątki i wzorce: `/danaco-nexus/danaco-programs/agents/narzedzia-danaco/licencje_kontrola.py` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `PACZKA` | katalog paczki (`…/skills/<nazwa>`) |
| `--bez-uruchamiania` | tylko budowa i treść, bez pomocy programu i przepisów |
| `--min-przepisow N` | minimalna liczba przepisów (domyślnie 3) |
| `--katalog K` | katalog z `indexes.json` i `registry/` (domyślnie dwa poziomy nad paczką albo katalog serwera) |
| `--json` | raport w JSON (`zgodny`, `bledy`, `ostrzezenia`, `przepisy`) |

Kod wyjścia: 0 — ZGODNY, 1 — NIEZGODNY.

## 3. Jak działają przepisy

Każdy blok `bash przepis` uruchamiany jest w nowym pustym katalogu tymczasowym z `SKILL_DIR` = katalog
paczki, z limitem 180 s (`# limit: N` do 900). Blok musi zakończyć się kodem 0 (polecenia, które celowo
kończą się błędem, zapisuj z `|| echo "kod=$?"`), a każdy tekst z `# oczekiwane:` musi wystąpić w
wyjściu. Uwaga na potoki: `program | head -1` może skończyć się kodem 141 (SIGPIPE) albo kodem
programu — zapisz wynik do pliku i czytaj plik.

## 4. Szybki start

```bash
paczka=/danaco-nexus/danaco-programs/catalog/skills/"$NAZWA"
danaco-skill-test "$paczka"
danaco-skill-test --bez-uruchamiania --json "$paczka" | jq '.zgodny, .bledy'
```

`$NAZWA` to nazwa paczki = nazwa polecenia w zapisie skill-creatora (`pg_dump` → `pg-dump`).

## 5. Przepisy

Przepisy używają trybu `--bez-uruchamiania`, żeby test tej paczki nie uruchamiał rekurencyjnie
przepisów sprawdzanych paczek.

### Przepis 1: pomoc

```bash przepis
danaco-skill-test --help
# oczekiwane: --bez-uruchamiania
# oczekiwane: --min-przepisow
```

### Przepis 2: raport JSON dla tej paczki

```bash przepis
danaco-skill-test --bez-uruchamiania --json "$SKILL_DIR" > raport.json
python3 -c 'import json; r=json.load(open("raport.json")); print("zgodny", r["zgodny"], "bledy", len(r["bledy"]))'
# oczekiwane: zgodny True bledy 0
```

### Przepis 3: uszkodzona kopia paczki jest odrzucana

```bash przepis
mkdir -p kopia
cp -r "$SKILL_DIR" kopia/danaco-skill-test
sed -i '$d' kopia/danaco-skill-test/SKILL.md
danaco-skill-test --bez-uruchamiania "$PWD/kopia/danaco-skill-test" || echo "kod=$?"
# oczekiwane: NIEZGODNY
# oczekiwane: stopka bez nazwy pliku
# oczekiwane: kod=1
```

### Przepis 4: zapis o prawach programu w kopii paczki

```bash przepis
mkdir -p kopia
cp -r "$SKILL_DIR" kopia/danaco-skill-test
sed -i 's/^license: .*/license: "inna treść"/' kopia/danaco-skill-test/SKILL.md
sed -i '/^## 6\. /i Program jest copyleft.' kopia/danaco-skill-test/SKILL.md
danaco-skill-test --bez-uruchamiania "$PWD/kopia/danaco-skill-test" || echo "kod=$?"
# oczekiwane: pole license w niedozwolonej postaci
# oczekiwane: zakazany zapis „copyleft”
# oczekiwane: kod=1
```

### Przepis 5: ta paczka w trybie tekstowym

```bash przepis
danaco-skill-test --bez-uruchamiania "$SKILL_DIR" | head -1
# oczekiwane: skill danaco-skill-test (danaco-id-1196): ZGODNY
```

## 6. Pułapki

1. Przy błędach budowy przepisy nie są uruchamiane („uwaga: przepisy nie były uruchamiane”) — napraw
   budowę i powtórz test.
2. Nowa paczka wymaga wcześniej pola `skill` we wpisie (`danaco-registry ustaw <p> skill <nazwa>`),
   inaczej test kończy się błędem rejestru.
3. Przepis uruchamiany nie może zawierać słowa `sudo` (także w oczekiwanym wyjściu); polecenia
   wymagające roota oznacz `bash przepis-bez-uruchomienia` z wierszem `# powód:`.
4. Pliki w `assets/` też muszą mieć nagłówek z `danaco-id` i stopkę (w JSON — pola danych, w tekście —
   wiersze komentarza), a `.md` — nagłówek YAML.
5. Blok kodu dłuższy niż 15 wierszy daje ostrzeżenie: przenieś go do `scripts/` albo dane do `assets/`.
6. Test uruchamia programy naprawdę: na zajętym serwerze ogranicz wątki programów w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-skill-test` · danaco-id-1196 · plik `SKILL.md`
