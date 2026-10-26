---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/przygotowanie-tekstu.md
temat: "Przygotowanie tekstu pod mowę: liczby, daty, skróty, nazwy obce, akcenty i interpunkcja sterująca pauzami"
---

# Przygotowanie tekstu pod mowę

## Kiedy czytać ten plik

Czytaj przed każdą syntezą. Model nie zna Twojego tekstu: czyta znaki, a wymowę wnioskuje. Wszystko, co daje się
zapisać tak, jak ma zabrzmieć, zapisz tak, zamiast liczyć, że model zgadnie.

## Zasada

Tekst do syntezy nie jest tekstem do druku. Ma w nim stać dokładnie to, co lektor ma powiedzieć, wraz z odmianą:
„w dwa tysiące dwudziestym szóstym roku”, nie „w 2026 roku”. Zmierzono, że to wprost zmienia wynik: zdanie z cyframi
(„W 2026 roku … 1234 faktury … 56,78 zł”) dało w trzech przebiegach „1936”, „1034”, „1024” i „56,68”, a to samo zdanie
słownie przeszło bezbłędnie. Opcja `normalize=True` zamienia polskie liczby na angielskie i jej nie używasz.

## Skrypt `scripts/przygotuj_tekst.py`

```bash
python3 "$SKILL_DIR/scripts/przygotuj_tekst.py" tekst.txt -o tekst-gotowy.txt 2> zamiany.tsv
```

Skrypt zamienia, w tej kolejności: nazwy obce i skróty z tabel `assets/wymowa.tsv` i `assets/skroty.tsv`, daty
(`10.10.2026`, `dnia 10.10`, `10 października`), godziny (`14:30`, `o 14:30` w miejscowniku), kwoty (`39,90 zł`
z poprawną formą złotych i groszy), skale (`5 mln zł`), jednostki i procenty (`2,5 kg`, `56,78%`), lata (`w 2026 roku`,
`od 1999 r.`), numery telefonu i kody pocztowe (cyframi po trzy), ułamki i liczby całkowite. Każdą zamianę wypisuje
na stderr (typ, przed, po); **czytasz tę listę**, bo przypadek zgaduje z przyimka, a skrypt nie zna zdania.
Cyfry lub symbole, których nie zamienił, zostają i dają kod 1.

| Zapis | Wynik skryptu | Co sprawdzasz ręcznie |
|---|---|---|
| `w 2026 roku` | w dwa tysiące dwudziestym szóstym roku | rok po „od”, „do”, „z” dostaje dopełniacz, po nazwie miesiąca też |
| `10.10.2026` | dziesiątego października dwa tysiące dwudziestego szóstego roku | dopełniacz pasuje do „dnia”, „w dniu”; przy „do 10.10.” też |
| `o godz. 14:30` | o godzinie czternastej trzydzieści | po „godz.” bez „o” mianownik: „godzina czternasta trzydzieści” |
| `39,90 zł` | trzydzieści dziewięć złotych dziewięćdziesiąt groszy | „około 39,90 zł” wymaga dopełniacza: popraw ręcznie |
| `56,78%` | pięćdziesiąt sześć i siedemdziesiąt osiem setnych procent | czy czytelnik woli „prawie pięćdziesiąt siedem procent” |
| `600 123 456` | sześć zero zero, jeden dwa trzy, cztery pięć sześć | przecinki to pauzy między grupami |
| `ul. Lipowa` | ulicy Lipowa | „na ulicy Lipowej” wymaga ręcznej odmiany nazwy |

Przypadki, których skrypt nie odmieni: liczebniki po przyimkach rządzących dopełniaczem lub celownikiem
(„około trzech kilogramów”, „dzięki dwóm osobom”), liczby rzymskie („XXI wiek”), numeracja punktów („pkt 3”),
liczby z jednostką złożoną („km/h”). Zapisz je słownie w tekście źródłowym.

## Nazwy obce, akcenty i skróty literowe

