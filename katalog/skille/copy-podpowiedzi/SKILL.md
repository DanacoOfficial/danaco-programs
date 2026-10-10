---
name: copy-podpowiedzi
description: "copy-podpowiedzi zbiera frazy i pytania, o które ludzie naprawdę pytają, z podpowiedzi wyszukiwarek Google, YouTube, Bing i DuckDuckGo bez kluczy API i kont: rozwija frazę bazową pytaniami (jak, czy, dlaczego), modyfikatorami (cena, opinie, vs, ranking) i alfabetem, dzieli wynik na intencje (transakcyjna, wyboru i porównań, informacyjna, lokalna, nawigacyjna), oznacza pytania do FAQ i zapisuje CSV lub JSON. Używaj zawsze, gdy pada: o co pytają klienci, frazy do artykułu, pytania do FAQ, długi ogon, intencja wyszukiwania, słownictwo klientów do nagłówków, także gdy nikt nie wymienia podpowiedzi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1069
  program: copy-podpowiedzi
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-podpowiedzi

Podpowiedzi wyszukiwarki to najtańsze badanie języka klientów: pokazują, jak ludzie formułują problem, zanim zobaczą ofertę. Program nie podaje liczby wyszukiwań ani trudności fraz: daje słownictwo, pytania do FAQ, kąty nagłówków i frazy długiego ogona oraz ich intencję.

Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/podpowiedzi.py`, nakładka `copy-podpowiedzi`, środowisko `warsztat-copy`. Wymaga dostępu do sieci. Zapytania idą co 0,3 s, a odpowiedzi są trzymane 7 dni w `$XDG_CACHE_HOME/copy-warsztat/podpowiedzi` (bez `XDG_CACHE_HOME` w `$TMPDIR`), więc powtórzenie tego samego zapytania nie pyta sieci.

## Opcje (sprawdzone w `copy-podpowiedzi --help`)

| Opcja | Działanie |
|---|---|
| `fraza` | fraza bazowa; zapytania: fraza, „fraza ” (ze spacją) i pytania „jak/czy/co/gdzie/ile/dlaczego/kiedy/jaki/który/po co fraza” |
| `--modyfikatory` | dodaje 20 zapytań: cena, opinie, najlepszy, ranking, tani, dla, do, z, bez, na, vs, czy warto, promocja, sklep, allegro, forum, test, jaki wybrać, w pobliżu, 2026 |
| `--abc` | dodaje „fraza a”, „fraza b” itd. (25 liter): długi ogon |
| `--bez-pytan` | pomija 10 zapytań z prefiksem pytającym |
| `--zrodla google,bing,youtube,duckduckgo` | źródła rozdzielone przecinkami; domyślnie `google`; fraza z kilku źródeł ma w tekście gwiazdkę |
| `--jezyk en` | rynek angielski (en-US) zamiast polskiego |
| `--csv plik.csv` | kolumny `fraza,intencje,zrodla,pytanie` (intencje i źródła rozdzielone `|`) |
| `--json` | `{fraza, zapytan, fraz, frazy: [{fraza, intencje, zrodla, ile_zrodel, pytanie}]}` |

Liczba zapytań dla polskiej frazy: 12 domyślnie, 2 z `--bez-pytan`, plus 20 z `--modyfikatory`, plus 25 z `--abc`. Czas pierwszego przebiegu to w przybliżeniu liczba zapytań razy 0,3 s plus opóźnienie sieci, np. 12 zapytań ok. 4 s, a pełny zestaw (57 zapytań) ok. 25 s.

## Intencje

Intencję przypisują reguły słownikowe do frazy; fraza może mieć kilka intencji albo `ogólna`, gdy żadna reguła nie pasuje.

| Intencja | Sygnały | Typ strony |
|---|---|---|
| transakcyjna | kup, cena, sklep, promocja, tani, zamów, rabat, allegro, ceneo | karta produktu, cennik, landing promocji |
| wyboru i porównań (druga grupa raportu, po transakcyjnej) | najlepszy, ranking, opinie, test, porównanie, vs, czy warto, jaki wybrać, forum | poradnik zakupowy, porównanie, kategoria |
| informacyjna | początek jak, co, czy, dlaczego, ile, kiedy, gdzie; instrukcja, poradnik | artykuł, FAQ, baza wiedzy |
| lokalna | w pobliżu, nazwy większych miast | strona usługi lokalnej |
| nawigacyjna | logowanie, kontakt, marki sklepów | strona marki lub sklepu |
| ogólna | reszta: najczęściej cechy i warianty produktu | nazwy kategorii, filtry, sekcje korzyści |

Jedna strona obsługuje jedną intencję. Karta produktu nie wygra frazy „jak odkamienić ekspres”, a artykuł frazy „ekspres do kawy cena”: rozdziel treści i połącz je linkami.

## Przepływ pracy

1. Ustal frazę bazową tak, jak nazwałby ją klient, nie jak nazywa ją firma.
2. Uruchom przebieg szeroki: `--zrodla google,bing --modyfikatory --abc --csv frazy.csv`. Dla niszy zacznij od `--bez-pytan`, żeby ocenić, czy wyszukiwarki w ogóle podpowiadają.
3. Pogrupuj wynik według intencji i przeczytaj każdą grupę innym pytaniem (`references/intencje-i-zastosowanie.md`): ogólne to cechy i segmenty, frazy wyboru i porównań to kryteria wyboru, informacyjne z „dlaczego…nie…” to bóle klientów.
4. Wybierz 6–10 pytań do FAQ (`references/pytania-do-faq.md`) i przejdź do analizy konkurencji (`copy-konkurencja`).
5. Frazy z więcej niż jednego źródła (gwiazdka) mają większe znaczenie niż frazy z jednego.

## Przepisy

### Błąd nieznanego źródła (bez sieci)

```bash przepis
copy-podpowiedzi "ekspres do kawy" --zrodla google,ask 2>&1 | head -2 || true
# oczekiwane: nieznane źródło ask
# oczekiwane: dostępne: google, youtube, bing, duckduckgo
```

### Pytania i intencje z gotowego wyniku (bez sieci)

```bash przepis
python3 "$SKILL_DIR/scripts/pytania-i-intencje.py" "$SKILL_DIR/assets/wynik-przyklad.json" --limit 3
python3 "$SKILL_DIR/scripts/pytania-i-intencje.py" "$SKILL_DIR/assets/wynik-przyklad.json" --min-zrodel 2 || echo "kod=$?"
# oczekiwane: fraza: ekspres do kawy, fraz: 83
# oczekiwane: intencja informacyjna: 71
# oczekiwane: pytania do FAQ (3 z 71)
# oczekiwane: kod=1
```

Przykładowy wynik pochodzi z polskiej frazy „ekspres do kawy” (Google, 12 zapytań, 83 frazy po odrzuceniu fraz o intencji wyboru). Ponieważ ma jedno źródło, filtr `--min-zrodel 2` nie zostawia nic i skrypt kończy się kodem 1 z komunikatem.

### Podstawowy przebieg: struktura wyniku

```bash przepis
copy-podpowiedzi "ekspres do kawy" --bez-pytan --json > wynik.json 2> bledy.txt
python3 -c "
import json
d = json.load(open('wynik.json'))
print('fraza:', d['fraza'], '| zapytan:', d['zapytan'])
print('pola:', ','.join(sorted(d['frazy'][0])) if d['frazy'] else 'brak fraz (sprawdź sieć)')
"
# oczekiwane: zapytan: 2
```

Gdy sieć jest niedostępna, program nie kończy się błędem: wypisuje `(google: … — błąd: …)` na stderr i zwraca zero fraz. Zawsze patrz na `fraz` i plik `bledy.txt`.

### Eksport CSV i zestaw polskich pytań

```bash przepis
copy-podpowiedzi "ekspres do kawy" --csv frazy.csv > podsumowanie.txt 2> bledy.txt
head -1 frazy.csv
grep -c "z 12 zapytań" podsumowanie.txt
# oczekiwane: fraza,intencje,zrodla,pytanie
# oczekiwane: 1
```

## Pułapki

- Sieć niedostępna albo zablokowana to zero fraz bez kodu błędu; błąd jest tylko na stderr.
- Pole `pytanie` wynika z pierwszego słowa frazy, więc wśród „pytań” są też frazy typu „co ekspres do kawy saeco” (rozwinięcie marki). Przed użyciem w FAQ wybierz te, które brzmią jak pełne pytanie.
- Tekstowy raport pokazuje najwyżej 60 fraz na intencję i 30 pytań; pełny zestaw daje `--csv` lub `--json`.
- Fraza bazowa jest pomijana w wynikach, a frazy są sprowadzone do małych liter, ze spacjami zwiniętymi.
- Modyfikator `2026` jest wpisany na stałe; po zmianie roku przejrzyj frazy ręcznie.
- Podpowiedzi to dane z publicznych końcówek autouzupełniania: używaj ich do badań, nie do masowego odpytywania. Odstęp 0,3 s i pamięć podręczna są po to, by tak było.
- Intencja jest zgadywana regułami: fraza „ekspres do kawy z lidla” trafia do transakcyjnej i nawigacyjnej, a oczywista intencja bywa `ogólna`. Klasyfikuj ręcznie przy briefie.

## Pliki paczki

- `references/intencje-i-zastosowanie.md`: jak czytać każdą grupę intencji i co z niej zrobić w tekście, z rozpracowanym przykładem; czytaj po pierwszym przebiegu.
- `references/pytania-do-faq.md`: jak wybrać 6–10 pytań, jak na nie odpowiadać i jak przygotować dane strukturalne FAQ; czytaj przy pisaniu sekcji pytań.
- `assets/wynik-przyklad.json`: fragment prawdziwego wyniku dla frazy „ekspres do kawy” (Google, 12 zapytań, 83 frazy) do prób bez sieci.
- `scripts/pytania-i-intencje.py`: liczność intencji i lista pytań do FAQ z pliku `--json`; opcje `--min-zrodel` i `--limit`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-podpowiedzi` · danaco-id-1069 · plik `SKILL.md`
