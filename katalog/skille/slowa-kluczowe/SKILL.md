---
name: slowa-kluczowe
description: "Wybiera frazy kluczowe z polskiego tekstu semantycznie: KeyBERT na modelu MMLW (mmlw-retrieval-roberta-large) z kandydatami z fraz rzeczownikowych spaCy, lokalnie na CPU, deterministycznie; wynik z podobieństwem 0–1, pokrętło różnorodności --mmr, skrypt wsadowy z frazami z przyimkiem (ekspres do kawy) i łączeniem form odmiany. Używaj zawsze, gdy zadanie brzmi: frazy kluczowe artykułu, tagi i temat tekstu, czy tekst jest o tym, o czym ma być, wspólne tematy serii wpisów, frazy do title i nagłówków, także gdy użytkownik nie wymienia KeyBERT."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1105
  program: slowa-kluczowe
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "KeyBERT 0.9, MMLW roberta-large"
---

# slowa-kluczowe — frazy streszczające polski tekst

Potok: spaCy (`pl_core_news_lg`) tnie tekst na zdania i wybiera kandydatów — ciągi przymiotników
i rzeczowników z co najmniej jednym rzeczownikiem, nie zaczynające się od słowa funkcyjnego. Model
MMLW zamienia tekst i kandydatów na wektory, wynik frazy to podobieństwo kosinusowe do całego tekstu
(0–1), a KeyBERT wybiera `-n` fraz z MMR. Wynik jest deterministyczny — licz raz i zapisuj.

Wynik to frazy, które najlepiej streszczają **ten** tekst, a nie to, czego szukają ludzie. Popyt
sprawdzasz osobno (`gsc`, `copy-podpowiedzi`).

## Kiedy slowa-kluczowe, a kiedy inny program

- **slowa-kluczowe** — tematy i frazy dobrane znaczeniowo: tagi, title, nagłówki, kontrola, czy
  strona trzyma się tematu; artykuły od kilkudziesięciu słów.
- **yake** — szybki szkic statystyczny bez modelu (milisekundy, bez 2 GB RAM).
- **gsc** — frazy, na które strona naprawdę się wyświetla; **copy-podpowiedzi**, **copy-serp** —
  popyt i tytuł pod wynik wyszukiwania.
- **advertools** — n-gramy i struktura całego serwisu po crawlu.

## Zasady pracy

1. **Jedno wywołanie kosztuje ok. 10–25 s i 2,1 GB RAM** (ładowanie modelu na CPU). Wiele tekstów
   przetwarzaj `scripts/frazy-wsadowo.sh` — model ładuje się raz, potem ok. 5 s na plik.
2. **Ogranicz wątki i priorytet.** Bez limitu jeden przebieg zajmuje ok. 9 rdzeni:
   `OMP_NUM_THREADS=4 nice -n 10 slowa-kluczowe …`; skrypt wsadowy ma `WATKI=4` i `nice`.
3. **Frazy z przyimkiem nie są kandydatami w programie.** „ekspres do kawy”, „filtr do wody” —
   często fraza główna w SEO — daje dopiero skrypt wsadowy (wyłącza też angielskie słowa stopu
   KeyBERT, które usuwają „do”).
4. **Frazy wracają w formie z tekstu** („osobnego młynka”, „twardą wodą”). Skrypt wsadowy łączy
   formy po lematach spaCy i zapisuje lemat w `--tsv`; lematy bywają błędne („rodzaj młynko”),
   więc tagi poprawia człowiek albo `odmiana`.
5. **`--mmr` steruje różnorodnością**: 0 — najtrafniejsze, ale powtórzenia tej samej rzeczy
   w różnych formach; 0,9 — szeroko, z szumem („życie”, „parametry”). Strona: 0,3–0,5, tagi bloga:
   0,6–0,7.
6. **Wejście bez menu i stopek.** Nawigacja w tekście daje frazy z menu; treść strony wyciągaj
   wcześniej (`trafilatura`), dokument konwertuj (`pandoc -t plain`). Pasek ładowania wag idzie
   na stderr — wynik czytaj ze stdout.

## Przepisy

Artykuł o ekspresach: frazy z wynikiem, brak frazy z przyimkiem w zwykłym wywołaniu:

