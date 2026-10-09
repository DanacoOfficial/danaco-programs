---
name: slowa-kluczowe
description: "Frazy kluczowe z tekstu polskiego lokalnie na CPU — KeyBERT na modelu MMLW (`mmlw-retrieval-roberta-large`) z kandydatami z fraz rzeczownikowych spaCy (`pl_core_news_lg`), deterministycznie; `slowa-kluczowe plik -n --ngram --mmr` oraz przetestowany skrypt wsadowy `references/frazy_wsadowo.py` (model ładowany raz, frazy z przyimkiem typu „ekspres do kawy”, łączenie form odmiany, limit 8 wątków). Uczy, jak czytać wynik (formy odmienione, granice MMR, czego narzędzie nie widzi) i jak wpiąć frazy w SEO i tagowanie. Sięgaj po ten skill przy „frazy kluczowe artykułu”, „tagi i temat tekstu”, „czy tekst jest o tym, o czym ma być”, „wspólny rdzeń tematów serii tekstów”. Popyt i pytania klientów → `copy-podpowiedzi` (`copy-seo-badanie`); dane z Google → `gsc`; grupowanie fraz → `osadzenia-pl` (`seo-tresc`)."
---

# slowa-kluczowe — frazy kluczowe z polskiego tekstu

## 1. Jak to działa i czego nie umie

Potok: (1) spaCy tnie tekst na zdania i wybiera **kandydatów** — ciągi przymiotników
i rzeczowników z co najmniej jednym rzeczownikiem, nie zaczynające się od słowa funkcyjnego;
(2) MMLW zamienia tekst i kandydatów na wektory, wynik frazy = podobieństwo kosinusowe do całego
tekstu (0–1); (3) KeyBERT wybiera `-n` fraz z MMR (`--mmr` = waga różnorodności).

Wynik to **frazy, które najlepiej streszczają ten tekst** — nie to, czego szukają ludzie. Dlatego:
- frazy z przyimkiem („ekspres do kawy”, „filtr do wody”) **nie są kandydatami** w `slowa-kluczowe`
  (przyimek przerywa wzorzec) — a w SEO to często fraza główna; użyj skryptu wsadowego (przepis 4);
- frazy wracają **w formie z tekstu** („osobnego młynka”, „młynkiem żarnowym”), nie w mianowniku;
- wysoki wynik ≠ popyt: popyt sprawdzasz w `copy-podpowiedzi` i `gsc`.

