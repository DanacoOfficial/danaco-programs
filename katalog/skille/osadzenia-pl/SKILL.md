---
name: osadzenia-pl
description: "osadzenia-pl liczy polskie osadzenia tekstu modelem MMLW RoBERTa large (1024 wymiary) na CPU, bez sieci i bez pisania kodu: grupuje frazy kluczowe o podobnym znaczeniu (grupuj), ustawia teksty według podobieństwa do zapytania (szukaj) i zapisuje wektory do .npy albo JSON (koduj); paczka ma skrypt przeglądu progów grupowania i skrypt budujący listę podstron z crawla. Sięgaj po ten skill przy zleceniach: pogrupuj słowa kluczowe, przypisz frazy do podstron, znajdź lukę treściową albo kanibalizację, która strona najlepiej odpowiada na zapytanie, wektory tekstów do bazy wektorowej, a także gdy wszystkie frazy wpadają do jednej grupy. Własny kod RAG i wyszukiwania pisz w python-wiedza, crawl witryny robi advertools, dane o ruchu gsc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, offline); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0043
  program: osadzenia-pl
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "MMLW retrieval RoBERTa large"
---

# osadzenia-pl — polskie osadzenia bez pisania kodu

Program koduje teksty modelem MMLW (polski model wyszukiwania) i daje trzy gotowe operacje:
grupowanie fraz, ranking tekstów wobec zapytania i eksport wektorów. Działa lokalnie — teksty
klienta nie opuszczają serwera.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/osadzenia-pl` → `dokumenty/mmlw/program/osadzenia_pl.py` w środowisku `wiedza` |
| model | `/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large` (1024 wymiary) |
| tryb sieci | offline (`HF_HUB_OFFLINE=1` w nakładce) |
| wejście | plik tekstowy, wiersz = tekst; `-` czyta ze standardowego wejścia; puste wiersze pomijane |
| czas | wczytanie modelu i kilka fraz około 10 s przy `OMP_NUM_THREADS=8` |

## Kiedy osadzenia-pl, a kiedy inny program

| Zadanie | Program |
|---|---|
| grupy słów kluczowych, frazy do podstron, ranking tekstów | `osadzenia-pl` |
| własny skrypt RAG, reranker, Qdrant w pamięci, ocena modeli | `python-wiedza` |
| trwała baza wektorowa | `qdrant` |
| crawl witryny, tytuły, H1, treść podstron | `advertools` |
| wolumeny i dane o ruchu | `gsc`, `slowa-kluczowe` |

## Polecenia

| Polecenie | Opcje | Wynik |
|---|---|---|
| `osadzenia-pl grupuj frazy.txt` | `--prog P` (domyślnie 0,85), `--json` | grupy `[N] fraza \| fraza …` od największej |
| `osadzenia-pl szukaj "zapytanie" teksty.txt` | `-k K` (domyślnie 10), `--json` | `podobieństwo<TAB>tekst` malejąco |
| `osadzenia-pl koduj teksty.txt -o w.npy` | `--zapytania`, `-o .npy\|.json` | wektory znormalizowane |
| opcja ogólna | `--paczka N` (przed podpoleceniem, domyślnie 16) | rozmiar partii kodowania |

## Przepisy

### Grupowanie fraz i przegląd progów

```bash przepis
# limit: 300
printf 'ekspres do kawy\nekspres ciśnieniowy do domu\nmłynek żarnowy do kawy\nodkamienianie ekspresu\nserwis ekspresów Łódź\nnaprawa ekspresu Łódź\n' > frazy.txt
OMP_NUM_THREADS=8 osadzenia-pl grupuj frazy.txt --prog 0.9 2>/dev/null
OMP_NUM_THREADS=8 python-wiedza "$SKILL_DIR/scripts/przeglad-progow.py" frazy.txt 0.85,0.9,0.92 2>/dev/null
# oczekiwane: [1] ekspres do kawy | ekspres ciśnieniowy do domu | młynek żarnowy do kawy | odkamienianie ekspresu
# oczekiwane: prog 0.85: grup 1
# oczekiwane: prog 0.92: grup 5
```

Próg poniżej 0,85 łączy całą branżę, 0,92 rozbija prawie wszystko; zwykle 0,9–0,92, a granice grup
poprawiasz ręcznie według intencji wyszukiwania (`references/grupowanie-i-progi.md`).

### Która strona odpowiada na zapytanie

```bash przepis
# limit: 200
printf 'Kontakt z serwisem ekspresów w Łodzi, ul. Piotrkowska 1\nOferta ekspresów ciśnieniowych do domu i biura\nBlog: jak odkamienić ekspres krok po kroku\n' > strony.txt
OMP_NUM_THREADS=8 osadzenia-pl szukaj "gdzie naprawić ekspres w Łodzi" strony.txt -k 1 2>/dev/null
# oczekiwane: Kontakt z serwisem ekspresów w Łodzi
```

### Lista podstron z crawla i dopasowanie frazy

```bash przepis
# limit: 200
printf '%s\n' '{"url":"https://kawa.pl/kontakt","status":200,"title":"Kontakt – serwis ekspresów Łódź","h1":"Kontakt","body_text":"Serwis i naprawa ekspresów w Łodzi."}' \
  '{"url":"https://kawa.pl/oferta","status":200,"title":"Oferta ekspresów","h1":"Oferta@@Promocje","body_text":"Ekspresy do domu i biura."}' \
  '{"url":"https://kawa.pl/stare","status":404,"title":"","h1":"","body_text":""}' > crawl.jl
