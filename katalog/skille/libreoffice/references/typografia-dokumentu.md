---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/typografia-dokumentu.md
temat: "Typografia dokumentu po polsku: kroje i ich zamienniki, skala rozmiarów, interlinia, długość wiersza, twarde spacje, cudzysłowy, myślniki, liczby, dzielenie wyrazów"
---

# Typografia dokumentu

Kiedy czytać ten plik: przy wyborze kroju i rozmiarów, przy każdym dokumencie z tekstem ciągłym i przy poprawianiu
cudzego pliku, w którym „coś jest nie tak z tekstem”, choć nie wiadomo co.

Typografia to rzemiosło szczegółu: czytelnik nie zauważa dobrej, zauważa złą. Poniższe reguły mają progi,
które da się sprawdzić.

## 1. Krój: dwa wybory, zależne od odbiorcy

| Plik | Dozwolone kroje | Dlaczego |
|---|---|---|
| edytowalny (DOCX, XLSX, PPTX) wysyłany komuś | Calibri, Cambria, Arial, Times New Roman, Courier New | tylko te mają na tym serwerze zamienniki o tych samych wymiarach liter (Carlito, Caladea, Arimo lub Liberation, Tinos lub Liberation, Cousine): łamanie wierszy i liczba stron zgadzają się z tym, co zobaczy odbiorca |
| PDF (wynik końcowy) | dowolny zainstalowany: Inter, IBM Plex Sans i Serif, Figtree, Manrope, Public Sans, Open Sans, Roboto, Lora, Literata, Newsreader, Playfair Display, Fira, Noto | PDF osadza kroje; pliku źródłowego nikt nie edytuje |

Krój spoza listy w pliku edytowalnym (Aptos, Segoe UI, Georgia, Verdana, Tahoma, Garamond) renderuje się tu jako
Noto Serif albo Noto Sans i zmienia układ (zmierzone: 6 stron zamiast 7). Zasada marki Nexus dla dokumentów
edytowalnych: krój zastępczy dobiera się wyłącznie z ustalonego stosu, nie z gustu.

Dobór: jedna rodzina bezszeryfowa na nagłówki i tabele, jedna szeryfowa na tekst ciągły (wzorzec: Calibri
i Cambria), albo jedna rodzina na wszystko. Trzy rodziny to błąd. Wagi: regularna, pogrubiona; kursywa tylko
dla tytułów dzieł i obcych słów.

Sprawdź zainstalowane kroje: `fc-list : family | sort -u`. Zamiennik: `fc-match "Calibri"`.

## 2. Skala rozmiarów i interlinia

| Element | Rozmiar (tekst 11 pt) | Interlinia | Odstęp przed / po |
|---|---|---|---|
| tytuł dokumentu | 30 pt (×2,7) | 1,0 | 0 / 6 pt |
| nagłówek 1 | 17 pt (×1,55) | 1,05 | 22 / 8 pt |
| nagłówek 2 | 13,5 pt (×1,25) | 1,05 | 16 / 5 pt |
| nagłówek 3 | 11,5 pt (×1,05), kolor akcentu | 1,05 | 12 / 3 pt |
| tekst | 11 pt | 1,3 | 0 / 6 pt |
| podpis tabeli, rysunku | 9 pt | 1,1 | 10 / 4 pt |
| tabela | 9,5 pt | 1,1 | 0 / 0 |
| stopka | 8,5 pt | 1,0 | 0 / 0 |

Zasady skali:

- Rozmiary rosną w stałym stosunku (1,25 do 1,33), nie według uznania. Nagłówek 2 jest wyraźnie większy od
  tekstu (≥ 1,2×), inaczej hierarchia znika.
- Odstęp przed nagłówkiem jest 2–4 razy większy niż po nim: nagłówek „przylega” do swojej treści, a nie do tekstu nad nim.
- Odstęp między akapitami 0,5–0,6 rozmiaru tekstu (6 pt przy 11 pt). Wcięcie pierwszego wiersza albo odstęp,
  nigdy oba naraz.
- Interlinia tekstu 1,25–1,45. Mniej: gęsto i męcząco; więcej niż 1,6: tekst się rozpada.
- Rozmiar tekstu 10–12 pt. Poniżej 9,5 pt dokument jest do drukowania z lupą.

## 3. Długość wiersza i wyrównanie

- Docelowo 45–90 znaków w wierszu; powyżej 100 oko gubi początek następnej linii. `kontrola-wizualna.py`
  mierzy typową długość i zgłasza `dlugi-wiersz`. Poprawka: większe marginesy boczne (27 mm zamiast 20), większy
  krój albo dwie kolumny.
- Tekst ciągły wyrównuj do lewej. Justowanie (do obu marginesów) tylko w umowach i drukach formalnych i tylko
  z włączonym dzieleniem wyrazów; bez niego w wąskiej kolumnie powstają dziury w wierszach.
