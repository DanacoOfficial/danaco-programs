---
skill: autotrace
danaco-id: danaco-id-0538
program: autotrace
plik: references/lancuchy-pracy.md
temat: "Łańcuchy pracy z autotrace: kolejność narzędzi, kontrola wyniku, wydajność, warunki piaskownicy"
---

# Łańcuchy pracy z autotrace

## Kiedy czytać ten plik

Czytaj go, gdy planujesz całą ścieżkę od rastra do gotowego wektora: dobór narzędzia, kolejność kroków, kontrolę
wyniku, a także gdy musisz uzasadnić klientowi, dlaczego lokalna wektoryzacja wystarcza albo kiedy sięgnąć po
płatne API.

## Spis treści

1. Łańcuch bezkosztowy
2. Łańcuch z decyzją o płatnym API
3. Łańcuch nowej grafiki marki
4. Kontrola wyniku bez interfejsu graficznego
5. Wydajność
6. Warunki pracy na serwerze

## 1. Łańcuch bezkosztowy

Domyślna ścieżka dla logo i ikon:

1. Obraz źródłowy. Jeśli to JPEG, `magick we.jpg we.png`; ewentualnie normalizacja kontrastu i odszumianie
   przed wektoryzacją.
2. `autotrace` z doborem `-color-count`, `-despeckle-level` i `-corner-threshold` (opisy w
   `references/opcje-wiersza-polecen.md`).
3. Podgląd PNG w dużej rozdzielczości (`resvg` albo `tvg-svg2png`, skill `ikony-qr-web`) i kontrola wzrokowa.
4. `svgo` do końcowej optymalizacji pliku SVG.

Dla szkiców i podpisów krok 2 to `autotrace -centerline`, a przy rysunku z antyaliasingiem
`-color-count 2 -background-color FFFFFF`.

## 2. Łańcuch z decyzją o płatnym API

Praktyczna kolejność przy złożonym logo klienta:

1. Zacznij od `autotrace` jako pierwszej próby i punktu odniesienia jakości:
   `autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png`.
2. Zrób podgląd `resvg kandydat.svg podglad.png -w 1200` i obejrzyj go. Jeśli kontur jest czysty, a proporcje
   poprawne, praca jest skończona i nic nie kosztowała.
3. Jeśli nie, spróbuj `potrace` (ostre narożniki) albo `vtracer` (wiele kolorów).
4. Dopiero gdy lokalne wyniki są widocznie gorsze (postrzępione krawędzie, złe proporcje), a źródło to zdjęcie
   albo skan niskiej jakości, uzasadnione jest płatne `vectorizer-ai`, najpierw w trybie `-t test` (znak wodny,
   ocena jakości bez zakupu), a po akceptacji `-t production`.

Koszt zewnętrznego API jest uzasadniony wtedy, gdy decyduje o jakości materiału identyfikacji wizualnej
klienta. Nawet tryb testowy wymaga zarejestrowanego konta i kluczy, więc nie obiecuj klientowi „szybkiego
podglądu bez zakładania konta” bez sprawdzenia konfiguracji serwera.

## 3. Łańcuch nowej grafiki marki

Gdy klient nie ma rastra, a ma tylko brief:

1. raster z `comfyui` albo `sd-cpp` w stylu płaskim, z małą liczbą kolorów;
2. `autotrace` albo `vtracer`;
3. poprawki w `inkscape`;
4. `svgo`;
5. `pastel` albo `python-kolor` (skill `narzedzia-koloru-i-tekstur`) do kontroli zgodności kolorów z paletą marki.

`autotrace` w tym łańcuchu tylko przetwarza dostarczony raster; nowej grafiki nie tworzy.

## 4. Kontrola wyniku bez interfejsu graficznego

| Kontrola | Polecenie | Co mówi |
|---|---|---|
| liczba ścieżek | `grep -o "<path" plik.svg \| wc -l` | zbyt wiele na prostym logo oznacza potrzebę `-color-count` lub `-despeckle-level` |
| podgląd | `resvg` albo `tvg-svg2png` do PNG, potem oględziny | jedyny pewny sposób oceny, czy kontur odwzorował kształt |
| rozmiar | `ls -la` względem oryginału | sygnał orientacyjny; `-corner-threshold` nie koreluje z rozmiarem w oczywisty sposób |
| typ pliku EPS | `file logo.eps` | oczekiwany opis `type EPS` |
| zawartość centerline | oględziny | zdegenerowany wynik nie zgłasza błędu |

## 5. Wydajność

Wszystkie przetestowane wywołania `autotrace` trwały 10–52 ms na obraz 300×200. Nawet przy dużym, złożonym logo
w wysokiej rozdzielczości spodziewaj się pojedynczych sekund, a nie minut. To jedno z najszybszych narzędzi
obróbki grafiki na serwerze, więc dobór parametrów można prowadzić metodą prób, każdą z podglądem.

## 6. Warunki pracy na serwerze

Katalog roboczy zadania jest do zapisu, `/danaco/programy` do odczytu, a `/usr` i `/etc` tylko do odczytu.
`autotrace` nie potrzebuje sieci ani GPU, pracuje na CPU. Limity `run_program`: 600 s domyślnie, 40 plików
i 1,5 GB wyników; dla `autotrace` są bez znaczenia, bo wywołanie trwa milisekundy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `references/lancuchy-pracy.md`
