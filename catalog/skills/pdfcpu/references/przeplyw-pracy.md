---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do wyniku: wybór drogi, kolejność kroków, decyzje i pętla kontroli"
---

# Przepływ pracy z gotowym PDF

Kiedy czytać ten plik: na początku każdego zlecenia, w którym dostajesz gotowy PDF (albo dokument do zamiany na PDF)
i masz go zmienić, wypełnić, połączyć, oznaczyć lub przygotować do wysyłki.

## 1. Pięć pytań przed pierwszym poleceniem

| Pytanie | Dlaczego od niego zależy wynik |
|---|---|
| Kto i na czym otworzy plik (ekran, drukarka, system archiwizacji, przeglądarka)? | formularz do ekranu zostaje interaktywny, do druku i archiwum jest wypalony |
| Czy plik ma zostać edytowalny? | pola, hasło i nakładki są odwracalne; wypalenie jest jednokierunkowe, więc zachowaj plik z polami |
| Z czego powstał plik (typst, LibreOffice, skaner, Word)? | skan nie ma tekstu (najpierw `ocrmypdf`), plik z typst ma daty, które strict uznaje za błąd |
| Jakie ma strony (liczba, format, obrót)? | `pdfcpu info` i `boxes list -u mm` przed operacją; różne formaty stron psują n-up i numerację |
| Co jest dowodem, że gotowe? | z góry wybierasz kontrolę: fraza w tekście, wartość pola, wymiar TrimBox, zrzut strony |

## 2. Rozpoznanie pliku (kilka sekund)

```bash
pdfcpu info plik.pdf
pdfcpu form list plik.pdf
pdfcpu boxes list -u mm plik.pdf
pdfcpu validate plik.pdf
```

Odczytaj: liczbę stron, rozmiar, `Encrypted`, czy są pola i jakie mają nazwy, czy pierwszy plik ma TrimBox.
Plik zaszyfrowany wymaga `--upw` w każdym poleceniu; bez hasła `info` zgłosi błąd, a nie pusty wynik.

## 3. Drzewo decyzji

| Zlecenie | Droga |
|---|---|
| wypełnij formularz danymi | `form export` → edycja JSON → `form fill` → `kontrola-pdf.py --pole` |
| formularz ma wyglądać dobrze w każdym czytniku i na wydruku | po `fill` uruchom `wypal-formularz.py` |
| wypełnij 50 formularzy z tabeli | CSV z nagłówkiem nazw pól → `form multifill` (osobne pliki albo `-m merge`) |
| zablokuj pola po wypełnieniu | `form lock`; dla dokumentu, którego nikt nie ma zmienić, wypal albo dodaj hasło właściciela |
| usuń, dodaj, przestaw strony | `pages remove`, `pages insert`, `collect` |
| połącz kilka plików | `merge` (zakładki z nazw plików); scalanie z zachowaniem zakładek źródeł robi `qpdf` |
| podziel na części | `split` (domyślnie po 1 stronie, `-m span N` po N) |
| numeruj i oznacz | `stamp add` z `fontname:Roboto-Regular` |
| przygotuj dla drukarni | dokument ze spadem, potem `boxes add -u mm -- "trim:3"` |
| zabezpiecz | `encrypt --key 256 --upw … --opw … --perm print` |
| sprawdź przed wysyłką | `validate` (relaxed), potem zrzut strony |

## 4. Kolejność kroków w łańcuchu

1. Struktura najpierw: strony (`pages`, `collect`, `merge`, `split`), bo zmieniają numerację.
2. Treść: formularze (`form fill`, wypalenie).
3. Nakładki: stemple i numeracja (po ostatniej zmianie liczby stron, bo `%P` liczy strony w chwili stemplowania).
4. Ramki druku i układy (`boxes`, `nup`, `booklet`).
5. `optimize` raz, na końcu.
6. Szyfrowanie ostatnie: po szyfrowaniu każda operacja wymaga hasła, a podpis cyfrowy traci ważność.

Numeracja przed zmianą liczby stron daje „Strona 3 z 4” w dokumencie, który ma 6 stron: najczęstszy błąd łańcuchów.

## 5. Pętla kontroli (maksymalnie trzy iteracje)

1. `kontrola-pdf.py wynik.pdf --katalog kw --fraza … --pole … --stron N`.
2. Odczyt `kw/arkusz.png` (przegląd wszystkich stron), potem `kw/strona-1.png` w całości.
3. Ocena wzrokiem według `kryteria-jakosci.md`: czy tekst nie wychodzi poza stronę, czy nic się nie nakłada, czy
   polskie litery są pełne, czy stemple nie zasłaniają treści.
4. Poprawka tylko tego, co zawiodło; ponowna kontrola. Po trzeciej iteracji raport z uwagami zamiast czwartej próby.

## 6. Raport końcowy

Polecenia (bez haseł), liczba stron wejścia i wyniku, wynik `kontrola-pdf.py`, co zostało w pliku (pola, hasło,
nakładki, zakładki), co zmieniono w danych, miejsce zapisu. Założenia przy braku danych podaj jako założenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/przeplyw-pracy.md`
