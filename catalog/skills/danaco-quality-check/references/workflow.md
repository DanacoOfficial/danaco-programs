---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/workflow.md
temat: "Od zlecenia do raportu: kolejność kroków, wybór trybu na każdym etapie, rytm commitów, kod bez testów"
---

# Przepływ pracy z kontrolą

Kiedy czytać ten plik: na początku każdego zlecenia, które zmienia kod, i zawsze, gdy nie wiesz, który tryb
kontrole uruchomić teraz. Zasada przewodnia: słowo „gotowe” wolno napisać dopiero po wyniku kontroli, a w raporcie
stoją liczby z kontroli, nie wrażenie.

## Dlaczego model potrzebuje kontroli

Model pisze kod i testy w jednym rozumowaniu, więc oba niosą te same założenia. Test napisany po kodzie
powtarza to, co kod robi, i przechodzi z definicji. Kontrola wnosi drugą, niezależną miarę: wprowadza do
zmienionych linii błędy i sprawdza, czy któryś test je zauważa. Jeśli nie zauważa, test niczego nie dowodzi,
choćby pokrycie wynosiło 100%. Zmierzone na próbce z tej paczki: dwa testy dawały pokrycie 75% i wykrywały
3 z 9 wprowadzonych błędów (33%); cztery przypadki z tabeli wykrywały 9 z 9.

## Kolejność kroków

| # | Krok | Polecenie | Po czym wiesz, że można iść dalej |
|---|---|---|---|
| 0 | Zapamiętaj początek zadania | `BAZA=$(git rev-parse HEAD)` | masz rewizję, względem której zmierzysz całość |
| 1 | Rozpisz wymagania na przypadki | notatka: wejście, oczekiwany wynik, skąd wartość | każda oczekiwana wartość ma źródło poza kodem |
| 2 | Mały krok zmiany (jedna funkcja, jedna poprawka) | edycja | zmiana mieści się w kilkudziesięciu liniach |
| 3 | Szybka kontrola | `danaco-quality-check` | `WYNIK: OK`; czerwone testy napraw od razu |
| 4 | Testy zmiany (przed kodem przy naprawie błędu, zaraz po kodzie przy funkcji) | edycja | `danaco-quality-check` zielona |
| 5 | Pomiar mocy testów | `danaco-quality-check --quality` | pokrycie zmian 100%, mutacje co najmniej 80%, zero wydmuszek |
| 6 | Zamknięcie pętli zadań | `scripts/task-report.py` | lista zadań pusta |
| 7 | Kontrola całości | `scripts/presubmit.sh --base "$BAZA"` | kod 0, brak ustaleń o obejściach |
| 8 | Raport | `assets/report-template.md` | liczby z kroku „Kontrola całości”, nic spoza pomiaru |

Kroki „Mały krok zmiany” i „Szybka kontrola” powtarzasz w pętli wiele razy, kroki od „Testy zmiany” do „Zamknięcie pętli zadań” po każdym zakończonym kawałku, krok „Kontrola całości” raz przed oddaniem.
Szybka kontrola trwa od ułamka sekundy do kilku sekund, więc nie ma powodu jej opuszczać.

## Który tryb teraz

| Sytuacja | Tryb | Dlaczego |
|---|---|---|
| zmieniłeś kod, nie ruszałeś testów | `danaco-quality-check` | tylko testy dotknięte zmianą, reszta z pamięci |
| dopisałeś lub zmieniłeś test | `danaco-quality-check --quality` | tylko pomiar mutacji mówi, czy test coś wykrywa |
| zmiana w pliku danych, szablonie, konfiguracji | `danaco-quality-check --no-cache` albo `--full` | mapa importów nie widzi plików danych |
| drzewo czyste po commicie, a chcesz sprawdzić całe zadanie | `danaco-quality-check --quality --base "$BAZA"` | bez `--base` kontrola porównuje z `HEAD` i nic nie widzi |
| przed scaleniem do gałęzi głównej | `danaco-quality-check --pre-merge` | porównanie z punktem rozejścia gałęzi |
| CI na gałęzi głównej | `danaco-quality-check --full --json` | wszystkie testy, bez pamięci wyników |
| praca przez wiele godzin przy edytorze | `danaco-quality-check --watch` | szybka kontrola po każdym zapisie |
| masz moduł z testami, ale nikt ich nie oceniał | `scripts/module-audit.sh` | danaco-quality-check mierzy tylko zmienione linie; skrypt robi je „nowymi” |

## Rytm commitów

Kontrola porównuje z rewizją odniesienia, domyślnie `HEAD`. Po commicie drzewo jest czyste i tryb szybki nie ma
czego uruchamiać (`uruchomione 0`). Dlatego:

- zrób commit dopiero po zielonym `danaco-quality-check --quality`, a przed pierwszą zmianą zapisz `BAZA`;
- po commicie pośrednim sprawdzaj całość przez `--base "$BAZA"`, nie przez gołe `danaco-quality-check`;
- wynik `uruchomione 0` przy zmianie, o której wiesz, że istnieje, jest sygnałem alarmowym, nie sukcesem
  (czyste drzewo, plik danych, zły katalog).

## Naprawa błędu: test najpierw czerwony

Przy błędzie kolejność jest odwrócona: najpierw test, który błąd ujawnia, i dopiero potem poprawka. Czerwony test
udowadnia, że odtworzyłeś błąd, a nie coś podobnego. Pełny przebieg z liczbami: `example-bug-fix.md`.

## Funkcja nowa: wymagania, potem kod, potem tabela

Piszesz tabelę przypadków z wartościami wyliczonymi z wymagań (nie z uruchomienia kodu), potem kod, potem
`danaco-quality-check --quality`. Jeśli piszesz kod pierwszy, tabelę układaj z wymagań, nie przez patrzenie na kod: kto patrzy
na kod, dopisuje przypadki, które kod już obsługuje. Przebieg: `example-new-feature.md`.

## Kod bez testów

Kontrola nie stworzy testów, ocenia te, które są. Gdy zmieniasz kod bez testów:

1. Najpierw testy charakteryzujące obecne zachowanie dla funkcji, którą ruszasz (wejścia graniczne, błędy);
   wartości oczekiwane z uruchomienia istniejącego kodu są tu dopuszczalne, bo opisujesz stan zastany, i tak
   to nazwij w nazwie testu.
2. `danaco-quality-check --quality` na testach charakteryzujących (jako zmiana względem `HEAD`), poprawki testów do progu.
3. Dopiero potem właściwa zmiana i jej testy.

## Ile to trwa

Pomiary z tej paczki (10.10.2026, 32 rdzenie, projekty próbne):

| Przebieg | Czas |
|---|---|
| Python, `danaco-quality-check` po zmianie jednej funkcji | 0,6–0,8 s (pierwszy przebieg do 2,7 s) |
| Python, `danaco-quality-check --quality`, 9 mutantów | 1,4–2,0 s |
| Go, `danaco-quality-check --quality`, 15 mutantów | 1,3–1,9 s |
| Rust, `danaco-quality-check --quality`, 17 mutantów (cargo-mutants) | 3 s |
| TypeScript, `danaco-quality-check` (tryb szybki) | 0,5–1,9 s |
| powtórka bez zmian | 0,15 s |

Liczba mutantów rośnie z liczbą zmienionych linii, limit domyślny to 400 na przebieg. Przy bardzo dużej zmianie
dziel pracę na kawałki i mierz każdy osobno.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/workflow.md`
