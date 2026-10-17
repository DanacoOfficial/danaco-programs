---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do raportu: dobór zestawu, skan, scalenie miejsc, triage, poprawka, reguła, kontrola"
---

# Przepływ pracy: od zlecenia do kodu oddanego bez znanych luk

Kiedy czytać ten plik: na początku każdego zlecenia „sprawdź bezpieczeństwo”, „przejrzyj przed scaleniem”, „zrób audyt kodu” i przy każdym kodzie, który sam napisałeś i oddajesz.

## Dlaczego narzędzie, a nie czytanie z głowy

Model czytający kod zauważa to, co jest w pliku, który ma przed oczami. Semgrep przechodzi wszystkie pliki
tym samym wzorcem, więc znajduje także 14. wywołanie `exec` w pliku, którego nikt nie otworzył. Odwrotnie:
semgrep nie rozumie autoryzacji, logiki biznesowej ani konfiguracji, więc zielony wynik nie zastępuje czytania
tras i uprawnień. Praca składa się z obu: narzędzie daje listę miejsc, Ty oceniasz każde miejsce.

## Kroki

| # | Krok | Decyzja | Narzędzie |
|---|---|---|---|
| 1 | Zakres | Cały katalog czy zmiana (diff)? Język i frameworki? Co wystawia aplikacja (HTTP, CLI, kolejka)? | `ls`, `git diff --stat` |
| 2 | Zestawy reguł | Język + wykryte frameworki + sekrety + reguły własne. Nigdy cały rejestr. | `scripts/kontrola-sast.sh KAT --pokaz` |
| 3 | Skan | `--no-git-ignore`, `--jobs 4`, `--timeout 30`, lokalne `--config`. Przy PR `--baseline-commit`. | `scripts/kontrola-sast.sh` |
| 4 | Scalenie miejsc | Wiele reguł w jednej linii to jedna usterka. Liczysz miejsca, nie trafienia. | kontrola robi to sama |
| 5 | Triage | Dla każdego miejsca: skąd dane, dokąd, co po drodze. Prawdziwe, fałszywe czy ryzyko akceptowane. | czytanie kodu wokół `start.line` |
| 6 | Poprawka | Usuń przyczynę (parametry SQL, lista argumentów, `safe_load`), nie objaw. | `references/falszywe-trafienia.md` §Poprawki |
| 7 | Luki w pokryciu | Znana klasa błędu, której zestawy nie złapały (SSRF w TS, ścieżka w Go)? Napisz regułę z testem. | `references/pisanie-regul.md` |
| 8 | Strojenie | Reguły dające tylko szum wyłącz po pomiarze, nie z przeczucia. | `scripts/pomiar-trafien.py` |
| 9 | Powtórka | Skan po poprawkach: 0 miejsc o wadze ≥ progu, testy aplikacji nadal przechodzą. | kontrola + testy projektu |
| 10 | Raport | Miejsca z wagą i CWE, co poprawiono, co wyciszono i dlaczego, czego narzędzie nie widzi. | format w `kryteria-jakosci.md` |

## Decyzje, które model zwykle pomija

- **Najpierw `--pokaz`.** Zobacz listę zestawów, zanim zapłacisz minuty skanu. Brakujący framework to brakujące reguły.
- **Pełny skan raz, potem tryb diff.** Dług z pełnego skanu idzie do osobnej listy, kontrola PR blokuje tylko nowe miejsca.
- **Kod wygenerowany przez Ciebie skanujesz tak samo jak cudzy.** Pierwsza wersja ma zwykle SQL z f-stringa albo `shell=True`.
- **Wynik z ostrzeżeniem o błędach parsowania nie jest czysty.** Plik, którego semgrep nie sparsował, nie został sprawdzony.
- **Poprawka bez ponownego skanu nie jest poprawką.** Zmiana `shell=True` na `shell=False` przy sklejanym poleceniu zostawia lukę.

## Czas

Skan trzech małych aplikacji (Python, TypeScript, Go) z pięcioma zestawami trwa 1–2 minuty na obciążonym
serwerze; większość to start silnika i wczytanie reguł, nie liczba plików. Dlatego łącz zestawy w jednym
uruchomieniu zamiast skanować osobno każdy język, a do iteracji nad regułą używaj `-e` albo `--test`
na jednym pliku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/przeplyw-pracy.md`