Wynik jest deterministyczny (sprawdzone: dwa przebiegi identyczne) — licz raz i zapisuj.

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/slowa-kluczowe` → `/danaco-nexus/danaco-programs/tresci/nlp-pl/srodowisko/bin/python …/program/slowa_kluczowe.py` |
| Model | `MMLW_MODEL=/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large` (offline) |
| Opcje | `plik` albo `-` (stdin), `-n` (10), `--ngram 1-3`, `--mmr 0.5` (MMR zawsze włączony) |
| Czas i pamięć | artykuł 147 słów: 10,1 s pierwszy raz, 6,5 s kolejny; szczyt ok. 2,1 GB RAM |

Ciężki proces (transformer): `nice -n 19`, jeden naraz, sprawdź `free -g` przy dużych wsadach.

## 3. Przepisy (sprawdzone 02.10.2026 na artykule o wyborze ekspresu, 147 słów)

### Przepis 1. Domyślnie

```bash
nice -n 19 slowa-kluczowe art.txt -n 8 --ngram 1-3
# 0.817 rodzaj młynka   0.814 automatyczny ekspres   0.795 spieniacz automatyczny   0.775 cappuccino
# 0.753 ekspres kolbowy  0.752 domach  0.749 twarda woda  0.714 dostępność części zamiennych
```

Czytanie: czołówka trafia w temat (młynek, automatyczny ekspres, spienianie), ale są śmieci
(„domach”) i brak frazy głównej „ekspres do kawy” (przyimek — rozdz. 1). Każdy wynik przeglądaj,
zanim trafi do title czy tagów.

### Przepis 2. Pokrętło `--mmr` — zmierzone skrajności

```bash
slowa-kluczowe art.txt --mmr 0 -n 8
# rodzaj młynka, automatyczny ekspres, spieniacz automatyczny, młynek żarnowy, osobnego młynka, młynkiem żarnowym, spieniania mleka, spieniacz
slowa-kluczowe art.txt --mmr 0.9 -n 8
# rodzaj młynka, cappuccino, piankę jednym przyciskiem, regulacją stopnia, dostępność części zamiennych, życie, autoryzowany serwis, parametry
```

`0` — same najtrafniejsze, ale **powtórzenia tej samej rzeczy w różnych formach** (3 × młynek);
`0.9` — szeroko, ale z szumem („życie”, „parametry”). Rozsądnie: 0,3–0,5 dla fraz SEO strony,
0,6–0,7 dla listy tematów/tagów bloga. Formy odmiany łączy skrypt z przepisu 4.

### Przepis 3. Długość fraz

```bash
slowa-kluczowe art.txt --ngram 2-3 --mmr 0.3 -n 6
# rodzaj młynka, automatyczny ekspres, spieniacz automatyczny, osobnego młynka, spieniania mleka, regulacją stopnia mielenia
```

`1-1` — tagi jednowyrazowe (do bazy treści; znormalizuj do mianownika), `2-3` — frazy
opisowe (nagłówki, sekcje), `1-3` — przegląd mieszany.

### Przepis 4. Wsad z przyimkami i łączeniem form (`references/frazy_wsadowo.py`)

```bash
MMLW_MODEL=/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large nice -n 19 \
  /danaco-nexus/danaco-programs/tresci/nlp-pl/srodowisko/bin/python /danaco-nexus/danaco-programs/katalog/skille/slowa-kluczowe/references/frazy_wsadowo.py \
  teksty/*.txt -n 10 --tsv frazy.tsv
# modele załadowane w 3,6 s; potem ok. 2,1 s na plik
# 0.817 rodzaj młynka  0.814 automatyczny ekspres  0.809 ekspres do kawy  0.805 system spieniania mleka
# 0.802 kawy do domu   0.795 spieniacz automatyczny  0.793 młynek żarnowy  …
```

Co robi inaczej niż `slowa-kluczowe`:
- kandydaci mogą mieć przyimek między rzeczownikiem a dalszą częścią (`do`, `z`, `na`, `dla`,
  `bez`, `od`, `w`, `pod`, `przed`, `po`);
- **wyłącza domyślne angielskie stop-słowa KeyBERT** — z nimi `do` znika z dokumentu i frazy
  „ekspres do kawy” nie da się dopasować (sprawdzone: bez `stop_words=None` fraza nie pojawia się
  mimo wyniku 0,809, wyższego niż 6. pozycja listy);
- grupuje kandydatów po lematach spaCy (jedna fraza na grupę, forma o najwyższym wyniku),
  lemat zapisuje w `--tsv` (`plik, wynik, lemat, forma`);
- `torch.set_num_threads(8)` (zmienna `WATKI`) — bez limitu jeden przebieg zajmował ok. 9 rdzeni
  (80 s czasu CPU w 9 s).

Dla dużych wsadów (blog, katalog produktów) zawsze ten skrypt zamiast pętli `slowa-kluczowe`
(każde wywołanie ładuje model od nowa: 6–10 s).

### Przepis 5. Czy tekst jest o tym, o czym ma być

```bash
slowa-kluczowe strona.txt --ngram 2-3 --mmr 0.4 -n 10 | cut -f2
```

Jeśli w czołówce nie ma usługi/produktu, dla którego strona powstała, treść „rozjeżdża się”
z celem — wróć do briefu (`copy-seo-badanie`). Najwyższy wynik poniżej ok. 0,7 zwykle oznacza
tekst rozproszony albo bardzo krótki.

### Przepis 6. Rdzeń tematów serii tekstów

```bash
… frazy_wsadowo.py kampania/*.txt -n 8 --tsv k.tsv
cut -f3 k.tsv | tail -n +2 | sort | uniq -c | sort -rn | head      # lematy powtarzające się w wielu tekstach
```

Frazy obecne w wielu tekstach to tagi kampanii; frazy pojedyncze — tematy konkretnych wpisów.

### Przepis 7. Przygotowanie wejścia

```bash
trafilatura -u https://strona.pl/artykul > art.txt                     # treść bez menu i stopki
pandoc dokument.docx -t plain -o art.txt
rg -v '^\s*$' surowy.txt | slowa-kluczowe - -n 10                       # stdin
```

Menu, stopki i znaczniki w wejściu dają frazy z nawigacji. Transkrypcje (`whisperx`) poprawiaj
przed analizą — błędnie rozpoznane nazwy własne potrafią mieć wysoki wynik.

## 4. Jak używać wyniku (SEO i treść)

- Fraza główna i poboczne strony: przecięcie wyników tego skilla z popytem (`copy-podpowiedzi`,
  `gsc`) — fraza, której nikt nie szuka, nie jest frazą kluczową, nawet z wynikiem 0,85.
- Title i H1: 1–2 frazy, forma naturalna, bez upychania; reszta w nagłówkach H2 i treści.
- Tagi: lematy (`--tsv`), po ręcznym przeglądzie, w mianowniku.
- Porównanie wersji tekstu (przed/po redakcji): `diff <(cut -f2 a.txt) <(cut -f2 b.txt)` na
  wynikach z tymi samymi parametrami.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak frazy głównej z przyimkiem | wzorzec kandydatów bez przyimków | `frazy_wsadowo.py` |
| ta sama rzecz 3 razy w różnych formach | `--mmr` niski, brak lematów | `--mmr 0.4` albo skrypt wsadowy |
| słowa ogólne („życie”, „parametry”) | `--mmr` wysoki | 0,3–0,5 |
| frazy z menu i stopki | brudne wejście | `trafilatura`, `pandoc` |
| wsad trwa długo | model ładowany per plik | skrypt wsadowy |
| obciążenie wielu rdzeni | brak limitu wątków | `WATKI=8`/`OMP_NUM_THREADS=8`, `nice` |
| tekst angielski daje słabe frazy | modele polskie | narzędzie dla danego języka |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `copy-seo-badanie` (`copy-podpowiedzi`, `copy-serp`) | popyt, intencja, title |
| `gsc` | rzeczywiste zapytania witryny |
| `seo-tresc` (`trafilatura`, `osadzenia-pl`) | czysta treść, grupy fraz, dopasowanie fraz do stron |
| `whisperx`, `pandoc` | tekst z nagrań i dokumentów |

## 7. Licencja

KeyBERT i spaCy — MIT; model `pl_core_news_lg` 3.8.0 — **GNU GPL 3.0** (pole `license` w
`meta.json`; ważne przy dystrybucji modelu razem z produktem, nie przy samej analizie tekstu);
MMLW — Apache-2.0 (`README.md` modelu). Frazy wyciągnięte z tekstu klienta należą do klienta.
