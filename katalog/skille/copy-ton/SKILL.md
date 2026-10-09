---
name: copy-ton
description: "copy-ton: ton, sentyment i emocje tekstu PL/EN lokalnie: modele HerBERT i bardsai (PL), RoBERTa i GoEmotions (EN), słownik plWordNet-emo (emocje i wartości słów) oraz profil 10 tonów marki na osadzeniach MMLW. Sięgaj po ten skill przy zleceniach: czy tekst brzmi przyjaźnie, luksusowo, urzędowo czy pilnie, sentyment i emocje opinii albo tekstu reklamowego, porównanie tonu wariantów nagłówka, które słowa niosą emocję tekstu, sprawdź ton marki, zmień ton tekstu, własny profil tonu marki. Redakcję stylu robi copy-styl, czytelność czytelnosc, typografię typografia-pl."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program copy-ton: skrypt własny; modele HerBERT, bardsai, RoBERTa (CC BY 4.0), GoEmotions (MIT), MMLW (Apache-2.0); plWordNet-emo wg licencji plWordNet"
compatibility: "danaco-nexus: uruchamianie po nazwie copy-ton; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0386
  program: copy-ton
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (2026-10-01); modele HerBERT, bardsai, RoBERTa"
---

# copy-ton — ton, sentyment i emocje tekstu

Polecenie `copy-ton` ocenia, jak brzmi tekst. Daje cztery warstwy: sentyment (pozytywny czy negatywny), emocje,
profil tonu marki (dziesięć tonów, od przyjaznego po urzędowy) i słowa nacechowane z wartościami. Działa lokalnie na
modelach HerBERT i bardsai (polski), RoBERTa i GoEmotions (angielski), słowniku plWordNet-emo oraz osadzeniach MMLW.

Najważniejsza wiedza: redakcja stylu (konkret, czasowniki, krótsze zdania) sama nie zmienia tonu; ton zmieniają pytania
retoryczne, potoczne zwroty i zwracanie się na „Ty”. Temat ciągnie ton (księgowość ma zawsze składnik urzędowy), więc
oceniaj przesunięcie względem wersji wyjściowej. Pierwsze uruchomienie trwa 5–10 sekund (ładowanie modeli).

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `copy-ton`, jak go uruchamiać, jak czytać wynik i jakie są pułapki.
Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `copy-ton`

- Czy tekst brzmi przyjaźnie, luksusowo, urzędowo czy pilnie.
- Sentyment i emocje opinii albo tekstu reklamowego.
- Porównanie tonu wariantów nagłówka.
- Które słowa niosą emocję tekstu i jakie wartości przywołuje.
- Sprawdzenie zgodności tekstu z tonem docelowym marki (`--cel`).
- Własny profil tonu marki na zdaniach z jej najlepszych tekstów.

## 2. Kiedy inny program zamiast `copy-ton`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Styl: powtórzenia, urzędowość, frazesy, strona bierna | `copy-styl` | redakcja stylu na lematach |
| Czytelność: FOG-PL, klasa Jasnopisu | `czytelnosc` | miary czytelności |
| Poprawność językowa | `copy-sprawdz`, `languagetool` | pisownia i gramatyka |
| Zgodność z prawem reklamy | `copy-claimy` | ryzykowne claimy |
| Typografia (cudzysłowy, twarde spacje) | `typografia-pl` | wykończenie |
| Wybór słowa, synonimy | `copy-slowo` | pojedyncze słowa |
| Przepisanie tekstu w innym tonie | `bielik` | model językowy (potem sprawdź `copy-ton`) |

