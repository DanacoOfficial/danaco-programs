---
name: oleid
description: "Pokazuje tabelę wskaźników ryzyka pliku Office lub RTF: format i kontener, szyfrowanie, makra VBA i XLM, relacje zewnętrzne, ObjectPool, Flash, z oceną ryzyka (none, info, low, medium, high), bez otwierania pliku w Office. Program oleid z pakietu oletools 0.60.2; to pierwszy krok przed olevba, oleobj i rtfobj. OBOWIĄZKOWO użyj, gdy zlecenie brzmi: oceń ryzyko załącznika Office przed otwarciem, czy plik ma makra, szyfrowanie albo odnośniki zewnętrzne, pierwszy przegląd podejrzanego dokumentu Word, Excel lub PowerPoint, sprawdź załącznik od klienta. Nie wyciąga treści makr ani obiektów: do tego olevba i oleobj; nie rozpoznaje pliku, który nie jest dokumentem Office, więc najpierw sprawdź typ poleceniem file."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program oleid (oletools): BSD-2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie oleid; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0077
  program: oleid
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# oleid: szybka tabela wskaźników ryzyka pliku Office

Polecenie `oleid` analizuje plik Office (`.doc`, `.xls`, `.ppt`, `.docm`, `.xlsm`, `.pptm`) albo RTF
i wypisuje tabelę wskaźników ryzyka: jakiego jest formatu, czy jest zaszyfrowany, czy zawiera
makra VBA i XLM, relacje zewnętrzne, obiekty w ObjectPool i Flash. Każdy wskaźnik ma ocenę ryzyka.
Program jest częścią pakietu `oletools` (Philippe Lagadec) i niczego nie uruchamia: plik jest tylko
czytany, więc nie ma ryzyka wykonania makra.

`oleid` to pierwszy krok kontroli załącznika. Daje szybką, jednoznaczną odpowiedź na pytanie „czy
w ogóle jest tu coś do zbadania”, a szczegóły wyciągają kolejne narzędzia rodziny: `olevba`,
`oleobj`, `rtfobj`, `mraptor` i `msodde`.

Ten plik jest rdzeniem paczki. Odczyt tabeli wskaźników, katalog fałszywych wskazań i proces
kontroli załącznika leżą w plikach z sekcji „Pliki paczki”.

## 1. Kiedy oleid, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szybki przegląd: czy plik ma makra, szyfrowanie, odnośniki zewnętrzne | `oleid` |
| wyciągnięcie i analiza kodu makra VBA | `olevba` |
| szybka ocena, czy makra są złośliwe | `mraptor` |
| łącza DDE i DDEAUTO bez makr | `msodde` |
| osadzone obiekty OLE w dokumentach OLE2 i OOXML | `oleobj` |
| obiekty OLE w plikach RTF | `rtfobj` |
| typ pliku, gdy nie wiadomo, czy to dokument Office | `file` |

`oleid` to szybki przegląd. Wykryte ryzyko analizuj dalej `olevba`, `oleobj` i `msodde`.

## 2. Uruchamianie na serwerze

`oleid` to skrypt powłoki `/danaco-nexus/danaco-programs/bin/oleid` o treści:

```text
#!/bin/sh
exec /danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko/bin/oleid "$@"
```

Oletools ma własne środowisko wirtualne `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko/`,
niezależne od systemowego `python3`. Nie instaluj `oletools` przez `pip` w innym miejscu: wszystko
jest gotowe pod poleceniami `oleid`, `olevba`, `oleobj`, `mraptor`, `msodde` i `rtfobj`. Praca jest
bezokienna, tylko na CPU, bez modeli AI.

Wynik `oleid --help` zaczyna się wierszem `oleid 0.60.1 - http://decalage.info/oletools`; wersja
pakietu to 0.60.2. Podejrzane dokumenty analizuj wyłącznie w katalogu tymczasowym (`$TMPDIR`), nie
w katalogu domowym.

## 3. Składnia i wynik

