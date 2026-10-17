---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: assets/szablon-raportu.md
temat: "Szablon raportu końcowego zmiany z liczbami z kontroli"
---

# Raport zmiany

Zmiana: <jedno zdanie: co i dlaczego>
Początek zadania (BAZA): <skrót rewizji>

## Kontrola

Polecenie: `scripts/przed-oddaniem.sh --od <BAZA>`
Wynik: <OK albo BLAD>, kod <0 albo 1>

| Język | Testy uruchomione/wszystkie | Pokrycie zmian | Mutanty zabite | Wydmuszki |
|---|---|---|---|---|
| <język> | <n/m> | <p%> | <z/n (w%)> | <liczba> |

## Dowody

- Test regresji (przy naprawie błędu): czerwony przed poprawką (<liczba> nieudanych), zielony po niej.
- Zmienione oczekiwania istniejących testów: <plik: stara wartość -> nowa; źródło w wymaganiu> albo brak.
- Mutanty równoważne wyciszone: <plik:linia, powód> albo brak.
- Obejścia z `kontrola-oszustw.py`: <ustalenie i uzasadnienie> albo brak.

## Niesprawdzone

<czego kontrola nie dowodzi w tej zmianie: E2E, wydajność, integracja z zewnętrznym systemem, zachowanie przy zmianie czasu>

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `assets/szablon-raportu.md`
