---
skill: osadzenia-pl
danaco-id: danaco-id-0043
program: osadzenia-pl
plik: references/frazy-podstrony-i-wektory.md
temat: "Przypisanie fraz do podstron po crawlu, luki treściowe, kanibalizacja, eksport wektorów"
---

# Frazy, podstrony i wektory

## Kiedy czytać ten plik

Czytaj, gdy po crawlu witryny trzeba przypisać frazy kluczowe do istniejących podstron, znaleźć luki
treściowe i strony konkurujące o tę samą frazę albo zapisać wektory do dalszej analizy lub bazy
wektorowej.

## Przebieg: frazy do podstron

1. Crawl witryny `advertools crawl` (skill `advertools`) do `crawl.jl`.
2. `python3 $SKILL_DIR/scripts/strony-z-crawla.py crawl.jl strony.txt` — wiersz na stronę ze
   statusem 200: „adres | title | H1 | pierwsze 300 znaków treści” (wiele H1 łączy ukośnikiem).
3. Dla każdej frazy: `osadzenia-pl szukaj "fraza" strony.txt -k 3 --json`.
4. Decyzja na wyniku pierwszej i drugiej strony:

| Sytuacja | Wniosek |
|---|---|
| najlepsza strona ≥ 0,75, druga wyraźnie niżej | fraza ma swoją podstronę — optymalizuj ją |
| najlepsza strona < 0,75 | luka treściowa — nowa podstrona albo sekcja |
| dwie strony z wynikami różniącymi się o mniej niż 0,03 | ryzyko kanibalizacji — połącz albo rozdziel tematy |

Przy setkach fraz uruchamiaj `szukaj` raz na frazę w pętli tylko dla małych list: każde wywołanie
wczytuje model (kilka sekund). Dla dużych list policz wektory raz (`koduj`) i licz podobieństwa
w `python-wiedza` jako iloczyn macierzy.

## Wektory

| Polecenie | Wynik |
|---|---|
| `osadzenia-pl koduj teksty.txt -o w.npy` | macierz N×1024, `float16`, wektory znormalizowane (norma 1,0) |
| `osadzenia-pl koduj teksty.txt -o w.json` | lista obiektów `{"tekst", "wektor"}` z wartościami `float32` |
| `osadzenia-pl koduj zapytania.txt --zapytania -o q.npy` | wektory krótkich zapytań z przedrostkiem „zapytanie: ” |

- Plik `.npy` w `float16` przed obliczeniami zamień na `float32` (`np.load(...).astype("float32")`).
- `koduj -o *.json` przed 02.10.2026 zapisywał same `NaN`; obecna wersja zapisuje poprawne liczby.
- Do bazy wektorowej (`qdrant`) używaj kolekcji o wymiarze 1024 i odległości kosinusowej.
- `--paczka N` (domyślnie 16) to rozmiar partii przy kodowaniu; większa partia przyspiesza długie
  listy kosztem pamięci.

## Wydajność

Wczytanie modelu MMLW RoBERTa large i zakodowanie kilku fraz trwa około 10 s przy
`OMP_NUM_THREADS=8`; tysiące fraz — minuty. Uruchamiaj z `nice -n 10` i ograniczeniem wątków, listy
dziel na partie po kilka tysięcy wierszy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osadzenia-pl` · danaco-id-0043 · plik `references/frazy-podstrony-i-wektory.md`
