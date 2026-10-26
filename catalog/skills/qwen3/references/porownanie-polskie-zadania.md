---
skill: qwen3
danaco-id: danaco-id-1278
program: qwen3
plik: references/porownanie-polskie-zadania.md
temat: "Porównanie Qwen3, gpt-oss, Bielika i PLLuM na siedmiu zadaniach po polsku: tempo, pamięć, błędy"
---

# Porównanie czterech modeli na zadaniach po polsku

## Kiedy czytać ten plik

Czytaj, gdy wybierasz model lokalny do zadania po polsku albo chcesz wiedzieć, jakich błędów oczekiwać od `qwen3`, `gpt-oss`, `bielik` i `pllum`. Pomiar jest jednorazowy
(10.10.2026, jedna próbka na zadanie, temperatura 0,3): traktuj go jako wskazówkę, nie ranking; przy ważnym zleceniu uruchom `scripts/porownaj-zadania.py` na własnych zadaniach.

## Warunki

Serwer `llama-server` (`--jinja`, kontekst 4096, 16 wątków) z każdym modelem po kolei, ten sam zestaw `assets/zadania-polskie.json`. Obciążenie serwera w czasie pomiarów wynosiło 20–95
(równolegle pracowały inne sesje), więc bezwzględne tempo jest zaniżone; relacje między modelami są wiarygodne.

| Model | Plik | pp256 (tok/s) | tg64 (tok/s) | Pamięć w szczycie |
|---|---|---|---|---|
| Bielik 11B v3 | Q4_K_M, 6,3 GiB | 70,3 | 3,10 | 11,8 GB |
| PLLuM 12B chat | i1-Q4_K_M, 7,0 GiB | 68,4 | 2,65 | 12,5 GB |
| Qwen3-30B-A3B | Q4_K_M, 17,3 GiB | 101,5 | 12,47 | 31,9 GB |
| gpt-oss-20b | MXFP4, 11,3 GiB | 63,6 | 8,58 | 21,9 GB |

Tempo generowania na zadaniach (tok/s): Bielik 0,8–4,7; PLLuM 1,5–3,8; Qwen3 6,2–10,8; gpt-oss 2,5–8,7 (gpt-oss rozumuje na poziomie low i do limitu liczy też tokeny rozumowania).

## Wyniki na zadaniach

| Zadanie | Bielik | PLLuM | Qwen3 | gpt-oss |
|---|---|---|---|---|
| hasła dla piekarni | trzy dobre hasła | trzy hasła, wstęp „Oto trzy propozycje” | trzy krótkie hasła, bez wstępu | trzy dobre hasła |
| odpowiedź z kontekstu (trzecie pytanie bez odpowiedzi) | poprawnie, „brak informacji” | poprawnie, lecz zbędny pierwszy wiersz „Brak informacji.” | poprawnie | poprawnie |
| ekstrakcja do JSON | poprawne, w ogrodzeniu markdown | poprawne, czysty JSON | liczby dobre, wartości odmienione („hybrydową”) | liczby dobre, w ogrodzeniu, „hybrydowa” |
| korekta tekstu | poprawna | poprawna | zmieniła słowo („uzupełnione”) | poprawna |
| arytmetyka (rabat 15%, reszta) | 14,30 zł | błąd, 41,72 zł | 14,30 zł | 14,30 zł |
| formalny akapit oferty | poprawny, ucięty limitem 260 tokenów | poprawny | źle zrozumiane polecenie: ogłoszenie szkoły | poprawny |
| streszczenie w dwóch zdaniach | poprawne | poprawne, wstęp „Oczywiście” | poprawne | poprawne |

Liczba zadań bez poważnego błędu: Bielik 7, gpt-oss 7, Qwen3 5 (oferta, korekta), PLLuM 5 (arytmetyka, kontekst).

## Wnioski

- Najszybszy jest Qwen3-30B-A3B (około 3,5 raza szybszy od Bielika), ale w polszczyźnie redakcyjnej popełnia więcej pomyłek; mocny w liczbach i krokach rozumowania.
- gpt-oss-20b jest na tym zestawie równie poprawny jak Bielik przy 2 do 3 razy wyższym tempie; zdarzają mu się literówki w znakach diakrytycznych („Wiśla” zamiast „Wisła”).
- Bielik pozostaje wzorem naturalnego języka polskiego i haseł; jest najwolniejszy.
- PLLuM wypada najsłabiej w liczeniu; zostaje do języka urzędowego, gdy styl ma być formalny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qwen3` · danaco-id-1278 · plik `references/porownanie-polskie-zadania.md`
