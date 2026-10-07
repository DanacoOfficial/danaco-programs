---
skill: mat2
danaco-id: danaco-id-0070
program: mat2
plik: references/pulapki-i-przygotowanie-plikow.md
temat: "Pułapki czyszczenia metadanych, kolejność w potoku przed wysyłką, weryfikacja niezależnym narzędziem, dane osobowe w plikach"
---

# Pułapki i przygotowanie plików do wysyłki

## Kiedy czytać ten plik

Czytaj go, gdy planujesz cały proces przygotowania materiału do przekazania klientowi lub publikacji, gdy wynik
czyszczenia budzi wątpliwości (większy plik, błąd bez opisu, ślady metadanych), albo gdy trzeba uzasadnić
czyszczenie względem przepisów o danych osobowych. Każda pułapka ma objaw, przyczynę i naprawę.

## Spis treści

1. Metadane jako dane osobowe
2. Kolejność w potoku przygotowania materiału
3. Weryfikacja niezależnym narzędziem
4. Pułapki
5. Zaszyfrowany PDF
6. Dokumenty z programów biurowych i składu
7. Granice programu

## 1. Metadane jako dane osobowe

Współrzędne GPS w zdjęciu, imię i nazwisko autora w dokumencie oraz identyfikator konta w metadanych pliku
są w rozumieniu RODO danymi osobowymi: mogą pozwolić na identyfikację osoby albo miejsca powstania materiału
(na przykład adres domowy z EXIF zdjęcia zrobionego w biurze pracownika). Czyszczenie metadanych przed
przekazaniem pliku poza organizację (klientowi, do publikacji, do konkursu, do prasy) jest praktycznym
elementem minimalizacji danych, niezależnie od tego, czy plik trafia do UE, czy poza nią.

W praktyce agencyjnej `mat2` to ostatni krok przed wysyłką finalnego materiału: zdjęcie z telefonu z aktywnym
GPS, dokument Word z nazwiskiem pracownika i komentarzami recenzyjnymi w historii oraz PDF z tytułem roboczym
projektu trafiają na zewnątrz z ukrytymi danymi, jeśli nikt świadomie ich nie usunie.

## 2. Kolejność w potoku przygotowania materiału

1. Obróbka właściwa (`magick`, `gimp`, edycja).
2. Finalna kompresja rozmiaru (`caesiumclt`, `jpegoptim`, `oxipng`, `cwebp`).
3. Na samym końcu `mat2`, żeby żaden kolejny program nie dopisał z powrotem metadanych, na przykład własnej
   wersji w polu `Software`.
4. Weryfikacja `exiftool` na wyniku `*.cleaned.*`.

`mat2` zawsze jako krok po finalnej kompresji: re-kodowanie w trybie pełnym może zwiększyć rozmiar pliku, więc
ustawienie go przed kompresją zmarnowałoby optymalizację rozmiaru z poprzedniego kroku. Jeśli rozmiar jest
krytyczny, a `mat2` ma być ostatni, rozważ tryb `--lightweight` dla materiałów bez wymagań prywatności albo
sprawdź rozmiar po czyszczeniu.

## 3. Weryfikacja niezależnym narzędziem

Nie polegaj wyłącznie na komunikacie `mat2` o sukcesie. Niezależna kontrola innym parserem wychwyci pole, które
jeden z programów interpretuje inaczej:

```bash
mat2 plik.jpg
exiftool plik.cleaned.jpg | grep -E "Artist|GPS|Software|Comment"
```

Brak dopasowania oznacza, że cztery kategorie danych z przykładu zniknęły. Zgodny wynik „brak metadanych” z
dwóch różnych bibliotek daje realną pewność. Audyt przed publikacją całej paczki: `mat2 --show *` na katalogu
materiałów jako ostatnia bramka jakości. To przegląd tekstowy bez ryzyka przypadkowej modyfikacji.

## 4. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po czyszczeniu większy od oryginału | tryb pełny re-koduje obraz własną biblioteką | kompresja jako osobny krok; przy materiałach niewrażliwych rozważ `--lightweight` |
| `plik.cleaned.cleaned.jpg` | wzorzec `*.jpg` dopasował wynik poprzedniego uruchomienia | `scripts/czysc-katalog.sh` albo filtr `.cleaned.` we wzorcu |
| oryginał zniknął | użyto `--inplace` | brak cofnięcia; kopia przed operacją, wykonana własnym narzędziem |
| zostały dane o autorze w PDF | czyszczenie tylko słownika Info | `mat2` czyści jednocześnie słownik Info i strumień XMP; inne narzędzia mogą tylko jedno |
| nie da się zachować jednego pola (licencja, prawa autorskie) | `mat2` działa binarnie | `exiftool` z jawną listą pól do usunięcia |
| `something went wrong` bez opisu | PDF zaszyfrowany hasłem | sekcja 5 |
| `format (None) is not supported` | format spoza listy | inne narzędzie dla tego pliku |
| brak wyjścia JSON | `--show` drukuje tekst | parsuj format `klucz: wartość`; plik od pliku oddziela nagłówek `[+] Metadata for ...:` |

## 5. Zaszyfrowany PDF

`mat2` nie potrafi zajrzeć do zaszyfrowanej struktury PDF. Zarówno `--show`, jak i właściwe czyszczenie kończą się
błędem `[-] something went wrong when processing oferta_chroniona.pdf:` bez dalszego opisu, a plik pozostaje
nietknięty i nie powstaje `.cleaned.pdf`. Komunikat nie mówi wprost, że plik jest zaszyfrowany, więc łatwo go
pomylić z usterką programu. Zawsze podejrzewaj szyfrowanie jako pierwszą przyczynę, gdy pojawia się
`something went wrong` bez szczegółów, i sprawdź `pdfcpu info plik.pdf` (pole `Encrypted`).

Obejście, w tej kolejności:

1. zdejmij hasło: `pdfcpu decrypt --upw "hasło" oferta_chroniona.pdf jawny.pdf`;
2. wyczyść metadane: `mat2 jawny.pdf`;
3. jeśli plik ma trafić do klienta nadal zaszyfrowany, nałóż hasło ponownie na wyczyszczonej wersji:
   `pdfcpu encrypt --force -k 128 --upw "hasło" --opw "hasło-wlasciciela" jawny.cleaned.pdf wynik.pdf`.

Szyfrowanie wykonuj po czyszczeniu, nigdy przed nim.

## 6. Dokumenty z programów biurowych i składu

Programy, które tworzą plik końcowy (`libreoffice`, `weasyprint`, `scribus`), same dopisują metadane produktu
(`Producer`, `Creator`) przy każdym eksporcie. Uruchom `mat2` na wyeksportowanym pliku końcowym (DOCX lub PDF),
a nie na pliku roboczym.

## 7. Granice programu

- `mat2` rusza wyłącznie metadanymi. Nie usuwa treści widocznej, na przykład fragmentu tekstu w dokumencie.
- Selektywną kontrolę pole po polu daje `exiftool` (`exiftool -gps:all= plik.jpg` usuwa tylko GPS). `mat2`
  odpowiada na pytanie „czy ten plik jest bezpieczny do wysłania”, `exiftool` na pytanie „co dokładnie
  zachować, a co usunąć”.
- Szybka masowa operacja tylko na zdjęciach z jednoczesną kompresją to `exiftool -all= *.jpg` albo `caesiumclt`.
- Niektóre formaty tracą przy czyszczeniu elementy (warstwy, komentarze): sprawdź wynik, zanim zastąpisz nim
  oryginał.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mat2` · danaco-id-0070 · plik `references/pulapki-i-przygotowanie-plikow.md`
