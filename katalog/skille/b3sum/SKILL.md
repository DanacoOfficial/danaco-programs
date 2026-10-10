---
name: b3sum
description: "Liczy i sprawdza sumy kontrolne BLAKE3, wielowątkowo i kilkakrotnie szybciej niż SHA-256 na dużych plikach, w formacie zgodnym z sha256sum (b3sum 1.8.2): --check lista sum, --length dowolna długość skrótu, --no-names, --num-threads, tryby --keyed i --derive-key. Używaj przy kontroli integralności dużych plików i katalogów po transferze lub kopii, manifeście sum własnej paczki, krótkim identyfikatorze treści do deduplikacji albo pamięci podręcznej. Gdy wydawca lub odbiorca posługuje się SHA-256, użyj sha256sum — skróty obu algorytmów są nieporównywalne."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0249
  program: b3sum
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.8.2"
---

# b3sum

`b3sum` 1.8.2 (pakiet Ubuntu w `/danaco-nexus/danaco-programs/narzedzia-systemowe/b3sum`) liczy skróty
BLAKE3: domyślnie 32 bajty (64 znaki), format `SKRÓT  nazwa` jak w `sha256sum`. Plik dzieli na
fragmenty liczone równolegle (pomiar: 300 MB — 0,03 s wobec 0,20 s `sha256sum`).

## Kiedy użyć, a kiedy innego programu

- Własne duże kopie, eksporty, obrazy dysków, manifest paczki po obu stronach liczony `b3sum`: `b3sum`.
- Suma od wydawcy albo odbiorca bez `b3sum`: `sha256sum` (najpopularniejszy standard).
- Synchronizacja drzew: `rsync`; podpis i autentyczność: `gpg`, `minisign`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-c`, `--check` | sprawdza listę; kod 1 przy niezgodności albo braku pliku |
| `--quiet` | z `--check` tylko niezgodne |
| `-l N`, `--length N` | skrót N bajtów (prefiks pełnego) |
| `--no-names`, `--raw` | sam skrót; surowe bajty |
| `--num-threads N` | limit wątków (wynik bez zmian) |
| `--keyed` | skrót z kluczem 32 bajtów ze standardowego wejścia |
| `--derive-key KONTEKST` | wyprowadzenie klucza z materiału na wejściu |

## Pułapki

- **Inny algorytm niż SHA-256** — nie porównuj skrótów; manifest `b3sum` sprawdzaj tylko `b3sum`.
- **Brak rekursji** — drzewo licz przez `find -print0 | xargs -0 b3sum` albo skrypt paczki.
- **Ścieżki względne** — `--check` z katalogu, w którym policzono sumy.
- **Wszystkie rdzenie** domyślnie — przy ciężkich zadaniach na serwerze `--num-threads 4`.
- **Klucz `--keyed`** podawaj z pliku 0600 na wejściu, nigdy w wierszu poleceń.

## Przepisy

### Format, długość i prefiks

```bash przepis
printf 'dane\n' > plik.txt
b3sum plik.txt | awk '{print length($1), $2}'
p=$(b3sum --no-names plik.txt); k=$(b3sum --no-names --length 8 plik.txt)
[ "$k" = "${p:0:16}" ] && echo prefiks-zgodny
# oczekiwane: 64 plik.txt
# oczekiwane: prefiks-zgodny
```

### Lista sum i wykrycie zmiany

```bash przepis
printf a > a.txt; printf b > b.txt
b3sum a.txt b.txt > sumy.b3
b3sum --check --quiet sumy.b3 && echo zgodne
echo zmiana >> a.txt
b3sum --check sumy.b3 || echo "kod=$?"
# oczekiwane: zgodne
# oczekiwane: a.txt: FAILED
# oczekiwane: kod=1
```

### Manifest drzewa skryptem paczki

```bash przepis
mkdir -p eksport/pod && printf a > eksport/a.txt && printf b > "eksport/pod/raport roczny.txt"
bash "$SKILL_DIR/scripts/manifest-katalogu.sh" zbuduj eksport
bash "$SKILL_DIR/scripts/manifest-katalogu.sh" sprawdz eksport
# oczekiwane: zapisano MANIFEST.b3: 2 plikow
# oczekiwane: ./pod/raport roczny.txt: OK
```

### Liczba wątków nie zmienia wyniku

```bash przepis
head -c 4000000 /dev/urandom > duzy.bin
[ "$(b3sum --num-threads 1 --no-names duzy.bin)" = "$(b3sum --no-names duzy.bin)" ] && echo ten-sam-skrot
# oczekiwane: ten-sam-skrot
```

## Pliki paczki

- `scripts/manifest-katalogu.sh` — `zbuduj|sprawdz KATALOG [MANIFEST]`: manifest BLAKE3 całego drzewa
  (ścieżki względne, kolejność bajtowa, bez samego manifestu) i jego weryfikacja; użyj zamiast ręcznego
  `find | xargs` przy paczkach dla klienta i kontroli kopii.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `b3sum` · danaco-id-0249 · plik `SKILL.md`