Wybierz `copy-ton`, gdy pytanie dotyczy brzmienia i emocji tekstu, nie jego poprawności.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `copy-ton`, plik `/danaco-nexus/danaco-programs/bin/copy-ton` |
| Program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/ton.py` |
| Środowisko | `tresci/nlp-pl` (torch CPU, transformers, sentence-transformers, spaCy `pl_core_news_lg`) |
| Modele | `/danaco-nexus/danaco-programs/modele/tekst/copy-ton/` oraz `mmlw-retrieval-roberta-large` |
| Dział | dokumenty |
| Wywołanie | `copy-ton opis.txt --cel przyjazny-swobodny` |
| Sprawdzenie działania | `copy-ton --tekst "Świetna kawa, polecam!" --bez-tonu --json` |
| Serwer | tylko danaco-nexus |

Działa lokalnie, bez sieci; teksty klienta nie opuszczają serwera. Wyniki zapisuj w katalogu projektu albo w
`$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` (w tym pliki wzorców tonu) służy tylko
do odczytu. Szczegóły środowiska i opcji: `references/srodowisko-i-opcje.md`.

## 4. Szybki start

```bash
bash $SKILL_DIR/scripts/przyklady-tekstow.sh
copy-ton opis-uslugi-przyjazny.txt --cel przyjazny-swobodny
copy-ton warianty.txt --warianty
```

Pierwszy wiersz tworzy teksty próbne. Drugi sprawdza, czy wersja przyjazna trafia w ton docelowy, trzeci porównuje
ton trzech wariantów nagłówka.

## 5. Wejście i opcje

Wejście: plik UTF-8, `-` (standardowe wejście) albo `--tekst "..."`. Język jest wykrywany automatycznie.

| Opcja | Znaczenie |
|---|---|
| `--cel TON` | czy ton docelowy jest w pierwszych dwóch i ma z-wynik powyżej 0,5 (TRAFIA) |
| `--zdania` | wyniki dla pojedynczych zdań |
| `--warianty` | każdy wiersz wejścia to osobny wariant |
| `--prototypy plik.json` | własne wzorce tonu marki |
| `--bez-tonu` | bez profilu tonu (szybciej) |
| `--en` | wymusza język angielski |
| `--json` | wynik w JSON do porównań |

## 6. Cztery warstwy wyniku

| Warstwa | Treść |
|---|---|
| sentyment | bilans pozytywny minus negatywny od −1 do +1 |
| emocje | PL: radość, optymizm, złość, smutek; EN: 28 emocji GoEmotions |
| profil tonu | z-wynik podobieństwa do dziesięciu tonów (powyżej +1 wyraźnie, około 0 przeciętnie, poniżej 0 przeciwnie) |
| słowa nacechowane | słowa niosące emocję i wartości (użyteczność, dobro, prawda, wiedza, piękno, szczęście) |

Dziesięć tonów: pilny-promocyjny, urzędowy-formalny, luksusowy-elegancki, przyjazny-swobodny, ekspercki-rzeczowy,
zabawny-żartobliwy, empatyczny-troskliwy, inspirujący-motywujący, techniczny-specyfikacja, ekologiczny-naturalny.
Interpretacja warstw i modele: `references/warstwy-wyniku.md`.

## 7. Zmierzone wyniki

Warianty nagłówka (`warianty.txt`):

| Wariant | Ton główny (z) | Sentyment |
|---|---|---|
| „Tylko dziś -50% na wszystko! Kup teraz, zanim znikną.” | pilny-promocyjny +2,4 | +0,70 |
| „Odkryj ponadczasową elegancję ręcznie szytych butów.” | luksusowy-elegancki +2,6 | +0,91 |
| „Uprzejmie informujemy o zmianie regulaminu sklepu.” | urzędowy-formalny +1,9 | +0,09 |

Opis biura rachunkowego, cel „przyjazny-swobodny”:

| Wersja | Ton główny (z) | Cel |
|---|---|---|
| przed | urzędowy +1,6, empatyczny +1,2, przyjazny +0,9 | miejsce 3 z 10, NIE TRAFIA |
| po redakcji stylu | empatyczny +1,4, urzędowy +1,1, przyjazny +0,9 | miejsce 3 z 10, NIE TRAFIA |
| przyjazna | empatyczny +1,3, przyjazny +1,3, urzędowy +1,1 | miejsce 2 z 10, TRAFIA |

Wniosek: redakcja stylu nie zmieniła tonu; zmienia go dopiero przepisanie z pytaniem, potocznymi zwrotami i zwrotem na
„Ty”. Techniki i kolejność pracy: `references/zmiana-tonu-tekstu.md`.

## 8. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/przyklady-tekstow.sh` | brak | tworzy `opis-uslugi.txt`, `opis-uslugi-po.txt`, `opis-uslugi-przyjazny.txt`, `warianty.txt` |
| `scripts/raport-tonu.sh` | `TON PLIK...` | uruchamia `copy-ton --cel TON` dla każdego pliku, zapisuje `NAZWA.ton.txt` |
| `scripts/przygotuj-prototypy.py` | `ZDANIA NAZWA WYJŚCIE.json` | plik wzorców: ton marki i cztery tony kontrastowe z pliku programu |

Opis własnego tonu marki: `references/profil-tonu-marki.md`.

## 9. Przepisy

