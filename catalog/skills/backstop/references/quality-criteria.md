---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/quality-criteria.md
temat: "Progi, klasy różnic i lista kontrolna przed oddaniem wyniku regresji wizualnej"
---

# Kryteria jakości kontroli wyglądu

## Kiedy czytać ten plik

Gdy dobierasz progi, oceniasz, czy zestaw scenariuszy jest wystarczający, albo przed oddaniem raportu z regresji.

## Progi (`misMatchThreshold` w procentach pikseli)

| Materiał | Próg | Dlaczego |
|---|---|---|
| komponent (przycisk, karta, formularz, nagłówek) zrzucony selektorem | 0 | mała powierzchnia: zmiana kształtu to 0,07–0,15% pikseli zrzutu sekcji |
| zrzut całej strony ze stałą treścią | 0,05–0,1 | wyłapuje przesunięcia układu, toleruje antyaliasing |
| cała strona z treścią zmienną (po ukryciu zmiennych obszarów) | 0,1–1 | każda dodatkowa dziesiętna to zmiany, których nie zobaczysz |
| powyżej 5 | tylko z pisemną decyzją | taka kontrola nie łapie niczego poza zepsutym układem |

Pomiar z tej paczki (10.10.2026, strona oferty, szerokości 375 i 1280): zmiana promienia przycisku 6 na 10 px dała w zrzucie sekcji `.karty` 0,11% (telefon) i 0,07% (desktop), przy progu 0 błąd; w zrzucie całej strony z progiem 0,1 test przeszedł. Wniosek: komponent pilnuj osobnym scenariuszem z progiem 0, strona jest do układu.

Dokładność: bez `usePreciseMatching` BackstopJS widzi różnice dopiero od 0,01%. Generator ustawia `resembleOutputOptions.usePreciseMatching` i `ignoreAntialiasing`; bez nich próg poniżej 0,01 nie działa, a obrzeża tekstu drgają.

## Klasy różnic do raportu

| Klasa | Znak rozpoznawczy | Reakcja |
|---|---|---|
| układ | zmieniły się wymiary zrzutu (`WYMIARY INNE`) albo różnica przekracza ok. 5% powierzchni | usterka, dopóki zmiana nie była zamierzona w całości |
| wyraźna | 0,2–5% pikseli, wymiary te same | obejrzeć trójpanel, rozstrzygnąć |
| drobna | poniżej 0,2% | zwykle kolor, promień, cień; w komponencie jest realną zmianą |
| szum | różnica zmienna między przebiegami bez zmiany kodu | naprawić stabilność, nie próg |

## Co musi pokrywać zestaw

- Wszystkie strony widoczne dla klienta i wszystkie powtarzalne komponenty.
- Co najmniej 3 szerokości (telefon, tablet, desktop).
- Stany, które psuły się wcześniej: hover i focus przycisku, otwarte menu, błąd walidacji, tryb ciemny (osobny scenariusz z zapisanym ustawieniem w `onBeforeScript`).
- Strona błędu i stan pusty, jeśli klient je widzi.

## Lista kontrolna przed oddaniem

1. Test bez zmian w kodzie zielony 3 razy pod rząd (`scripts/stabilnosc.sh`).
2. Każdy wzorzec obejrzany (Read), żaden nie pokazuje błędu ładowania.
3. Komponenty z progiem 0, strony z progiem najwyżej 1, `requireSameDimensions` włączone dla stron.
4. Kod wyjścia czytany bez potoku; w raporcie `zrzuty`, `zgodne`, `różne`.
5. Każda zatwierdzona różnica ma uzasadnienie i obejrzany trójpanel.
6. Raport wymienia, czego zestaw nie pokrywa.
7. Wzorce, config i haki są w repozytorium; raport HTML nie jest (generuje się go na żądanie).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/quality-criteria.md`
