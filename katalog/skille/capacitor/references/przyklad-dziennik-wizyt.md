---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/przyklad-dziennik-wizyt.md
temat: "Rozpracowany przykład: aplikacja Dziennik wizyt od zlecenia do pakietu, z pomiarami i usterkami znalezionymi po drodze"
---

# Przykład: Dziennik wizyt

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą pętlę na jednym zadaniu: co zlecono, jakie decyzje padły, co wykazał pomiar i jak
zmieniło się rozwiązanie. Pliki wzorcowe: `assets/szablon-aplikacji/`.

## Zlecenie

„Mamy stronę dla techników serwisowych: lista dzisiejszych wizyt, zdjęcie do wizyty, przypomnienie o następnej,
zapis dziennika do pliku. Zrób z niej aplikację na Androida.”

## Decyzja o technologii

Strona istnieje, ma działać w terenie (słaby zasięg), potrzebuje aparatu, powiadomienia lokalnego i zapisu pliku, iOS
nie jest wymagany. Pięć pytań z `wybor-technologii.md`: strona jest → tak, offline → tak, ciężkie animacje → nie,
iOS → nie, TypeScript → tak. **Capacitor.** Bubblewrap odpada (potrzebny offline i powiadomienia o godzinie),
Flutter oznaczałby przepisanie ekranów.

## Koncepcja

Przegląd 72 wzorców stron i 72 ikon aplikacji z galerii dał trzy cechy: jedna idea na ekranie w dużej skali pisma,
ograniczona paleta z jednym akcentem, konkretna treść zamiast ogólnika. Banały do ominięcia: gradient bez funkcji,
trzy jednakowe karty, ikony-emoji.

| Pytanie | Odpowiedź |
|---|---|
| rdzeń w jednym zdaniu | technik zawsze wie, ile wizyt zostało i która jest następna |
| akcja główna | „Dodaj zdjęcie” przy następnej wizycie |
| trzy kierunki | (a) lista kart; (b) oś czasu dnia z jedną wyróżnioną wizytą; (c) jeden wielki „następny krok” |
| wybór | **(b)**: oś pokazuje, ile już zrobiono i ile zostało, a akcja wisi dokładnie przy następnej wizycie |
| kolor | papier `#f4efe6` i atrament `#1b1a16` plus jeden akcent: ceglasty pomarańcz (znak „teraz”) |
| krój | Figtree zmienny, osadzony w pakiecie (polskie znaki, 62 KB) |
| znak | punkt „teraz” i trzy wiersze listy o malejącej długości |

## Pierwsza wersja i pierwszy pomiar

`podglad-telefonu.mjs` na pierwszej wersji strony, trzy telefony × dwa tryby:

| Usterka | Wartość | Skąd się wzięła |
|---|---|---|
| kontrast przycisku „Dodaj zdjęcie” | 3,75:1 (wymagane 4,5) | akcent `#e2570f` na białym tekście |
| kontrast aktywnej zakładki „Dziś” | 3,66:1 | ten sam akcent na tle paska |
| dolny pasek zasłania koniec treści | dopełnienie 80 < 81 px | pominięta ramka 1 px |
| element przypięty pod paskiem gestów | zgłoszone dla `nav` | błąd w samym skrypcie: pasek ma własny odstęp na gesty, kontrola miała dotyczyć przycisków w nim |

Poprawki: w trybie jasnym akcent `#c2410c` (5,18:1 na bieli, 5,06:1 na tle karty; w ciemnym `#ff7a3d`, 7,17:1 na tle
`#14130f`); dopełnienie z tolerancją ramki w skrypcie; kontrola przycisków zamiast całego paska. Wynik: 0 usterek w 6 wariantach.

Arkusz pokazał jeszcze wadę, której skrypt nie mierzy: znacznik czasu osi (kropka) nakładał się na godzinę
„10:30”. Siatka: kolumna godziny 3,75 rem plus odstęp 1,75 rem, kropka na środku odstępu — po poprawce kropka i godzina się nie stykają. To jest powód, dla którego arkusz się **ogląda**, a nie tylko liczy.

## Wtyczki i uprawnienia

Zainstalowano: `app`, `camera`, `filesystem`, `local-notifications`, `splash-screen`. Pasków systemowych nie obsługuje
żadna wtyczka — robi to `SystemBars` z rdzenia. Pakiet po pierwszej budowie, odczyt `aapt2 dump permissions`:

| Uprawnienie | Źródło | Decyzja |
|---|---|---|
| `INTERNET` | szablon Capacitora | zostaje |
| `POST_NOTIFICATIONS` | powiadomienia lokalne | zostaje, zgoda po kliknięciu „Przypomnij” |
| `RECEIVE_BOOT_COMPLETED`, `WAKE_LOCK` | powiadomienia lokalne | zostają (planowane powiadomienia przeżywają restart) |
| `SCHEDULE_EXACT_ALARM` | powiadomienia lokalne | **usunięte** `tools:node="remove"`: przypomnienie „za 10 minut” nie wymaga dokładnego alarmu, a sklep żąda uzasadnienia |
| `CAMERA` | — | **nie dodano**: wtyczka używa aparatu systemowego przez intencję, zgoda nie jest potrzebna |

## Ikony

Znak z jednego pliku SVG → `ikony-z-znaku.mjs` → `capacitor-assets`: 74 pliki Androida (ikona adaptacyjna, pełna,
splash jasny i ciemny w pięciu gęstościach). Pierwsza próba bez `icon-only.png` zostawiła domyślną ikonę Capacitora
(niebieski „X”) w `ic_launcher.png` — adaptacyjna warstwa była nowa, ikona pełna stara. Dlatego skrypt generuje także
`icon-only.png`, a `kontrola-projektu.py` rozpoznaje ikonę domyślną po skrócie pliku.

## Budowa i kontrola

Pomiary i progi: `budowa-i-wydanie.md`. Kontrola pakietu `kontrola-apk.sh` na APK debug: pakiet `pl.danaco.dziennik`,
`minSdk 24`, `targetSdk 36`, uprawnienia jak w tabeli wyżej, strona w `assets/public`, pobranie ok. 6,8 MB przy
rozmiarze pliku 8,4 MB (wariant debug — nieoptymalizowany kod).

## Czego nie sprawdzono

Serwer nie ma telefonu ani emulatora, więc nie widziano: aparatu systemowego, okna zgody na powiadomienia, zapisu
pliku w `Directory.Data`, zachowania paska systemowego i klawiatury na prawdziwym ekranie. Raport mówi to wprost;
sprawdzenie na emulatorze (`android-emulator`) albo telefonie jest następnym krokiem.

## Co z tego przenieść na inne zadania

1. Decyzja z pytań, nie z nazwy zlecenia.
2. Koncepcja z jednym zdaniem rdzenia i jedną akcją główną, potem trzy kierunki różniące się ideą.
3. Liczby z podglądu to usterki do poprawienia, a obraz arkusza — rzeczy, których liczby nie widzą.
4. Uprawnienia czytane z gotowego pakietu, nie z własnego manifestu.
5. Raport wymienia, czego nie sprawdzono.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/przyklad-dziennik-wizyt.md`