```bash
oleid PLIK...
```

Program przyjmuje jeden plik albo kilka naraz. Wynik to tabela tekstowa o kolumnach `Indicator`,
`Value`, `Risk` i `Description`. Wiersze obejmują między innymi:

| Wiersz | Co mówi |
|---|---|
| `File format` | rozpoznany format pliku (na przykład „MS Powerpoint 97-2003 Presentation”) |
| `Container format` | rodzaj kontenera: `OLE`, OpenXML albo `Unknown Container` |
| `Encrypted` | czy dokument jest zaszyfrowany |
| `VBA Macros` | czy w pliku są makra VBA |
| `XLM Macros` | czy w pliku są makra XLM (Excel 4.0) |
| `External Relationships` | czy dokument ma odnośniki do zasobów zewnętrznych |

Kolumna `Risk` przyjmuje wartości: `none`, `info`, `low`, `medium`, `high`. Daje szybką,
jednoznaczną ocenę bez czytania kodu makra. Przykład z oficjalnej próbki `sample_with_vba.ppt`:
`File format: MS Powerpoint 97-2003 Presentation/Slideshow/Template`, `Container format: OLE`,
`Encrypted: False`, `VBA Macros: Yes` z ryzykiem `Medium` i opisem „No suspicious keyword was found.
Use olevba and mraptor for more info.” Czyli `oleid` trafnie stwierdza, że makra są, ale nie widzi
w nich jeszcze niczego jawnie podejrzanego; to zadanie dla `olevba`.

Pełny odczyt tabeli: `references/tabela-wskaznikow.md`.

## 4. Przepisy

Przepisy tworzą dane wejściowe same. Opierają się na zachowaniu `oleid` na plikach, które nie są
dokumentami Office; takie próby są dobrym testem środowiska i ilustrują opisane niżej fałszywe
wskazania.

**Wersja i pomoc**

```bash przepis
oleid --help > pomoc.txt 2>&1
head -n 3 pomoc.txt
# oczekiwane: oletools
```

**Plik pusty: format nierozpoznany**

```bash przepis
truncate -s 0 pusty.xls
oleid pusty.xls > wynik.txt 2>&1 || true
/usr/bin/grep -o "Unknown file type" wynik.txt
# oczekiwane: Unknown file type
```

**Plik pusty: fałszywe wskazanie makr (pole VBA Macros)**

```bash przepis
truncate -s 0 pusty.xls
oleid pusty.xls > wynik.txt 2>&1 || true
/usr/bin/grep -o "VBA Macros" wynik.txt
# oczekiwane: VBA Macros
```

**Plik tekstowy z komunikatem błędu HTTP zamiast dokumentu**

```bash przepis
printf '404: Not Found' > strona-bledu.xls
oleid strona-bledu.xls > wynik.txt 2>&1 || true
/usr/bin/grep -o "VBA Macros" wynik.txt
# oczekiwane: VBA Macros
```

**Minimalny dokument OpenXML bez makr**

```bash przepis
python3 - <<'KOD'
import zipfile
with zipfile.ZipFile("prosty.docx", "w") as archiwum:
    archiwum.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>')
    archiwum.writestr("word/document.xml", '<?xml version="1.0"?><document/>')
KOD
oleid prosty.docx > wynik.txt 2>&1 || true
/usr/bin/grep -o "File format" wynik.txt
# oczekiwane: File format
```

**Kilka plików w jednym wywołaniu**

```bash przepis
truncate -s 0 pierwszy.xls
printf '404: Not Found' > drugi.xls
oleid pierwszy.xls drugi.xls > wynik.txt 2>&1 || true
test -s wynik.txt && echo wynik-zapisany
# oczekiwane: wynik-zapisany
```

**Kontrola z ostrzeżeniem o nierozpoznanym formacie (skrypt paczki)**

```bash przepis
truncate -s 0 pusty.xls
bash "$SKILL_DIR/scripts/kontrola-pliku.sh" pusty.xls 2>&1
# oczekiwane: Typ pliku: empty
# oczekiwane: nie dokument Office
```

