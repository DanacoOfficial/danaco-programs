---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do pliku dla drukarni: pytania, kolejność kroków i decyzje na każdym etapie składu"
---

# Przepływ pracy: od zlecenia do pliku dla drukarni

## Kiedy czytać ten plik

Na początku każdego zlecenia druku. Skład jest najtańszy, gdy parametry fizyczne ustalisz przed pierwszą ramką,
a najdroższy, gdy drukarnia odrzuci gotowy plik.

## 1. Ustal parametry fizyczne (zanim cokolwiek ułożysz)

| Pytanie | Dlaczego |
|---|---|
| format po przycięciu (np. 90 × 50 mm, A5, A3) | wszystkie wymiary liczysz od niego |
| liczba stron i sposób łączenia (zszywka, klej, jedna kartka) | strony katalogu i broszury zszywanej są wielokrotnością 4 |
| papier: powlekany czy niepowlekany, gramatura | limit TAC: powlekany 300–330%, niepowlekany 260–280% |
| technologia: offset czy druk cyfrowy | offset: PDF/X i profil; cyfrowy często akceptuje PDF/X-4 |
| wymagania drukarni: profil, wersja PDF/X, spad, znaczniki | domyślnie ISO Coated v2 (FOGRA39), PDF/X-4, spad 3 mm, znaczniki cięcia |
| materiały klienta: logo (wektor?), zdjęcia (piksele?), kroje, teksty | zdjęcie poniżej mm × 11,8 px nie spełni 300 ppi |

Gdy klient nie wie, przyjmij: PDF/X-4, ISO Coated v2 300%, spad 3 mm (plakat od A2: 5 mm), znaczniki cięcia, 300 ppi.
Wizytówka i ulotka: papier powlekany 300–350 g i 115–170 g. Zapisz założenia w odpowiedzi.

## 2. Koncepcja i wzorce

`wzorce-przegladaj arkusz -k druk --arkuszy 3`, obejrzyj, nazwij 3 cechy i 3 banały. Potem jedno zdanie koncepcji
(`koncepcja-i-siatka.md`). Błąd typowy: przejście od razu do układu „tytuł, zdjęcie, tekst, stopka”.

## 3. Dane i kolory

Teksty w JSON (nie w kodzie): jeden plik danych na dokument, dzięki czemu poprawka treści to ponowne uruchomienie.
Paleta marki: 2–3 kolory CMYK w procentach plus czerń tekstu; wartości RGB marki przelicz `transicc`
(`kolor-i-eksport.md`). Zdjęcia sprawdź przed składem: `magick identify -format '%w x %h %[colorspace]' plik`.

## 4. Skład

1. Wzór z `scripts/` albo własny skrypt na `skladlib.py` (`api-i-wzorce.md`).
2. Uruchomienie `sklad.sh`: Xvfb, ścieżki bezwzględne, kod 1 przy wyjątku.
3. Wszystkie dokumenty serii w jednym uruchomieniu (start Scribusa to kilka sekund, skład ułamek).

## 5. Kontrola

`kontrola-wyniku.sh plik.pdf`: preflight (PDF/X, OutputIntent, spad, kroje, ppi, TAC), kroje, ramki, podgląd. Potem obejrzenie:

1. cały układ w 60 dpi: rytm, hierarchia, puste pola, wyrównania;
2. najdrobniejszy tekst w 150 dpi: czytelność, dzielenie, wdowy;
3. krawędzie: czy tło sięga spadu, czy nic ważnego nie leży bliżej niż 3 mm od cięcia (5 mm przy zszywaniu).

Pętla: zmień jedną rzecz, złóż ponownie, porównaj. Nie edytuj pliku wynikowego.

## 6. Oddanie

Plik (PDF/X) i krótka karta: format, spad, profil, wersja PDF/X, liczba stron, uwagi o papierze. Gdy plik ma być
edytowalny przez klienta, osobno `saveDocAs` do `.sla` albo DOCX przez `libreoffice` — to inny produkt niż plik do druku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/przeplyw-pracy.md`