Nazwę w obcej pisowni model może przeczytać po polsku albo po swojemu; nie ma narzędzia, które to sprawdzi bez słuchu
(Piper czyta „Danaco” jako „danatso”). Zapis fonetyczny odbiera modelowi wybór. Metoda:

1. Wypisz z tekstu wszystkie nazwy obce, marki, nazwiska i słowa z diakrytykami innymi niż polskie (ü, é, ç).
2. Dla każdej napisz zapis fonetyczny polskimi literami: Danaco → „Danako”, Nexus → „Neksus”, Müller → „Miuler”.
   Odmianę zachowuje końcówka („Nexusa” → „Neksusa”): `przygotuj_tekst.py` dokleja końcówkę po zamienionym rdzeniu.
3. Skróty literowe rozdziel na litery nazwane po polsku („pe de ef”, „u es be”) albo zamień na słowo („imejl”).
4. Nazwy nie sprawdzisz transkrypcją (poniżej), więc zapisz w karcie głosu listę nazw i daj ją do odsłuchu człowiekowi;
   gdy nazwa wraca źle, zapisz ją inaczej (inny podział sylab) albo zmień ziarno zdania (`--napraw`).
5. Zapisy zatwierdzone odsłuchem dopisz do `assets/wymowa.tsv` projektu. Wpisy w tabeli paczki mają oznaczenie „regula”:
   to zapis według reguł polskiej wymowy, nie sprawdzony słuchem na tym modelu.

Zmierzone (zdanie z nazwami „Nexus”, „Danaco”, „Müller”, ten sam opis i ziarno, `pomiary.md`): pisownia oryginalna i zapis
fonetyczny dały to samo rozpoznanie i WER 0%, bo model rozpoznawania poprawia obcą wymowę z kontekstu. **Transkrypcja nie
dowodzi więc wymowy nazwy.** Zapis fonetyczny stosuj jako zabezpieczenie dla nazw, które polska zasada czytania
zniekształci, i każdą nazwę marki daj do odsłuchu człowiekowi.

## Interpunkcja, długość zdania i pauzy

- Zmierzone: przecinek daje krótką przerwę (najdłuższa pauza wewnątrz zdania z dwoma przecinkami 0,02–0,18 s; w zdaniu
  z nazwami obcymi 0,38 s). Przerwy dłuższej niż ok. 0,4 s nie zrobisz interpunkcją: robi ją przerwa między zdaniami
  w `lektor_voxcpm.py` (`--pauza`, na końcu akapitu 2,5 razy dłuższa) i akapit (pusta linia w pliku wejściowym).
- Nawias na początku tekstu to opis głosu; nawiasów w środku zdania nie używaj (nie sprawdzano, jak model je czyta).
- Zdania zmierzone miały 60–85 znaków i wyszły poprawnie. Dłuższych paczka nie mierzyła; skrypt dzieli zdania powyżej
  `--max-znakow` (240) na przecinku, średniku lub myślniku jako zabezpieczenie, a Ty pisz zdania 8–22 słów. Rytm
  budujesz długością zdań i akapitami, nie dopiskami.
- Pytanie i wykrzyknik zmieniają intonację, więc nie używaj ich dla pauzy.
- Całe słowa wielkimi literami i cudzysłowy pisz tylko tam, gdzie wymaga tego treść; ich wpływu na czytanie nie mierzono.

## Lista kontrolna przed syntezą

- [ ] Brak cyfr, symboli (`%`, `€`, `°`), skrótów z kropką i znaków specjalnych; `przygotuj_tekst.py` zakończył się kodem 0.
- [ ] Lista zamian przejrzana, przypadki (odmiana) poprawione.
- [ ] Nazwy obce i skróty literowe zapisane fonetycznie, słowa z polskimi znakami wypisane w karcie głosu do kontroli.
- [ ] Zdania do ok. 150 znaków, akapity tam, gdzie ma być oddech.
- [ ] Wzorzec do porównania (kolumna `wzorzec` w `warianty.tsv`) ma liczby zapisane tak, jak zapisze je transkrypcja,
      albo tekst słowny przyjęty za wzorzec i świadomie policzony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/przygotowanie-tekstu.md`
