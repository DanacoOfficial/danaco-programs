---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do APK/AAB: kolejność kroków, decyzje na każdym etapie, kontrole z progami"
---

# Przepływ pracy: od zlecenia do wydania

## Kiedy czytać ten plik

Na początku każdego zadania „zrób ekran/aplikację we Flutterze”, oraz gdy nie wiesz, który krok jest
następny. Model Claude zwykle pisze od razu `main.dart` z `ColorScheme.fromSeed(Colors.blue)`, jednym
plikiem i przechodzi do `flutter build`. Taka aplikacja się kompiluje i wygląda jak każdy szablon.
Poniższa kolejność zmusza do pomiaru i oglądania w miejscach, w których model zwykle zgaduje.

## Kolejność

| # | Krok | Wynik kroku | Plik |
|---|---|---|---|
| 0 | przegląd wzorców (hook wymaga go przed pracą wizualną) | 3 cechy i 3 banały nazwane na piśmie | `wzorce-przegladaj arkusz -k interfejsy-aplikacji --arkuszy 3`, potem Read na każdy PNG |
| 1 | koncepcja ekranu: jedno zdanie rdzenia, 3 kierunki, karta | karta koncepcji (5 wierszy) | `koncepcja-ekranu.md` |
| 2 | szkielet z testami złotych zrzutów | działający projekt, `analyze` czysty | `scripts/szkielet-ekranu.sh` |
| 3 | tokeny i motyw (kolor marki, tryb ciemny, pismo) | `lib/motyw/`, kontrast zmierzony | `motyw-i-tokeny.md` |
| 4 | komponenty i cztery stany ekranu | ekran jako czysta funkcja stanu | `komponenty-i-stany.md` |
| 5 | złote zrzuty: 4 warianty × stany, **obejrzane** | arkusz zrzutów, lista uwag | `zlote-zrzuty.md` |
| 6 | dostępność: wytyczne w teście, semantyka, skala tekstu 200% | testy zielone | `dostepnosc.md` |
| 7 | kontrola kodu i kontrola jakości | `kontrola-kodu-ui.py` 0 uwag, `analyze` 0, testy zielone | `bledy-typowe-agenta.md` |
| 8 | budowa APK i AAB, pomiar rozmiaru, podpis | liczby w MB, `apksigner verify` | `budowa-i-rozmiar.md`, `android-wydanie.md` |
| 9 | ikony i zrzuty do sklepu, instalacja na emulatorze | pliki sklepu | `sklep-i-integracje.md` |

Kroki 3–6 powtarzasz w pętli (poniżej). Krok 8 jest ciężką próbą: puszczasz go przez `ciezka-proba.sh`
(tam, gdzie serwer ma taką blokadę) albo przynajmniej z `nice -n 10` i `timeout`, jedna budowa naraz.

## Pętla zrzut → pomiar → poprawa

1. Uruchom `scripts/zrzuty-zlote.sh KATALOG` — odświeża zrzuty i zwraca ścieżki PNG.
2. Złóż arkusz: `python-ocena scripts/arkusz-zrzutow.py KATALOG/test/zlote arkusz.png` i **obejrzyj go
   narzędziem Read** (jeden obraz zamiast jedenastu). Szczegół, który budzi wątpliwość, obejrzyj osobno
   w pełnej rozdzielczości.
3. Odpowiedz na piśmie na osiem pytań z `zlote-zrzuty.md`. Odpowiedź „nie wiem” znaczy: wróć do obrazu.
4. Popraw jedną, najgorszą rzecz. Wróć do 1. Typowo 2–4 obroty; po czwartym bez poprawy zmień koncepcję,
   nie drobiazgi.
5. Wzorzec zatwierdzasz dopiero po obejrzeniu; od tej chwili `flutter test` (bez `--update-goldens`)
   jest testem regresji i pada przy każdej zmianie wyglądu.

## Decyzje, które trzeba podjąć świadomie

| Decyzja | Domyślnie | Zmień, gdy |
|---|---|---|
| Android i web, czy tylko Android | Android + web (web daje podgląd w przeglądarce bez emulatora) | aplikacja używa wtyczek tylko mobilnych: wtedy sam Android |
| zarządzanie stanem | `ValueNotifier` / `ChangeNotifier` ze standardowej biblioteki | stan współdzielony przez wiele ekranów i testy asynchroniczne: dodaj pakiet z pamięci pub (sprawdź `--offline`) |
| nawigacja | `Navigator` 1.0 z nazwanymi trasami | linki głębokie i web: `go_router` (wymaga sieci przy pierwszym pobraniu) |
| kroje | jeden krój zmienny z `zasoby/kroje` w `assets/` | marka ma własny krój: jego plik, ten sam mechanizm |
| ikony | `Icons` Material tylko do akcji systemowych; znak i ilustracje własne | zawsze własne ikony marki: `danaco-ikona` |
| wydanie | AAB do sklepu, APK `--split-per-abi` poza sklepem | — |

## Czego nie robić

- Nie zaczynaj od `flutter create` bez `--offline` (sieć, wisi) ani bez `--empty` (licznik kliknięć do
  usunięcia ręcznie).
- Nie oddawaj kodu, którego nie rysowałeś: sama kompilacja nie dowodzi, że ekran wygląda dobrze.
- Nie raportuj „testy przechodzą”, jeśli testy nie ładują prawdziwego kroju — przechodzą wtedy na
  prostokątach (patrz `zlote-zrzuty.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/przeplyw-pracy.md`
