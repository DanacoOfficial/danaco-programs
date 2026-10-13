---
skill: maszyna-studio-projektowe
danaco-id: danaco-id-1305
program: maszyna-studio-projektowe
plik: references/podglad-i-arkusz.md
temat: "Podgląd i arkusz"
---

# Podgląd i arkusz

Kiedy czytać ten plik: oglądasz arkusz podglądu po zapisie albo hook odrzucił `pobierz`. Plik opisuje, co usługa podglądu składa dla
każdego profilu, co na arkuszu oceniać i jak działa obowiązek obejrzenia.

## Jak działa pętla

1. Usługa podglądu obserwuje pliki profilu w `/praca` i po każdym zapisie składa arkusz wraz z oceną maszynową. Docelowe
   czasy: grafika i strony poniżej 5 s od zapisu, 3D i animacja poniżej 30 s, wideo (proxy) poniżej 60 s na minutę
   materiału.
2. `danaco-srodowisko --zadanie <id> studio-projektowe arkusz --do <katalog> [--profil P]` zapisuje bieżący arkusz jako
   `studio-arkusz-<arkusz_id>.png` i wypisuje JSON z polami `arkusz_id`, `czas` (unix), `profil`, `zrodlo`, `ocena`, `plik`.
   `arkusz --stan` wypisuje ten JSON bez pliku; kod 1 oznacza, że arkusza jeszcze nie ma (nic nie zapisano).
   Gdy obok leży kilka prac, `arkusz --plik <ścieżka względna wobec /praca>` wymusza arkusz wskazanego pliku; odpowiedź z
   `w_budowie: true` niesie arkusz nieaktualny (`konwencje-budowy.md`).
3. Obrazu nie opisujesz z pamięci: otwierasz plik narzędziem Read i patrzysz.
4. Liczby z pola `ocena` czytasz obok obrazu: obraz mówi, czy to jest dobre, liczby — gdzie jest błąd i o ile.

Arkusz odświeża się po zapisie pliku profilu w `/praca`; dlatego praca idzie w `/praca`, nie w `/tmp`.

## Obowiązek obejrzenia

| Moment | Wymóg | Egzekwowanie |
|---|---|---|
| przed kolejną zmianą | obejrzany bieżący arkusz | praktyka; skill |
| przed pokazaniem wyniku właścicielowi | obejrzany bieżący arkusz | praktyka; skill |
| przed `danaco-srodowisko … studio-projektowe pobierz` | obejrzany bieżący arkusz | hook: porównanie `arkusz_id` z `arkusz --stan` z plikami `studio-arkusz-<arkusz_id>.png`, które obejrzano narzędziem Read w tej sesji; arkusz w budowie (`w_budowie`) blokuje `pobierz` |

Hook odrzuca `pobierz` z komunikatem, który podaje dokładne kroki: polecenie `arkusz --do`, nazwę pliku do obejrzenia i
ponowienie. Nowy arkusz (nowy `arkusz_id`) powstaje po zapisie pliku wizualnego właściwego dla profilu (grafika: SVG i obrazy rastrowe;
strony: HTML wraz z arkuszami stylów i skryptami strony; 3d: `.blend`; animacja: kompozycja HTML, Lottie, wideo, GIF, `.blend`;
wideo: wideo i projekt montażu), więc stary obraz już nie zalicza. Zapis pliku niewizualnego (JSON, skrypt, notatka) nie
tworzy arkusza i nie unieważnia obejrzenia; hook żąda obejrzenia tylko arkusza, którego źródło jest plikiem wizualnym
profilu. Stan
obejrzeń leży w katalogu sesji Claude Code i jest wspólny dla agentów sesji; zaliczenie wymaga pliku PNG o nazwie
`studio-arkusz-<arkusz_id>.png`, więc zrzut `ekran` ani inny obraz nie wystarcza.

Hook odrzuca `pobierz` także wtedy, gdy: arkusz jest w budowie (`arkusz --stan` zwraca `w_budowie: true` dla pliku wizualnego:
obejrzany wcześniej arkusz jest nieaktualny, poczekaj `arkusz --czekaj 60 --do <katalog>` i obejrzyj nowy), `--zadanie`
podano zmienną albo podstawieniem powłoki (hook nie rozwija zmiennych; wpisz zadanie dosłownie), albo klient zwrócił błąd
niewynikający z braku arkusza (np. „masz kilka piaskownic”: dodaj `--profil`).

Gdy arkusza nie ma (nic jeszcze nie zapisano w pliku profilu) albo operacja `arkusz` jest niedostępna, `pobierz` przechodzi:
nie ma czego oglądać. Gdy sam klient jest niedostępny (usterka lub przekroczenie czasu hooka), hook też przepuszcza.

## Co oceniać w każdym profilu

| Profil | Patrz na obrazie | Liczby (pole `ocena`) |
|---|---|---|
| `grafika` | czy znak działa w 16 px; czy jednokolorowy zachowuje ideę; czy na jasnym i ciemnym tle czyta się tak samo; jak wypada obok wzorców | kontrast APCA, liczba kolorów i węzłów, czytelność w 16 px |
| `strony` | czy układ trzyma się na 375, 768 i 1280 px; czy tryb ciemny jest zaprojektowany, nie odwrócony; czy stany (pusty, ładowanie, błąd) mają treść | kontrast, przepełnienia, cele dotyku, fokus, wynik Lighthouse |
| `3d` | czy bryła czyta się z czterech kamer; światło i materiał; obrót 360° (24 klatki) bez skoków | liczba trójkątów i materiałów, poprawność siatki, szacunek czasu renderu finalnego |
| `animacja` | rytm i sprężystość ruchu, pierwsza i ostatnia klatka, czy tekst w ruchu daje się przeczytać | płynność (klatki na sekundę, skoki), czytelność tekstu, długość względem muzyki |
| `wideo` | czy każde ujęcie na scenorysie ma cel; napisy poza strefami bezpiecznymi; fala dźwięku bez przesterowań | jakość względem źródła, LUFS, true peak |

Wartości docelowe (progi kontrastu, głośność) wynikają z nośnika i zlecenia; ocena maszynowa podaje wynik, a decyzję, czy
jest wystarczający, podejmujesz według zlecenia i skilla programu (`apca-kontrast`, `ffmpeg-normalize`).

## Błędy typowe

| Błąd | Skutek | Poprawka |
|---|---|---|
| ocena wyniku z liczb bez oglądu | wynik poprawny maszynowo, lecz płaski albo błędny w odbiorze | obraz najpierw, liczby potem |
| pokazanie właścicielowi starego arkusza | pokazany stan inny niż zapisany | po każdej zmianie pobierz arkusz ponownie |
| `pobierz` zaraz po zapisie, zanim arkusz się odświeży | arkusz poprzedniej wersji | poczekaj na nowy `arkusz_id` (`arkusz --stan`) i obejrzyj go |
| zrzut `ekran` zamiast arkusza | brak oceny maszynowej i wymaganych rozmiarów | `ekran` służy do sterowania i diagnozy okna, arkusz do oceny |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-studio-projektowe` · danaco-id-1305 · plik `references/podglad-i-arkusz.md`
