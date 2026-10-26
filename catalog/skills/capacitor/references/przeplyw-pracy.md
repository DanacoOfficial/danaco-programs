---
skill: capacitor
danaco-id: danaco-id-1248
program: capacitor
plik: references/przeplyw-pracy.md
temat: "Od strony web do podpisanego AAB: kolejność kroków, decyzje, kontrole z progami"
---

# Przepływ pracy: strona web w aplikację Android

## Kiedy czytać ten plik

Na początku każdego zlecenia „zrób z tej strony aplikację na Androida”. Model zwykle idzie prostą drogą:
`init`, `add android`, `build`, odda APK debug i uzna zadanie za zakończone. Taki plik się instaluje, ale ma ikonę
domyślną, tekst pod paskiem stanu, zbędne uprawnienia, podpis kluczem debug i nikt nie widział go na ekranie telefonu.
Kolejność poniżej wymusza pomiar i oglądanie tam, gdzie model zgaduje.

## Kolejność

| # | Krok | Wynik | Plik |
|---|---|---|---|
| 0 | decyzja: Capacitor czy inna droga (pięć pytań) | wybór z uzasadnieniem w jednym zdaniu | `wybor-technologii.md` |
| 1 | przegląd wzorców (hook wymaga go przed pracą wizualną) i koncepcja aplikacji: rdzeń, akcja główna, kolor | karta: 3 cechy, 3 banały, akcent, krój | `wyglad-w-aplikacji.md` |
| 2 | zbuduj stronę do `webDir` (nie Capacitor tego robi) | `dist/` albo `www/` z `index.html` | `vite` |
| 3 | `scripts/szkielet-aplikacji.sh KATALOG appId "Nazwa"` albo ręcznie `init`, `npm i`, `add android` | projekt z `android/`, ikonami, minimalnym manifestem | `konfiguracja-i-synchronizacja.md` |
| 4 | dopasuj stronę do telefonu: `viewport-fit=cover`, obszary bezpieczne, tryb ciemny, cele 48 px, wstecz | strona bez usterek | `wyglad-w-aplikacji.md` |
| 5 | podgląd w szerokości telefonu: `scripts/podglad-telefonu.mjs`, obejrzenie arkusza, poprawki do 0 usterek | arkusz PNG, raport | `kontrola-wyniku.md` |
| 6 | wtyczki i uprawnienia: tylko potrzebne; zgody przy użyciu | lista uprawnień uzasadniona | `wtyczki-i-uprawnienia.md` |
| 7 | znak i ikony: `scripts/ikony-z-znaku.mjs`, `capacitor-assets`, obejrzenie `ic_launcher.png` | ikony i ekran startowy z jednego źródła | `ikony-i-ekran-startowy.md` |
| 8 | `scripts/kontrola-projektu.py` | 0 błędów | `kontrola-wyniku.md` |
| 9 | budowa: APK debug do testu, AAB release z podpisem; czas i rozmiar zapisane | tabela pomiarów | `budowa-i-wydanie.md` |
| 10 | `scripts/kontrola-apk.sh` na APK release i `bundletool validate` na AAB | 0 błędów, uprawnienia zgodne | `kontrola-wyniku.md` |
| 11 | test na urządzeniu lub emulatorze, jeśli dostępny; inaczej zapis w raporcie, czego nie sprawdzono | zrzut ekranu z aplikacji | `kontrola-wyniku.md` |

Kroki 4–5 powtarzasz w pętli: zmiana → podgląd → arkusz → poprawka. Pętla kończy się, gdy skrypt podaje 0 usterek,
a na arkuszu widać hierarchię (nagłówek wyraźnie większy od reszty), czytelny kontrast w obu trybach i brak
elementów pod paskami.

## Pętla wariantów (kiedy ekran ma być „dobry”, nie tylko „poprawny”)

1. Zbuduj dwa lub trzy warianty ekranu głównego różniące się **ideą** (inna akcja główna, inna hierarchia),
   nie samym kolorem — np. oś czasu dnia, lista kart, jeden duży „następny krok”.
2. Dla każdego `podglad-telefonu.mjs` — liczba usterek i arkusz.
3. Wybierz wariant, który po 3 sekundach patrzenia pozwala odpowiedzieć na pytanie: „co mam teraz zrobić?”.
4. Dopracuj wybrany: odstępy do siatki 4/8 px, nie więcej niż dwa wagi pisma na ekran, akcent na jednym elemencie.

## Gdzie model najczęściej kończy za wcześnie

| Moment | Typowe zatrzymanie | Wymagane |
|---|---|---|
| po `cap add android` | „projekt gotowy” | ikony własne, manifest, ekran w telefonie |
| po `gradlew assembleDebug` | „APK zbudowany” | `kontrola-apk.sh`, rozmiar i czas w raporcie |
| po podglądzie web | „wygląda dobrze” (bez oglądania PNG) | Read na arkusz i opis, co widać |
| po AAB | „gotowe do sklepu” | podpis kluczem przesyłania, `versionCode` wyższy od poprzedniego |

## Ciężka próba i serwer

Budowa Gradle to ciężka próba: puszczaj ją przez `ciezka-proba.sh` (w pracy zleconej) albo z `nice -n 10`, jedna naraz.
`scripts/buduj.sh` używa `--no-daemon` i `--max-workers=4`, więc po budowie nie zostaje proces Gradle. Pierwsza budowa
na koncie dociąga zależności (kilka minut przy obciążonym serwerze), kolejne trwają 30–60 s. Długą budowę uruchom w tle
i pracuj nad tekstem, nie czekaj bezczynnie. Procesy zatrzymuj po PID (`kill "$PID"`), nigdy po nazwie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capacitor` · danaco-id-1248 · plik `references/przeplyw-pracy.md`
