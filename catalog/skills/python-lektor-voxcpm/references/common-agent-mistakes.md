---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/common-agent-mistakes.md
temat: "Błędy typowe agenta przy syntezie lektora: czego model zwykle nie robi i jak to naprawić"
---

# Błędy typowe agenta przy syntezie lektora

## Kiedy czytać ten plik

Czytaj przed pierwszą syntezą zlecenia i przed oddaniem pliku. Każdy wiersz to błąd, który agent popełnia bez tej
paczki, z naprawą.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | Synteza od razu całego tekstu pierwszym pomysłem na głos | pierwsze losowanie jest poprawne i anonimowe; poprawka całości kosztuje najwięcej | karta głosu, trzy kierunki, krótkie warianty, dopiero potem całość |
| 2 | Opis głosu z przymiotników bez treści („profesjonalny, przyjemny”) | model nie ma z czego zbudować cechy; wynik to głos domyślny | płeć, wiek, barwa, tempo, emocja i jedno porównanie; okoliczność zamiast etykiety („mówi półgłosem, po długim dniu”) |
| 3 | Cyfry, `%`, `zł`, skróty z kropką w tekście | cyfry czytane niepewnie (zmierzono „1936”, „1034”, „1024” dla jednego zdania), `normalize=True` wypowiada po angielsku | `przygotuj_tekst.py`, przegląd listy zamian |
| 4 | Nazwa firmy lub nazwisko w oryginalnej pisowni | polska wymowa obcego zapisu | zapis fonetyczny i sprawdzenie transkrypcją (`wymowa.tsv`) |
| 5 | Brak ziarna albo ziarno tylko przed pierwszym zdaniem | to samo zdanie ma za każdym razem inną długość i barwę (7,2 / 9,4 / 8,2 s); głos dryfuje w długim tekście | ziarno przed każdym zdaniem (robi to `lektor_voxcpm.py`), zapisane w mapie segmentów |
| 6 | Opis głosu tylko przy pierwszym zdaniu | barwa dryfuje po kolejnych | opis na początku każdego zdania |
| 7 | Wybór wariantu „na słuch” z jednego pliku | nie wiadomo, czy to cecha koncepcji, czy szczęśliwe ziarno | seria ziaren na kierunek, miary w tabeli, wybór z liczbami w karcie |
| 8 | Ocena samą miarą jakości mowy (CE, PQ) | miara nie wykrywa złego słowa ani przekręconej nazwy | najpierw WER, CER, znaki_pl z transkrypcji, potem CE i PQ do rozstrzygnięcia między równymi |
| 9 | Zaufanie do WER 0% | ASR poprawia błąd kontekstem; wynik zdrowy statystycznie, a słowo wadliwe | odsłuch początku, łączeń i słów z karty „polskie_znaki_krytyczne” |
| 10 | Poprawka błędnego zdania przez ponowną syntezę całego tekstu | koszt rzędu godzin i zmiana wszystkich zdań | `--napraw 3,5:11` zmienia tylko wskazane segmenty |
| 11 | Ziarno zmieniane, gdy błąd leży w tekście | ten sam błąd we wszystkich ziarnach | zmień zapis (fonetyka, skrócenie zdania, rozdzielenie na przecinku) |
| 12 | Klon z próbki bez transkrypcji dla „najwyższej wierności” albo z niedokładną transkrypcją | wynik powtarza fragment próbki lub traci wierność | transkrypcja dosłowna, sprawdzona na słuch; tryb z `--transkrypt` dopiero wtedy |
| 13 | Próbka z szumem lub pogłosem | klon odtwarza szum | odszumienie (`deep-filter`) przed klonem |
| 14 | Normalizacja szczytowa (`sox norm`) jako „głośność” | `norm` ustala szczyt, nie głośność odbioru | `dostawa_mowy.sh` do −16 lub −23 LUFS z sufitem true peak |
| 15 | Eksport MP3 bez kontroli szczytu po kodowaniu | kodek podnosi true peak ponad sufit | kontrola raportem po eksporcie (robi to `dostawa_mowy.sh`) |
| 16 | Uruchomienie dwóch procesów syntezy naraz | ok. 11 GB pamięci każdy; wyczerpanie pamięci | jeden proces, seria przez `seria_glosow.py` |
| 17 | Czekanie na synteza na pierwszym planie | blokada pracy nad tekstem i kartą | zadanie w tle, praca nad następnym etapem |
| 18 | Pliki robocze w katalogu projektu | śmietnik w wynikach | `$TMPDIR`, w projekcie tylko wynik, karta i mapa segmentów |

## Przykłady złe, dobre

**Opis głosu**

- Źle: `(Profesjonalny głos lektora)` — etykieta, brak cech.
- Dobrze: `(Spokojny głos męski w średnim wieku, ciepły, niski, wolne tempo, lekko rozbawiony, jak sąsiad przy płocie)` —
  płeć, wiek, barwa, tempo, emocja, okoliczność.

**Tekst**

- Źle: `Spotkanie 10.10.2026 o 14:30, ul. Lipowa 5, tel. 600 123 456.`
- Dobrze (z `przygotuj_tekst.py`, po ręcznej poprawie odmiany): `Spotkanie dziesiątego października dwa tysiące
  dwudziestego szóstego roku o czternastej trzydzieści, na ulicy Lipowej pięć, telefon sześć zero zero, jeden dwa trzy,
  cztery pięć sześć.`

**Poprawka**

- Źle: ponowna synteza 40 zdań, bo zdanie 17 przekręciło nazwę.
- Dobrze: zapis fonetyczny nazwy w tekście i `lektor_voxcpm.py … --napraw 17`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/common-agent-mistakes.md`