- Dzielenie wyrazów po polsku w DOCX: element `w:autoHyphenation` w `settings.xml` (wzorzec umowy ma go
  włączone; LibreOffice używa słownika `hyph_pl_PL` i dzieli „przed-siębiorców”). Włączaj tylko przy justowaniu.
  Dzieli też nazwy własne („Wi-śniewskiego”), więc akapity ze stronami umowy i adresami mają w stylu
  `w:suppressAutoHyphens` (zmierzone: po tej zmianie żadne nazwisko nie jest dzielone, ustępy nadal tak).
- Nagłówek nie kończy się kropką, nie jest pisany wersalikami w całości (wersaliki czyta się wolniej), nie jest
  zdaniem dłuższym niż dwa wiersze.
- Wdowy i sieroty: akapit nie zostawia jednego wiersza na końcu ani początku strony (sterowanie wdowami włączone
  w stylu), nagłówek zawsze „razem z następnym”. Nie używaj ręcznych podziałów stron; rozdział zaczynający się od
  nowej strony to właściwość stylu nagłówka (`page_break_before`).

## 4. Twarde spacje: co jest nierozdzielne

Jednoliterowy spójnik lub przyimek (a, i, o, u, w, z) na końcu wiersza to najczęstszy błąd polskich dokumentów.
Zwykła spacja pozwala złamać wiersz po nim; twarda (U+00A0) nie.

| Wstaw twardą spację | Przykład |
|---|---|
| po a, i, o, u, w, z | „w domu”, „i Marek” |
| po skrótach: ul., al., nr, tel., godz., np., ok., art., ust., pkt, s., str. | „ul. Długa”, „art. 5” |
| między liczbą a jednostką lub walutą | „12 400,00 zł”, „5 kg”, „48,2 mln zł” |
| w grupach cyfr liczby (tysiące) | „1 234 567” |
| przed „r.” po roku, w datach | „12 października 2026 r.” |
| w „sp. z o.o.”, „S.A.” | „Przykładowa sp. z o.o.” |
| po „§” | „§ 3” |
| przed myślnikiem (półpauzą) | „Raport – wersja 2” |

Nie wstawiaj twardych spacji w identyfikatorach: numery KRS, REGON, rachunków, kody pocztowe, adresy WWW i e-mail
zostają bez zmian. `typografia-pl` grupuje każdy ciąg od pięciu cyfr, więc zmierzono „0000123456” zamienione na
„0 000 123 456”. `typografia-dokumentu.py` chroni ciągi od ośmiu cyfr bez spacji (identyfikatory), a kwoty i liczby
zapisane z odstępami („186 400”) łączy twardą spacją; `--bez-tysiecy` wyłącza grupowanie całkiem.

## 5. Cudzysłowy, myślniki, znaki

| Znak | Reguła | Złe | Dobre |
|---|---|---|---|
| cudzysłów | polski „ ” (otwierający na dole), zagnieżdżony » « | "umowa" | „umowa” |
| myślnik | półpauza ze spacjami | Raport - wersja | Raport – wersja |
| zakres | półpauza bez spacji | 10-20, 9:00-17:00 | 10–20, 9:00–17:00 |
| dywiz | tylko w złożeniach i przy dzieleniu | – w „biało-czerwony” | biało-czerwony |
| wielokropek | jeden znak … | ... | … |
| mnożenie | × | 5x3 cm | 5 × 3 cm |
| minus | − (U+2212) w obliczeniach | -50 | −50 |
| procent | bez spacji, jednakowo w całym dokumencie (typografia-pl tego nie poprawia) | 12 % | 12% |
| apostrof | ’ | McDonald's | McDonald’s |

## 6. Liczby, daty, waluty

- Separator dziesiętny: przecinek („48,2”). Tysiące oddzielaj spacją nierozdzielającą („1 234,50”), nie kropką
  i nie przecinkiem. Zapis „1,234.50” to znak, że generator użył angielskich ustawień.
- Waluta po liczbie: „12 400,00 zł”, nie „zł 12 400,00”. Jedna liczba miejsc po przecinku w kolumnie.
- Data w tekście: „12 października 2026 r.”; w tabelach RRRR-MM-DD (sortuje się).
- Numery telefonów: „42 555 01 20”, z prefiksem „+48 42 555 01 20”, grupy rozdzielone twardą spacją.
- Pisownia i gramatyka to osobne narzędzia (`languagetool`, `hunspell`); typografia ich nie zastępuje.

## 7. Narzędzia

| Narzędzie | Zastosowanie |
|---|---|
| `scripts/typografia-dokumentu.py PLIK --sprawdz` | liczba akapitów do poprawy i przykłady; kod 1, gdy są uwagi |
| `scripts/typografia-dokumentu.py WE WY` | poprawia DOCX i PPTX w przebiegach, formatowanie zostaje |
| `typografia-pl` | silnik reguł dla zwykłego tekstu (używany przez skrypt); `--pokaz` zamienia twarde spacje na ° |
| `scripts/kontrola-struktury.py` | zlicza proste cudzysłowy, „ - ” i podwójne spacje |

Typografię stosuj na samym końcu zmian treści: każda późniejsza edycja może wprowadzić proste cudzysłowy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/typografia-dokumentu.md`