**Realny dokument z makrem z oficjalnego zestawu testowego oletools**

```bash przepis-bez-uruchomienia
# powód: wymaga pobrania pliku z sieci (repozytorium decalage2/oletools na GitHub)
curl -sSLf -o sample_with_vba.ppt \
  "https://raw.githubusercontent.com/decalage2/oletools/master/tests/test-data/olevba/sample_with_vba.ppt"
file sample_with_vba.ppt
oleid sample_with_vba.ppt
```

## 5. Najczęstsze pułapki

1. Pole `VBA Macros` jest niewiarygodne dla każdego pliku o formacie `Unknown` (ani OLE, ani
   OOXML): program zgłasza `Yes` (ryzyko `Medium`) niemal odruchowo, gdy nie potrafi rozpoznać
   kontenera. Dotyczy to pliku zero bajtów i pliku tekstowego. Najpierw czytaj `File format` i
   `Container format`.
2. Strona błędu HTTP zapisana jako `.xls` (na przykład „404: Not Found”) też daje `VBA Macros: Yes`.
   Przed analizą uruchom `file plik` i sprawdź rozmiar.
3. `oleid` to przegląd. Wykryte makra analizuj `olevba`, oceniaj `mraptor`; DDE sprawdzaj `msodde`;
   obiekty wyciągaj `oleobj`.
4. Plik nieistniejący daje czytelny błąd (`FileNotFoundError` albo `ERROR Given path ... does not
   exist`); nie mylić z „plik przeanalizowany, czysty”.
5. Bramek automatycznych nie buduj na tabeli tekstowej `oleid`. Stabilny kontrakt między wersjami
   to JSON z `olevba -j`.

Szczegóły: `references/falszywe-wskazania-i-pulapki.md`.

## 6. Weryfikacja wyniku

- Zacznij od `file plik`: typ i rozmiar muszą zgadzać się z rozszerzeniem.
- Sprawdź `File format` i `Container format`; przy `Unknown` ignoruj `VBA Macros`.
- Przy `VBA Macros: Yes` na rozpoznanym formacie przejdź do `olevba -j`.
- Przy `Encrypted: True` analizuj z hasłem (`olevba -p HASŁO`).
- Szybka kontrola jednym poleceniem: `$SKILL_DIR/scripts/kontrola-pliku.sh plik`.

## 7. Łączenie z innymi programami

Kolejność przy załączniku od klienta: `file`, `oleid`, `olevba -j`, `mraptor`, `msodde`, `oleobj`
lub `rtfobj`. Cały proces od typu pliku do decyzji opisuje `references/proces-kontroli-zalacznika.md`.

## 8. Licencja programu

`oletools`, w tym `oleid` i `olevba`: BSD-2-Clause, w pełni wolne, użycie komercyjne bez
ograniczeń. Projekt rozwija Philippe Lagadec (decalage.info); baner „WORK IN PROGRESS” oznacza
ciągły rozwój nowych detekcji, nie niestabilność narzędzia.

## Pliki paczki

- [references/tabela-wskaznikow.md](references/tabela-wskaznikow.md): sięgnij, gdy czytasz tabelę
  wyniku wiersz po wierszu i oceniasz wartości w kolumnie Risk.
- [references/falszywe-wskazania-i-pulapki.md](references/falszywe-wskazania-i-pulapki.md): sięgnij,
  gdy wynik wygląda podejrzanie na pliku, który nie jest dokumentem Office.
- [references/proces-kontroli-zalacznika.md](references/proces-kontroli-zalacznika.md): sięgnij, gdy
  badasz załącznik od klienta od typu pliku do decyzji o dopuszczeniu.
- [scripts/kontrola-pliku.sh](scripts/kontrola-pliku.sh): typ pliku, wynik `oleid` i ostrzeżenie o
  nierozpoznanym formacie w jednym wywołaniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oleid` · danaco-id-0077 · plik `SKILL.md`
