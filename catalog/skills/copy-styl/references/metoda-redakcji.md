---
skill: copy-styl
danaco-id: danaco-id-0384
program: copy-styl
plik: references/metoda-redakcji.md
temat: "Metoda redakcji tekstu sprzedażowego: od uwag copy-styl do nowej wersji i raportu przed/po"
---

# Metoda redakcji

Kiedy czytać ten plik: gdy `copy-styl` wskazał uwagi i trzeba napisać nową wersję tekstu, gdy
klient chce zobaczyć wartość redakcji liczbami albo gdy nie wiadomo, czym zastąpić powtórzenie.

## Od uwag do nowej wersji

Przykład z przepisów paczki (opis biura rachunkowego, ocena 45 → 100):

| Uwaga | Przed | Po | Technika |
|---|---|---|---|
| frazes | „liderem rynku usług księgowych” | „Prowadzimy księgowość 140 firmom z Krakowa” | fakt zamiast przymiotnika |
| frazes | „profesjonalną obsługę na najwyższym poziomie” | „jednego opiekuna, który odbiera telefon” | konkret, który klient sprawdzi |
| urzędowy | „dokonanie zgłoszenia jest możliwe” | „Umów bezpłatną rozmowę” | czasownik w trybie rozkazującym |
| perspektywa | „Nasza firma jest…” | „Ty zajmujesz się klientami” | korzyść klienta w każdym akapicie |
| claim | „najniższe ceny na rynku”, „100% satysfakcji” | usunięte | bez dowodu to ryzyko (`copy-claimy`) |

## Powtórzenia w polszczyźnie

- **zaimek**: „go”, „ją”, „ten model”;
- **elipsa**: pominięcie podmiotu („parzy…, pracuje…”);
- **nazwa własna zamiast pospolitej**: „Aroma 3000” zamiast trzeciego „ekspresu”;
- **synonim kontekstowy**: `synonimy ekspres` (urządzenie, maszyna) — sprawdź rejestr;
- **przebudowa**: dwa zdania w jedno.

Przykład: „Nasz ekspres został zaprojektowany… Ekspres parzy… a ekspres ten jest bardzo cichy”
→ „Zaprojektowaliśmy Aromę 3000 z myślą o porannym pośpiechu: espresso gotowe w 30 sekund,
a pracuje ciszej niż rozmowa.”

## Zasady tekstu sprzedażowego

1. Jedna myśl w zdaniu, średnio 10–15 słów; przeplataj krótkie z dłuższymi.
2. Czasownik zamiast rzeczownika odczasownikowego (dokonać zakupu → kupić).
3. Konkret zamiast przymiotnika (wysoka jakość → stal nierdzewna 304; szybko → w 24 h).
4. „Ty” zamiast „my”; „my” tylko jako dowód („140 firm”).
5. Strona czynna — wiadomo, kto działa.
6. Bez asekuracji („staramy się” → „robimy”; „w miarę możliwości” → termin).
7. Jeden wykrzyknik w wezwaniu albo żaden; wyróżnienie pogrubieniem, nie wersalikami.

## Kolejność redakcji i raport

1. `copy-styl v1.txt --json > styl-v1.json` i `czytelnosc v1.txt --cel b2c --json > czyt-v1.json`.
2. Nowa wersja `v2.txt` według tabeli wyżej.
3. Te same polecenia dla `v2.txt`; porównaj `ocena`, `liczba_uwag`, `fog_pl`.
4. `copy-ton v2.txt --cel …` — styl nie zmienia tonu; ton przesuwają pytania, potoczne zwroty, „Ty”.
5. `copy-sprawdz`, `copy-claimy`, na końcu `typografia-pl` (po wszystkich zmianach treści).

Raport dla klienta to tabela przed/po z plików `--json`: ocena stylu, liczba uwag w kategoriach,
FOG-PL, perspektywa „my”/„Ty” — pokazuje efekt redakcji liczbami, a nie opinią.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-styl` · danaco-id-0384 · plik `references/metoda-redakcji.md`
