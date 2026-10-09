---
skill: segments
danaco-id: danaco-id-0452
program: segments
plik: references/zakres-i-srodowisko.md
temat: "Zakres polecenia segments, pochodzenie ze środowiska głosu, podpolecenia tokenize i profile, wybór narzędzia do analizy polskiego tekstu"
---

# Zakres polecenia segments i jego środowisko

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz między `segments`, `python-nlp-pl` i `python-tekst-pl`, pytasz o pochodzenie
polecenia, o jego trwałość na serwerze albo o podpolecenia i sposób przekazywania tekstu.

## Spis treści

1. Co robi segments
2. Podpolecenia
3. Przekazywanie tekstu
4. Pochodzenie polecenia
5. Trwałość
6. Dobór narzędzia
7. Powiązanie z phonemize
8. Typowe błędy

## 1. Co robi segments

Polecenie `segments` (wersja 2.4) dzieli tekst na grafemy Unicode i według profilu ortograficznego zamienia je na
inne symbole, na przykład IPA. Służy do lingwistyki i własnych reguł wymowy. Nie analizuje gramatyki, nie lematyzuje
i nie odmienia wyrazów.

## 2. Podpolecenia

| Podpolecenie | Znaczenie |
|---|---|
| `tokenize` | dzieli tekst na jednostki, opcjonalnie według profilu |
| `profile` | podpolecenie istniejące w poleceniu; jego działanie nie jest opisane w źródłach tej paczki |

Dla pewności używaj `tokenize`. Przed użyciem `profile` sprawdź pomoc programu w katalogu programów.

## 3. Przekazywanie tekstu

Tekst można przekazać jako argument (`segments tokenize 'abc'`) albo przez standardowe wejście
(`echo 'szczaw' | segments tokenize`). Opcje `--profile` i `--mapping` stoją przed podpoleceniem.

## 4. Pochodzenie polecenia

Polecenie przyszło jako zależność innego środowiska: skrypt pakietu `segments`, zależność `phonemizer` w środowisku
`/danaco-nexus/danaco-programs/dzwiek/glos` (Kokoro). Nie jest osobno instalowanym programem katalogu. Należy do środowiska
głosu, więc nie instaluj w nim pakietów i nie przebudowuj go z powodu `segments`.

## 5. Trwałość

Przebudowa środowiska głosu może zmienić albo usunąć polecenie `segments`. Jeśli skrypty zależą od niego długo,
sprawdź jego obecność testem `segments tokenize 'abc'` przed użyciem i opisz zależność w dokumentacji projektu.

## 6. Dobór narzędzia

| Zadanie | Narzędzie |
|---|---|
| podział na grafemy i dwuznaki, reguły wymowy | `segments` |
| lematy, części mowy, encje, składnia polskiego tekstu | `python-nlp-pl` |
| odmiana przez przypadki, synonimy | `python-tekst-pl` |
| trening własnego modelu NLP | `spacy` |

## 7. Powiązanie z phonemize

Silnik `segments` jest jednym z backendów programu `phonemize`. Gdy potrzebujesz pełnej zamiany tekstu na zapis
fonetyczny z gotowymi regułami języka, sprawdź `phonemize`; `segments` wybierz, gdy masz własny profil grafem.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie zniknęło po przebudowie środowiska | to zależność środowiska głosu | sprawdź środowisko głosu |
| użyto `segments` do lematów | złe narzędzie | `python-nlp-pl` |
| zmiana środowiska głosu | instalacja pakietu w środowisku | nie instaluj, użyj osobnego środowiska |
| opcje po podpoleceniu | błędna kolejność | `--profile`, `--mapping` przed `tokenize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `segments` · danaco-id-0452 · plik `references/zakres-i-srodowisko.md`
