---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do ekranu z komponentów shadcn/ui: kolejność kroków, decyzje na każdym etapie, kontrole z progami"
---

# Przepływ pracy: od zlecenia do ekranu

Kiedy czytać ten plik: na początku każdego zlecenia, w którym powstaje albo zmienia się ekran
z komponentami shadcn/ui (panel, tabela, formularz, ustawienia, okno, stan pusty). Kolejność jest
wymuszona kosztem: zmiana koncepcji po zbudowaniu ekranu kosztuje przepisanie wszystkiego, a zmiana
tokenu po koncepcji kosztuje jedną linię.

## Kroki

| # | Krok | Wynik | Kontrola przed następnym |
|---|---|---|---|
| 0 | `shadcn info` (cudzy projekt) albo `szkielet-aplikacji.sh` (nowy) | wiadomo: framework, Tailwind, baza (`radix` albo `base`), aliasy | `components.json` istnieje, `tsc -b` przechodzi na pustym projekcie |
| 1 | zlecenie na jedno zdanie: kto, ile razy dziennie, jedna decyzja ekranu | zdanie zlecenia | czy z niego wynika, co ma być największe na ekranie |
| 2 | koncepcja (`koncepcja-ekranu.md`): rdzeń, złoża, 3 kierunki, test | karta w pięciu wierszach | wybrany kierunek ma uzasadnienie koloru, kroju i gęstości |
| 3 | przegląd wzorców (`wzorce-przegladaj`), gotowców (`bloki-ui`, rejestry) i wypisanie 3 cech i 3 banałów | wskazany poziom odniesienia | hook sesji wymaga obejrzenia arkuszy, zanim zapiszesz plik wizualny |
| 4 | motyw: tokeny z karty (`motywy-i-tokeny.md`), `kontrast-tokenow.py` | `src/index.css` z `:root` i `.dark` | kod wyjścia 0 (wszystkie pary ≥ 4,5:1, pole i fokus ≥ 3:1) |
| 5 | dobór komponentów (`dobor-komponentow.md`), `shadcn add` tylko tego, co użyjesz | `src/components/ui/*` | `add` sprawdzony: pliki istnieją (kod 0 nic nie dowodzi) |
| 6 | układ ekranu (`kompozycja-ekranow.md`): hierarchia, rytm, gęstość, punkty łamania | ekran z prawdziwą treścią po polsku | zero kart zagnieżdżonych, ≤ 4 warianty przycisku, jeden przycisk główny |
| 7 | stany (`stany-puste-ladowanie-bledy.md`) i okna (`okna-i-nakladki.md`) | pusty, ładowanie, błąd, brak wyników, potwierdzenie | każdy stan ma zrzut |
| 8 | kontrola kodu: `kontrola-kodu-ui.py` | 0 błędów | zerowe `kolor-poza-tokenami`, `pole-bez-etykiety`, `okno-bez-tytulu` |
| 9 | pętla wzroku: `zrzuty-projektu.sh`, obejrzenie PNG w 375/768/1280 i ciemnym | zrzuty obejrzane | `Razem błędów: 0`, nic nie ucięte, hierarchia czytelna |
| 10 | klawiatura: `dostepnosc-klawiatury.mjs` | 0 błędów | okna, menu, listy: Enter, strzałki, Escape, powrót fokusu |
| 11 | oddanie: karta koncepcji, ścieżki, liczby z uruchomienia, odrzucone kierunki | raport | tylko to, co uruchomiłeś |

## Zasady decyzji

1. **Nie zaczynaj od `add`.** `shadcn add` bez koncepcji produkuje domyślny wygląd: szare tło, Geist,
   wszystko w kartach. Ten wygląd jest poprawny i bez cech; użytkownik rozpoznaje go natychmiast jako
   „projekt z generatora”.
2. **Najpierw tokeny, potem komponenty.** Wygląd marki to zmienne w `src/index.css` i opakowania, nie
   edycje w `components/ui/*` (`add --overwrite` je kasuje, `polecenia-cli.md`).
3. **Prawdziwa treść.** Dane, nazwy i teksty po polsku z dziedziny zlecenia od pierwszego zrzutu;
   „Dashboard”, „Lorem”, „+12% od zeszłego miesiąca” ukrywają problemy układu (długie nazwy,
   cztery cyfry w kwocie, trzy linie opisu).
4. **Jeden przebieg = jeden ekran w pełni.** Lista z tabelą, filtr, zaznaczanie, szczegóły w arkuszu,
   odrzucenie z uzasadnieniem, stany. Ekran bez stanów jest szkicem.
5. **Mierz po każdej większej zmianie, nie raz na końcu.** Cały przebieg `zrzuty-projektu.sh` dla
   10 scenariuszy trwa ok. 45 s; błąd wychwycony w kroku 6 kosztuje minutę, w kroku 11 — przebudowę.
6. **Zrzut ogląda się wzrokiem.** Pomiar nie widzi, że nagłówek jest za mały, że akcent jest w pięciu
   miejscach albo że tabela zamienia się na mobile w nieczytelną ścianę. Read na PNG jest obowiązkowy.

## Rozmiar zlecenia a tryb pracy

| Zlecenie | Tryb |
|---|---|
| nowy produkt, nowy kierunek wizualny aplikacji | pełny: koncepcja z 3 kierunkami pokazanymi właścicielowi, potem wykonanie |
| jeden ekran w istniejącym systemie (tokeny już są) | skrócony: karta w pięciu wierszach, kroki 5–10 |
| poprawka komponentu, jeden stan | kroki 7–10 na dotkniętym ekranie |
| „na szybko” | koncepcja w głowie, ślad w karcie w raporcie, pomiar i zrzuty nadal obowiązują |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/przeplyw-pracy.md`