python3 "$SKILL_DIR/scripts/strony-z-crawla.py" crawl.jl strony.txt
OMP_NUM_THREADS=8 osadzenia-pl szukaj "naprawa ekspresu Łódź" strony.txt -k 1 --json 2>/dev/null > wynik.json
python3 -c 'import json; print("najlepsza:", json.load(open("wynik.json"))[0]["tekst"].split(" | ")[0])'
# oczekiwane: stron: 2
# oczekiwane: najlepsza: https://kawa.pl/kontakt
```

Strony ze statusem innym niż 200 skrypt pomija. Progi luk treściowych i kanibalizacji:
`references/frazy-podstrony-i-wektory.md`.

### Wektory do pliku

```bash przepis
# limit: 200
printf 'faktura VAT\nkorekta faktury\nreklamacja ekspresu\n' > teksty.txt
OMP_NUM_THREADS=8 osadzenia-pl koduj teksty.txt -o w.npy 2>/dev/null
python-wiedza -c 'import numpy as n; a = n.load("w.npy").astype("float32"); print(a.shape, round(float(n.linalg.norm(a[0])), 2), int(n.isnan(a).sum()))'
# oczekiwane: 3 tekstow -> w.npy (1024 wymiarow)
# oczekiwane: (3, 1024) 1.0 0
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wszystkie frazy w jednej grupie | wysokie tło podobieństwa w jednej branży | `--prog 0.9`–`0.92`, przegląd progów |
| grupy zmieniają się po przestawieniu fraz | grupowanie zachłanne w kolejności wejścia | najważniejsze frazy na początku |
| `brak tekstow na wejsciu` | pusty plik albo same puste wiersze | sprawdź plik wejściowy |
| wektory `.npy` w `float16` | zapis oszczędzający miejsce | `astype("float32")` przed obliczeniami |
| długi czas na dużych listach | każde wywołanie wczytuje model | `koduj` raz, podobieństwa w `python-wiedza` |
| proces zajmuje wszystkie rdzenie | domyślne wątki torch | `OMP_NUM_THREADS=8`, `nice -n 10` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/grupowanie-i-progi.md` | algorytm grupowania, dobór progu, czytanie podobieństw |
| `references/frazy-podstrony-i-wektory.md` | frazy do podstron po crawlu, luki i kanibalizacja, formaty wektorów, wydajność |
| `scripts/przeglad-progow.py` | dobór progu: liczba grup dla kilku progów z jednego kodowania |
| `scripts/strony-z-crawla.py` | lista podstron do rankingu z pliku crawla advertools |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osadzenia-pl` · danaco-id-0043 · plik `SKILL.md`