Przepisy używają modeli lokalnych; pierwsze uruchomienie w bloku trwa kilka–kilkanaście sekund, więc mają limit 600 s.
Wszystkie działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
copy-ton --tekst "Świetna kawa, polecam!" --bez-tonu --json > /dev/null && echo copy-ton-dziala
# oczekiwane: copy-ton-dziala
# limit: 600
```

### Przepis 2: wynik w JSON

```bash przepis
copy-ton --tekst "Świetna kawa, polecam!" --bez-tonu --json | python3 -c "import json,sys; json.load(sys.stdin); print('json-poprawny')"
# oczekiwane: json-poprawny
# limit: 600
```

### Przepis 3: ton trzech wariantów nagłówka

Każdy wiersz pliku to osobny wariant. Nagłówek promocyjny, elegancki i urzędowy dostają różne tony główne.

```bash przepis
bash $SKILL_DIR/scripts/przyklady-tekstow.sh > /dev/null
copy-ton warianty.txt --warianty
# oczekiwane: pilny-promocyjny
# oczekiwane: luksusowy-elegancki
# oczekiwane: formalny
# limit: 600
```

### Przepis 4: ton docelowy, wersja przed redakcją

Opis w stylu urzędowym nie trafia w ton przyjazny.

```bash przepis
bash $SKILL_DIR/scripts/przyklady-tekstow.sh > /dev/null
copy-ton opis-uslugi.txt --cel przyjazny-swobodny
# oczekiwane: NIE TRAFIA
# limit: 600
```

### Przepis 5: ton docelowy, wersja przyjazna

Po przepisaniu z pytaniem, potocznymi zwrotami i zwrotem na „Ty” cel zostaje osiągnięty.

```bash przepis
bash $SKILL_DIR/scripts/przyklady-tekstow.sh > /dev/null
copy-ton opis-uslugi-przyjazny.txt --cel przyjazny-swobodny
# oczekiwane: TRAFIA
# limit: 600
```

### Przepis 6: ton z wejścia standardowego

```bash przepis
printf 'Odkryj ponadczasową elegancję ręcznie szytych butów.\nUprzejmie informujemy o zmianie regulaminu sklepu.\n' | copy-ton - --warianty
# oczekiwane: luksusowy-elegancki
# limit: 600
```

### Przepis 7: raport tonu dla kilku wersji

Skrypt wypisuje wynik dla każdej wersji pod nagłówkiem i zapisuje go obok tekstu.

```bash przepis
bash $SKILL_DIR/scripts/przyklady-tekstow.sh > /dev/null
bash $SKILL_DIR/scripts/raport-tonu.sh przyjazny-swobodny opis-uslugi.txt opis-uslugi-przyjazny.txt
test -s opis-uslugi.ton.txt && echo wynik-zapisany
# oczekiwane: === opis-uslugi.txt (cel: przyjazny-swobodny)
# oczekiwane: === opis-uslugi-przyjazny.txt (cel: przyjazny-swobodny)
# oczekiwane: wynik-zapisany
# limit: 600
```

### Przepis 8: tekst angielski

Wynik JSON dla angielskiej opinii; wybór modeli RoBERTa i GoEmotions.

```bash przepis
copy-ton --en --tekst "Amazing coffee, highly recommend it!" --bez-tonu --json | python3 -c "import json,sys; json.load(sys.stdin); print('json-en-poprawny')"
# oczekiwane: json-en-poprawny
# limit: 600
```

### Przepis 9: własny ton marki

Skrypt tworzy plik wzorców z tonem marki i czterema tonami kontrastowymi, a `copy-ton` mierzy tekst względem niego.

```bash przepis
cat > zdania-marki.txt <<'TEKST'
Kawa, która zna Twój poranek.
Mielimy ziarna tuż przed parzeniem, więc czujesz różnicę od pierwszego łyku.
Zaparz, usiądź, zwolnij.
Dobra kawa nie potrzebuje pośpiechu.
Palimy małe partie, bo tak smakuje najlepiej.
Twój kubek, nasze ziarna, spokojny początek dnia.
TEKST
python3 $SKILL_DIR/scripts/przygotuj-prototypy.py zdania-marki.txt aroma-marka ton-marki.json
copy-ton --tekst "Zaparz kawę, która zna Twój poranek." --prototypy ton-marki.json --cel aroma-marka
# oczekiwane: zapisano ton-marki.json
# oczekiwane: aroma-marka
# limit: 600
```

### Przepis 10: za mało zdań marki

Do profilu tonu potrzeba co najmniej sześciu zdań; skrypt odmawia mniejszej liczby.

```bash przepis
printf 'Jedno zdanie.\nDrugie zdanie.\n' > mało.txt
python3 $SKILL_DIR/scripts/przygotuj-prototypy.py mało.txt aroma-marka ton.json || echo "kod-$?"
# oczekiwane: potrzeba co najmniej 6 zdań
# oczekiwane: kod-1
# limit: 600
```

### Przepis 11: pełny proces redakcji z kontrolą tonu

```bash przepis-bez-uruchomienia
# powód: łączy kilka programów (copy-styl, czytelnosc, copy-sprawdz, copy-claimy, typografia-pl) i wymaga tekstu klienta
copy-ton tekst.txt --cel przyjazny-swobodny --zdania
```

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Ton się nie zmienia po redakcji stylu | styl i ton to różne warstwy | pytania, „Ty”, potoczne zwroty (`references/zmiana-tonu-tekstu.md`) |
| „Złość” w neutralnym tekście | model emocji trenowany na tweetach | patrz na sentyment i profil tonu |
| Cel „NIE TRAFIA” mimo przyjaznego tekstu | temat ciągnie ton (księgowość) | oceń przesunięcie względem wersji wyjściowej |
| Pierwsze uruchomienie 5–10 s | ładowanie modeli | `--bez-tonu`, `--warianty` |
| Ton marki zawsze pierwszy | brak tonów kontrastowych | dołącz 3–4 tony z oryginału |
| Brak słów nacechowanych | tekst angielski albo techniczny | warstwa tylko dla PL |
| Niestabilne wyniki dla krótkich zdań | zbyt mało tekstu | dłuższe próbki, porównania względne |
| `--cel` nie rozpoznaje tonu | zła nazwa | nazwy z listy w sekcji 6 |
| Brak pamięci przy wielu uruchomieniach naraz | modele w pamięci | kolejkowo (`flock`, `nice`) |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 11. Weryfikacja wyniku

1. Tekst jest w UTF-8, język wykryto poprawnie (albo wymuszono `--en`).
2. Cel tonu sprawdzono `--cel`; w raporcie jest miejsce tonu docelowego i z-wynik.
3. Porównania wersji dotyczą tekstów podobnej długości.
4. Sentyment jest adekwatny do kategorii (promocja dodatni, komunikat formalny bliski zera).
5. Zmiana tonu nie pogorszyła stylu: po przepisaniu uruchomiono `copy-styl` i `czytelnosc`.
6. Wyniki obu wersji (przed i po) zapisano do raportu.
7. Teksty klienta pozostały na serwerze; pliki pośrednie usunięto.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy to brzmi przyjaźnie?” | `copy-ton tekst.txt --cel przyjazny-swobodny` |
| „Który nagłówek jest bardziej luksusowy?” | `copy-ton warianty.txt --warianty` |
| „Zmień ton na przyjazny” | techniki z `references/zmiana-tonu-tekstu.md`, pomiar po każdej zmianie |
| „Jakie emocje budzi opis?” | `copy-ton tekst.txt`, sekcje emocji i słów nacechowanych |
| „Sprawdź ton marki na wielu tekstach” | `raport-tonu.sh TON PLIK...` |
| „Stwórz profil tonu naszej marki” | `przygotuj-prototypy.py`, potem `--prototypy` |
| „Czy opinia klienta jest pozytywna?” | sentyment z `copy-ton --tekst "..."` |
| „Tekst po angielsku” | `copy-ton --en` |

## 13. Raport z użycia

Raport dla właściciela zawiera: wersje tekstów i polecenia, ton docelowy, miejsce tonu i z-wyniki przed i po,
sentyment i emocje, słowa nacechowane i wartości, zastosowane zabiegi przesuwające ton, wyniki kontrolne `copy-styl`
i `czytelnosc` oraz zastrzeżenia (długość próbek, wpływ tematu).

## 14. Licencje

- Modele: HerBERT sentiment (Voicelab) i bardsai twitter-emotion-pl-base (CC BY 4.0), cardiffnlp
  twitter-roberta-base-sentiment-latest (CC BY 4.0), SamLowe roberta-base-go_emotions (MIT), MMLW (sdadas,
  Apache-2.0).
- Słowosieć/plWordNet-emo: licencja plWordNet (użycie komercyjne dozwolone).
- spaCy (MIT) z modelem `pl_core_news_lg` (GPL-3.0, używany lokalnie jako narzędzie, bez rozpowszechniania).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 15. Miejsce w procesie redakcji

| Krok | Polecenie | Pytanie |
|---|---|---|
| 1 | `copy-styl` | czy styl jest żywy, konkretny, bez urzędowości i frazesów |
| 2 | `czytelnosc` | czy odbiorca zrozumie bez wysiłku |
| 3 | `copy-ton` | czy brzmi jak marka i budzi właściwe emocje |
| 4 | `copy-sprawdz` lub `languagetool` | czy jest poprawny językowo |
| 5 | `copy-claimy` | czy jest zgodny z prawem reklamy |
| 6 | `typografia-pl` | czy wygląda profesjonalnie |

`copy-ton` to trzeci krok: ton ocenia się po tym, jak styl i czytelność są poprawne. Typografię robi się na końcu,
po wszystkich zmianach treści.

## 16. Scenariusze krok po kroku

### 16.1. Ton opisu usługi

1. `bash $SKILL_DIR/scripts/przyklady-tekstow.sh` (albo własny tekst).
2. `copy-ton opis-uslugi.txt --cel przyjazny-swobodny`: zapisz miejsce tonu i z-wynik.
3. Przepisz z pytaniem, potocznymi zwrotami, zwrotem na „Ty” i krótkimi zdaniami.
4. Powtórz pomiar; porównaj z poprzednim.
5. Uruchom `copy-styl` i `czytelnosc`, żeby sprawdzić, czy zmiana tonu nie pogorszyła stylu.
6. Zapisz obie wersje i wyniki w raporcie.

### 16.2. Wybór nagłówka

1. Zapisz warianty nagłówka, jeden w wierszu.
2. `copy-ton warianty.txt --warianty`.
3. Wybierz wariant, którego ton główny zgadza się z marką; sprawdź sentyment.
4. Nagłówek marki premium nie powinien mieć tonu pilnego-promocyjnego.

### 16.3. Własny profil marki

1. Zbierz 6–10 zdań z najlepszych tekstów marki (różne tematy), jedno w wierszu.
2. `python3 $SKILL_DIR/scripts/przygotuj-prototypy.py zdania.txt nazwa-marki ton-marki.json`.
3. `copy-ton nowy.txt --prototypy ton-marki.json --cel nazwa-marki`.
4. Jeśli wyniki są niestabilne, dodaj zdania i tony kontrastowe.

### 16.4. Emocje i wartości opisu

1. `copy-ton opis.txt`: sekcje emocji i słów nacechowanych.
2. Porównaj wartości (użyteczność, dobro, piękno, szczęście) z kategorią produktu.
3. Brak słów nacechowanych oznacza tekst emocjonalnie płaski; dla strony docelowej dodaj konkret emocjonalny.

## 17. Zasady redakcji tekstu sprzedażowego (ściąga)

1. Jedna myśl w zdaniu, średnio 10–15 słów.
2. Czasownik zamiast rzeczownika (dokonać zakupu → kupić).
3. Konkret zamiast przymiotnika (wysoka jakość → stal nierdzewna; szybko → w 24 h).
4. „Ty” zamiast „my”: korzyść klienta w każdym akapicie.
5. Strona czynna.
6. Bez asekuracji („staramy się” → „robimy”).
7. Bez frazesów: zastąp je faktem, liczbą, przykładem.
8. Słowa znane odbiorcy.
9. Akapity do 60 słów, śródtytuły co 150–300 słów.
10. Ton zgodny z marką, emocje adekwatne do kategorii.
11. Jeden wykrzyknik (w wezwaniu do działania) albo żaden.
12. Typografia polska na końcu.

## 18. Pytania i odpowiedzi

**Czy `copy-ton` poprawia tekst?** Nie, tylko ocenia ton. Poprawki robi redaktor, a styl sprawdza `copy-styl`.

**Dlaczego ton się nie zmienił po redakcji stylu?** Styl i ton to różne warstwy; ton zmieniają pytania, „Ty” i potoczne
zwroty.

**Czy wynik zależy od długości tekstu?** Tak; bardzo krótkie teksty dają niestabilne wyniki.

**Czy mogę ocenić tekst po angielsku?** Tak, `--en`; warstwa słów nacechowanych działa tylko dla polskiego.

**Co znaczy TRAFIA?** Ton docelowy jest w pierwszych dwóch i ma z-wynik powyżej 0,5.

**Czy modele wysyłają tekst do internetu?** Nie, wszystko działa lokalnie.

**Jak porównać dwie wersje liczbami?** `--json` dla obu i porównanie pól, albo `raport-tonu.sh` z tym samym celem.

**Dlaczego uruchomienie zostało zabite?** Prawdopodobnie zabrakło pamięci przy równoległym ładowaniu modeli;
uruchom ponownie, kolejkowo.

**Ile zdań potrzeba do własnego tonu marki?** Od sześciu do dziesięciu, z różnych tekstów; skrypt odmawia mniejszej
liczby.

**Czy mogę dodać własny ton obok dziesięciu?** Tak, w pliku wzorców przekazanym przez `--prototypy`, razem z tonami
kontrastowymi.

## 19. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| teksty klienta i wyniki | katalog projektu albo `$TMPDIR` |
| własne wzorce tonu | katalog projektu (`ton-marki.json`) |
| pliki wzorców i modele programu | tylko odczyt |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 20. Ryzyka

- Wyniki modeli to szacunki; nie zastępują oceny redaktora.
- Teksty klienta są poufne; nie wklejaj ich do usług zewnętrznych.
- Ton zmieniony bez kontroli stylu może wprowadzić błędy i claimy bez dowodu.
- Dopasowywanie tekstu wyłącznie do miary prowadzi do tekstów sztucznych; sprawdzaj wynik czytaniem.
- Pierwsze uruchomienie ładuje kilka modeli do pamięci; kilka równoległych uruchomień na współdzielonym serwerze może
  skończyć się zabiciem procesu przez brak pamięci. Uruchamiaj kolejno albo kolejkowo (`flock`, `nice -n 19`).
- Własny plik wzorców bez tonów kontrastowych zawyża z-wynik tonu marki; zawsze dołączaj tony z oryginału.
- Wynik dla tekstu z samymi liczbami, cenami i symbolami jest mało wiarygodny: modele oceniają zdania, nie dane.
- Przepisanie tekstu modelem językowym (`bielik`) wymaga ponownego pomiaru tonu, bo model może zmienić ton.

## 21. Czego nie robić

- Nie traktuj wyniku jako dowodu skuteczności sprzedażowej; opisuje brzmienie tekstu.
- Nie oceniaj tonu na jednym krótkim zdaniu.
- Nie porównuj bezwzględnych z-wyników między tematami; porównuj wersje tego samego tekstu.
- Nie wysyłaj tekstów klienta poza serwer.
- Nie modyfikuj plików wzorców programu; własne wzorce zapisuj w projekcie.
- Nie zostawiaj plików `NAZWA.ton.txt` w katalogu klienta po pracy.

## 22. Lista kontrolna przed oddaniem wyniku

1. Ton docelowy ustalony z briefu marki.
2. Pomiar przed i po zmianach zapisany.
3. Cel osiągnięty (TRAFIA) albo opisane powody, dla których nie jest osiągalny.
4. Styl i czytelność po zmianie sprawdzone.
5. Własne wzorce tonu (jeśli użyte) zawierają ton marki i tony kontrastowe.
6. Pliki pośrednie usunięte przez `rm`.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/warstwy-wyniku.md](references/warstwy-wyniku.md) | gdy czytasz wynik i chcesz znać znaczenie sentymentu, emocji, tonu i słów nacechowanych |
| [references/profil-tonu-marki.md](references/profil-tonu-marki.md) | gdy porównujesz tony, używasz `--cel` albo budujesz własny profil marki |
| [references/zmiana-tonu-tekstu.md](references/zmiana-tonu-tekstu.md) | gdy ton nie zgadza się z marką i trzeba go przesunąć |
| [references/srodowisko-i-opcje.md](references/srodowisko-i-opcje.md) | gdy uruchamiasz po raz pierwszy, potrzebujesz JSON albo opcji i miejsca w procesie redakcji |
| [scripts/przyklady-tekstow.sh](scripts/przyklady-tekstow.sh) | gdy potrzebujesz tekstów próbnych |
| [scripts/raport-tonu.sh](scripts/raport-tonu.sh) | gdy porównujesz ton kilku wersji tekstu |
| [scripts/przygotuj-prototypy.py](scripts/przygotuj-prototypy.py) | gdy tworzysz plik wzorców z tonem marki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ton` · danaco-id-0386 · plik `SKILL.md`
