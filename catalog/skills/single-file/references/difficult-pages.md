---
skill: single-file
danaco-id: danaco-id-1104
program: single-file
plik: references/difficult-pages.md
temat: "Zapis stron trudnych: sesja i ciasteczka, baner, leniwe obrazy, aplikacje jednostronicowe, widok telefonu, tryb ciemny"
---

# Strony trudne

## Kiedy czytać ten plik

Gdy zapis domyślny nie odtwarza strony: widać ekran logowania, baner zasłania treść, brakuje obrazów, strona wczytuje dane dopiero po akcji albo trzeba ją pokazać w widoku telefonu.

## Za logowaniem

Najprostsza droga to ciasteczko sesji klienta w pliku (`--browser-cookies-file`, JSON z polami `name`, `value`, `domain`, `path`). Sprawdzono: strona czytająca `document.cookie` pokazała w zapisie `Zalogowano jako anna`, a bez ciasteczka `Brak sesji`. Zasady:

- Plik ciasteczek z prawami 600 w katalogu projektu; po zadaniu go usuń.
- `--browser-cookie` w wierszu poleceń zostawia wartość w historii powłoki i liście procesów, więc dla sesji produkcyjnych użyj pliku.
- Zapis zawiera dane widoczne dla zalogowanego (nazwiska, kwoty), więc plik jest poufny i nie trafia do repozytorium.
- Logowanie formularzem wymaga kroków, których `single-file` nie ma: zaloguj się przeglądarką sterowaną skryptem (browser-use, puppeteer-node), pobierz ciasteczka i podaj je w pliku.

## Baner cookies i okna zasłaniające treść

Zapis oddaje stan strony wraz z banerem. Usuń go selektorem: `--removed-elements-selector="#cookies, .newsletter-modal"` (sprawdzono: wiersz banera zniknął z pliku). Selektor ustal na żywej stronie narzędziem przeglądarki (`browser-use` lub `chrome` z `--dump-dom`).

## Leniwe obrazy

`single-file` przewija stronę i doczytuje leniwe zasoby, ale kończy po 1500 ms bez nowych żądań. Przy wolnym serwerze albo długiej stronie użyj `--load-deferred-content-max-idle-time=5000` i `--browser-wait-delay=1000`. Sprawdź wynik `sprawdz-zapis.py`: liczba zasobów `data:` powinna odpowiadać liczbie obrazów na stronie. Na stronie próbnej oba obrazy, także `loading="lazy"` na końcu 1600-pikselowej strony, zostały osadzone.

## Aplikacje jednostronicowe

Treść dodana skryptem po załadowaniu jest w pliku, bo zapis dotyczy stanu po wykonaniu JavaScript (sprawdzono: tekst wstawiony skryptem był w pliku, a samego skryptu już nie). Gdy dane przychodzą po akcji użytkownika (kliknięcie zakładki, rozwinięcie listy), `single-file` ich nie wywoła: przygotuj stan przeglądarką sterowaną skryptem albo użyj `--browser-script` z kodem, który wykona akcję przed zapisem, i dodaj `--browser-wait-delay`.

## Widok telefonu i tryb ciemny

- Telefon: `--browser-mobile-emulation` (360×800, skala 2). Układ responsywny przełącza się na widok mobilny, a zapis pokazuje właśnie ten układ.
- Tryb ciemny: `--emulate-media-feature "prefers-color-scheme:dark"`; zapis zawiera reguły aktywne w tym trybie.
- Szerokość desktopu: `--browser-width=1440 --browser-height=900`.

## Strony, które nie milkną w sieci

Przy stałym odpytywaniu serwera (wykresy na żywo, czat) domyślne `networkIdle` nie nadchodzi i zapis trwa do limitu 60 s z ostrzeżeniem, a potem zapisuje stan (`--browser-wait-until-fallback`). Skróć to: `--browser-wait-until=load --browser-wait-until-delay=500`.

## Co zostaje poza zapisem

Skrypty, dźwięk i wideo (domyślnie blokowane), formularze wysyłające dane, ramki innych witryn mogą być zubożone. Zapis służy do oglądania i porównania, nie do uruchamiania aplikacji. Gdy potrzebny jest działający klon, zapisz osobno źródła strony z jej repozytorium albo użyj `designlang clone` jako szkicu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `single-file` · danaco-id-1104 · plik `references/difficult-pages.md`