```bash przepis
# limit: 300
sed -n 3p "$SKILL_DIR/assets/artykul-ekspres.txt" > art.txt
OMP_NUM_THREADS=4 nice -n 10 slowa-kluczowe art.txt -n 6 --ngram 1-3 2> /dev/null > frazy.tsv
cat frazy.tsv
grep -c 'ekspres do kawy' frazy.tsv || echo "fraza z przyimkiem: brak"
# oczekiwane: rodzaj młynka
# oczekiwane: automatyczny ekspres
# oczekiwane: fraza z przyimkiem: brak
```

Frazy dwu- i trzywyrazowe z wysoką różnorodnością, tekst ze standardowego wejścia:

```bash przepis
# limit: 300
export OMP_NUM_THREADS=4
sed -n 3p "$SKILL_DIR/assets/artykul-ekspres.txt" > art.txt
nice -n 10 slowa-kluczowe art.txt --ngram 2-3 --mmr 0.7 -n 5 2> /dev/null | cut -f2
echo "Krótki tekst o kawie." | nice -n 10 slowa-kluczowe - -n 2 2> /dev/null | head -1
# oczekiwane: ekspres kolbowy
# oczekiwane: autoryzowany serwis
# oczekiwane: krótki tekst
```

Wsad dwóch tekstów jednym ładowaniem modelu: fraza z przyimkiem i plik TSV z lematami:

```bash przepis
# limit: 300
sed -n 3p "$SKILL_DIR/assets/artykul-ekspres.txt" > a.txt
printf 'Biuro rachunkowe w Krakowie prowadzi pełną księgowość dla spółek. Doradztwo podatkowe i kadry dla małych firm.\n' > b.txt
bash "$SKILL_DIR/scripts/frazy-wsadowo.sh" a.txt b.txt -n 5 --tsv frazy.tsv 2> /dev/null
head -1 frazy.tsv
# oczekiwane: ekspres do kawy
# oczekiwane: == b.txt
# oczekiwane: plik	wynik	lemat	forma
```

## Opcje

| Opcja | Działanie |
|---|---|
| `plik` albo `-` | tekst UTF-8 z pliku albo ze standardowego wejścia |
| `-n N` | liczba fraz (domyślnie 10) |
| `--ngram 1-3` | długość fraz: `1-1` tagi, `2-3` frazy opisowe |
| `--mmr 0.5` | waga różnorodności MMR (zawsze włączony) |

Skrypt wsadowy: `frazy-wsadowo.sh pliki… [-n 8] [--mmr 0] [--ngram 1-3] [--tsv plik]`, zmienna
`WATKI` (domyślnie 4).

## Jak używać wyniku

- Fraza główna strony: przecięcie wyniku z popytem (`gsc`, `copy-podpowiedzi`); fraza z wynikiem
  0,85, której nikt nie szuka, nie jest frazą kluczową.
- Title i H1: 1–2 frazy w formie naturalnej; reszta w H2 i treści.
- Strona „o czymś innym”: jeśli w czołówce nie ma usługi lub produktu strony, a najwyższy wynik jest
  poniżej ok. 0,7, tekst rozjeżdża się z celem — wróć do briefu.
- Seria tekstów: `cut -f3 frazy.tsv | tail -n +2 | sort | uniq -c | sort -rn` — lematy wspólne wielu
  tekstom to tagi kampanii.

## Weryfikacja wyniku

Lista przejrzana przez człowieka (śmieci typu „domach” odrzucone), formy sprowadzone do mianownika,
frazy porównane z popytem; przy wsadzie zapisany TSV z parametrami wywołania.

## Pliki paczki

- `scripts/frazy-wsadowo.sh` i `scripts/frazy_wsadowo.py` — wsad wielu plików z jednym ładowaniem
  modelu, frazy z przyimkiem, łączenie form po lematach, TSV; użyj zawsze przy więcej niż jednym tekście.
- `assets/artykul-ekspres.txt` — artykuł próbny (ok. 100 słów, wiersz 3 pliku: `sed -n 3p`) do
  sprawdzenia parametrów przed pracą na tekstach klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slowa-kluczowe` · danaco-id-1105 · plik `SKILL.md`
