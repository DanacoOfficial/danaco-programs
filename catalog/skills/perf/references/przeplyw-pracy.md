---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/przeplyw-pracy.md
temat: "Od objawu do przyczyny: kolejność kroków diagnozy wydajności i decyzje na każdym etapie"
---

# Przepływ pracy: od objawu do zysku w liczbach

## Kiedy czytać ten plik

Na początku każdego zlecenia typu „wolne”, „zjada procesor”, „zwolniło po zmianie”, zanim dotkniesz kodu.
Model domyślnie robi odwrotnie: czyta kod, wybiera pętlę, która „wygląda na wolną", przepisuje ją i
ogłasza zysk bez pomiaru. Profile z prób tej paczki pokazują, że podejrzana pętla bywa pozorem: w
programie Go 44% czasu zjadało zbieranie nieużytków wywołane sklejaniem napisów, a w programie na Node
89% własnego czasu szło w jeden wbudowany `includes`, którego w kodzie nie widać.

## Siedem kroków

| # | Krok | Wynik, którego wymagasz | Narzędzie |
|---|---|---|---|
| 1 | Objaw w liczbie | polecenie odtwarzające i czas „przed” (np. 1,4 s procesora na 60 tys. zamówień) | `scripts/pomiar.py` |
| 2 | Hipoteza: procesor, pamięć czy czekanie | jedno zdanie z liczbą (wykorzystanie, IPC, chybienia) | `references/pomiar-i-hipoteza.md` |
| 3 | Profil właściwego rodzaju | gorąca ścieżka z udziałem własnym i łącznym | `scripts/profil.sh` (CPU) albo `offcputime-bpfcc` (czekanie) |
| 4 | Weryfikacja symboli | w raporcie widać nazwy Twoich funkcji, nie adresy | `references/profil-i-raport.md` |
| 5 | Poprawka jednej rzeczy | najmniejsza zmiana usuwająca gorącą ścieżkę; wynik programu ten sam | edycja kodu |
| 6 | Pomiar „po” tym samym poleceniem | liczby wobec szumu | `scripts/porownaj-pomiary.py` |
| 7 | Raport | objaw, pomiar, ścieżka, poprawka, zysk | `assets/szablon-raportu-wydajnosci.md` |

## Decyzje po kroku 2

- **Wykorzystanie procesora poniżej 0,3**: program głównie czeka. Profil CPU niczego nie pokaże (próbkuje
  tylko pracę). Przejdź do `references/off-cpu-i-czekanie.md`.
- **IPC poniżej 0,8 i ponad 10 chybień na 1000 instrukcji**: dominuje pamięć. Profil wskaże pętlę, ale
  poprawka dotyczy układu danych i kolejności dostępu, nie liczby operacji.
- **IPC powyżej 1,5**: procesor liczy sprawnie, więc za dużo liczy. Zysk daje mniej instrukcji
  (algorytm, struktura danych), nie mikrooptymalizacja.
- **Nic nie pasuje**: profil rozstrzygnie; niczego nie zgaduj.

## Po kroku 3: nie przechodź dalej, dopóki raport nie jest czytelny

Raport z samymi adresami (`0x00000000001b0c2f`) albo bez Twojej funkcji oznacza brak symboli lub urwane
stosy. Napraw to (`references/jezyki-natywne.md`, `references/jezyki-interpretowane.md`), a nie
zgaduj po adresie. Profil z 99% w `[unknown]` jest brakiem danych, nie wynikiem.

## Po kroku 5: jedna zmiana naraz

Dwie poprawki naraz dają zysk, którego nie przypiszesz żadnej z nich. Jeżeli pierwsza poprawka usunęła
gorącą ścieżkę, profil „po” pokaże następną; wtedy zdecyduj, czy zysk już wystarcza do celu z kroku 1.

## Czego nie robić na serwerze

Nie profiluj usług produkcyjnych serwera (`references/system-tylko-odczyt.md`). Ćwicz i dowodź na własnym
programie próbnym zbudowanym w `$TMPDIR`; na działającym systemie wolno najwyżej krótki `perf stat -a`
lub `perf top` w trybie odczytu, do 10 s.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/przeplyw-pracy.md`
