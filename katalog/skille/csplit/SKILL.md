---
name: csplit
description: "Dzieli plik tekstowy na części według wzorca wiersza (każdy „Rozdział”, każda faktura, znacznik w logu) albo numerów wierszy; '{*}' powtarza wzorzec do końca pliku, -z pomija puste części, -f i -b ustalają nazwy plików, --suppress-matched usuwa wiersze-znaczniki (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba rozbić dokument na rozdziały, eksport na osobne rekordy, log na sekcje po znaczniku albo wiele dokumentów YAML rozdzielonych '---' na osobne pliki."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0117
  program: csplit
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# csplit

`csplit PLIK WZORZEC…` tnie plik w miejscach wyznaczonych treścią (`/regex/`) albo numerami
wierszy. Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnucsplit`.

## Kiedy `csplit`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| podział według treści (znacznik, nagłówek rozdziału) | `csplit` |
| podział na równe części (wiersze, bajty, N kawałków) | `split` |
| wycięcie jednego zakresu | `sed -n '/start/,/koniec/p'` |
| podział z logiką (nazwa pliku z treści rekordu) | `awk '/^Faktura/{f=$2".txt"} {print > f}'` |

## Najczęstsze wywołania

```bash
csplit -s -z -f rozdzial_ -b '%02d.txt' ksiazka.txt '/^Rozdział /' '{*}'
csplit -s -z --suppress-matched -f dok_ -b '%02d.yaml' wiele.yaml '/^---$/' '{*}'
csplit -s plik.txt 100 200        # części: wiersze 1–99, 100–199, 200–koniec
```

## Pułapki

- Bez `'{*}'` dzieli tylko na pierwszym dopasowaniu — reszta pliku ląduje w jednej części.
- Tekst przed pierwszym dopasowaniem tworzy osobną część; gdy plik zaczyna się od znacznika,
  ta część jest pusta — `-z` ją pomija.
- Bez `-f` pliki nazywają się `xx00`, `xx01` w bieżącym katalogu; ustaw prefiks i katalog.
- Domyślnie wypisuje rozmiar każdej części na stdout — w skryptach dodaj `-s`.
- Przy błędzie (np. wzorzec bez dopasowania) usuwa już utworzone części; `-k` je zostawia.

## Przepisy

```bash przepis
printf 'Wstęp\nRozdział 1\na\nRozdział 2\nb\n' > ks.txt
csplit -s -z -f rozdz_ -b '%02d.txt' ks.txt '/^Rozdział /' '{*}'
ls rozdz_* | paste -sd' '
head -n 1 rozdz_02.txt
# oczekiwane: rozdz_00.txt rozdz_01.txt rozdz_02.txt
# oczekiwane: Rozdział 2
```

```bash przepis
printf -- '---\na: 1\n---\nb: 2\n' > wiele.yaml
csplit -s -z --suppress-matched -f dok_ -b '%02d.yaml' wiele.yaml '/^---$/' '{*}'
cat dok_01.yaml
# oczekiwane: b: 2
```

```bash przepis
seq 1 10 > n.txt
csplit -s -f cz_ n.txt 4 8
wc -l cz_* | head -n 3 | awk '{print $1}' | paste -sd,
# oczekiwane: 3,4,3
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csplit` · danaco-id-0117 · plik `SKILL.md`
