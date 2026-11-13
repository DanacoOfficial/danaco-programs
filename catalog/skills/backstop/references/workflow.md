---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/workflow.md
temat: "Od zlecenia do zielonego raportu: kolejność kroków i decyzje na każdym etapie"
---

# Przepływ pracy regresji wizualnej

## Kiedy czytać ten plik

Gdy zaczynasz kontrolę wyglądu od zera albo gdy zlecono „sprawdź, czy nic się nie rozjechało”. Kroki mają kolejność, bo każdy chroni następny przed zmarnowaniem czasu.

## Kroki

1. **Wybór narzędzia** (`references/tool-choice.md`). Jedna strona w pętli pracy to nie jest zadanie backstopa.
2. **Spis stron i komponentów.** Weź z sitemapy albo z routera: strony, które klient widzi, i komponenty, które się powtarzają (przycisk, karta, formularz, nagłówek, stopka). Dla każdej pozycji zapisz, co w niej jest zmienne: data, licznik, losowe zdjęcie, reklama, odtwarzacz.
3. **Szerokości z punktów przełamania CSS**, nie wszystkie możliwe: zwykle 375, 768, 1280. Dodaj szerokość tuż pod punktem przełamania, jeśli układ tam zmienia się gwałtownie.
4. **Config z generatora** (`scripts/generuj-konfiguracje.py`): scenariusz strony i scenariusz sekcji na adres, haki stabilizujące, raporty `CI` i `json`. Adres bezwzględny: `file:///…` albo `http://127.0.0.1:PORT/…`.
5. **Test stabilności przed pierwszym wzorcem** (`scripts/stabilnosc.sh backstop.json 3`): wzorce plus 3 testy bez zmian. Czerwony przebieg to źródło niestabilności do usunięcia, nie powód do podniesienia progu.
6. **Obejrzenie wzorców (Read).** Wzorzec z pustą stroną, z komunikatem błędu 404 albo z niezaładowanym fontem jest gorszy niż brak wzorca, bo zatwierdza usterkę. Obejrzyj każdy wzorzec przynajmniej raz.
7. **Wzorce w repozytorium** razem z configiem, w tym samym środowisku, w którym będzie test.
8. **Zmiana kodu, potem `kontrola-backstop.sh`.** Kod 0: koniec. Kod 1: rozbiór różnic (pozycja poniżej).
9. **Rozbiór różnic.** `scripts/trojpanel.sh` składa wzorzec, nowy zrzut i różnicę w jeden obraz; obejrzyj go (Read). Pytania w kolejności: czy wymiary się zmieniły (układ), czy różnica jest tam, gdzie zmieniałem kod, czy jest tam, gdzie nie zmieniałem (efekt uboczny, zwykle wspólny CSS).
10. **Decyzja:** usterka (napraw i wróć do zmiany kodu z kontrolą `kontrola-backstop.sh`) albo zamierzona zmiana (`approve` z `--filter`, osobny commit „aktualizacja wzorców”, trójpanel w opisie zmiany).
11. **Raport:** liczby (`zrzuty`, `zgodne`, `różne`), lista zatwierdzonych wzorców z uzasadnieniem, co zostało niesprawdzone (stany, szerokości, strony spoza spisu).

## Decyzje, które agent podejmuje źle

| Moment | Zły odruch | Właściwy ruch |
|---|---|---|
| Test czerwony | podnieść `misMatchThreshold` | obejrzeć różnicę; próg zmienia się tylko dla szumu udowodnionego trzema przebiegami |
| Test czerwony po zmianie CSS | `reference` od nowa | `approve` po obejrzeniu, `reference` kasuje wszystkie wzorce |
| Wiele scenariuszy czerwonych naraz | zatwierdzić hurtem | rozdzielić: jedna przyczyna (wspólny styl) albo kilka, zatwierdzać grupami z `--filter` |
| Nowa strona | dodać bez wzorca | `reference --filter` dla nowej etykiety razem z `-i`, obejrzeć wzorzec |
| „Wygląda tak samo” | uznać różnicę za fałszywą | zmierzyć: wymiary, `misMatchPercentage`, obraz różnicy |

## Redesign

Zmiana zamierzona na całej witrynie daje czerwone wszystkie scenariusze. Nie zatwierdzaj mechanicznie: przejrzyj trójpanele co najmniej dla jednego scenariusza z każdego typu strony i wszystkich komponentów, a resztę zatwierdź grupą po sprawdzeniu, że różnice mieszczą się w zamierzonym zakresie (kolory, odstępy, krój), a nie w ukrytej regresji (przesunięcie, ucięty tekst). Wzorce redesignu to osobny commit.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/workflow.md`
