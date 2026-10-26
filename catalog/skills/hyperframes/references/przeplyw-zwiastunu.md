---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/przeplyw-zwiastunu.md
temat: "Od zlecenia do filmu: koncepcja ruchu, kompozycja, krótkie warianty, ocena klatek, wybór, render pełny"
---

# Przepływ pracy: od zlecenia do filmu

## Kiedy czytać ten plik

Czytaj na początku każdego zlecenia na film dłuższy niż 5 sekund albo taki, w którym o jakości decyduje
pomysł (zwiastun, plansza marki, wideo produktowe, wyjaśnienie). Plik daje kolejność i budżet czasu; wiedza
szczegółowa leży w plikach, do których odsyła.

## Dlaczego warianty krótkie, a nie jeden długi film

Model pisze kompozycję poprawną technicznie za pierwszym razem, ale pierwszy pomysł jest najczęściej banalny.
Pełny 30-sekundowy film kosztuje kilka minut renderu i dużo uwagi, więc agent odruchowo „naprawia” to, co ma,
zamiast porównać kilka idei. Próbka 2–3 s renderuje się w kilkanaście sekund, więc stać Cię na trzy kierunki.
Decyzja o charakterze filmu zapada na próbkach, a nie na gotowej całości.

## Kroki i budżet (zwiastun 30 s)

| Krok | Co robisz | Czas | Wynik |
|---|---|---|---|
| 1. Koncepcja | rdzeń przekazu, bohater ruchu, rytm w sekundach, trzy kierunki różniące się ideą (`koncepcja-ruchu.md`) | 3 min | karta koncepcji w notatkach sesji |
| 2. Budowa | projekt z `assets/zwiastun-30s.html`, `ruch-tytulu.js`, GSAP i czcionka lokalnie; teksty ze zmiennych | 5 min | `index.html` przechodzi `kontrola-projektu.sh` |
| 3. Warianty | kluczowy moment (otwarcie albo tytuł) w 2–3 kierunkach, każdy 2–3 s (`scripts/warianty.sh`) | 2 min | `w-N.mp4`, `arkusz-N.png`, tabela oceny |
| 4. Ocena | obejrzenie każdego arkusza narzędziem Read, potem `ocena-ruchu.py` i `python-ocena` (`ocena-klatek.md`) | 3 min | wybór jednego kierunku z uzasadnieniem w zdaniu |
| 5. Dopracowanie | poprawka jednej wady naraz, ponowny arkusz tylko zmienionego momentu | 5 min | kompozycja pełna |
| 6. Render pełny | `scripts/render.sh projekt wyniki/zwiastun.mp4 -q delivery`, kontrola wyniku (`kontrola-wyniku.md`) | 3–10 min | plik oddany |

Zasada obciążenia: serwer jest współdzielony, więc render próbek i pełny idzie z `nice -n 10` i `-w 2`
(skrypty to robią). Pełny render 30 s uruchom w tle i w tym czasie przygotuj dźwięk (`integracje.md`).

## Decyzje na każdym etapie

- **Po koncepcji:** czy potrafisz opisać film jednym zdaniem bez słów „nowoczesny”, „dynamiczny”, „innowacyjny”?
  Jeśli nie, wróć do pytań o przekaz.
- **Po budowie:** czy kadr końcowy każdej sceny jest czytelny jako nieruchome zdjęcie? Kompozycję najpierw
  buduje się jako stan końcowy, potem się go animuje.
- **Po wariantach:** wybór ma uzasadnienie przez przekaz („tytuł jako uderzenie, bo film jest o decyzji”), a nie
  przez gust („ładniejszy”). Odrzucone kierunki zostają w notatkach: właściciel może wrócić do jednego z nich.
- **Przed pełnym renderem:** film z dźwiękiem planuj od dźwięku. Długość lektora i podkładu ustala czas scen,
  a nie odwrotnie. Zwiastun bez muzyki jest półproduktem: uderzenia obrazu mają trafiać w akcenty podkładu.

## Warianty jako dane

Kierunki jednego momentu (różne `wariant`) renderuje jedno polecenie `--batch`. Warianty całego filmu
(inne teksty, inne wymiary) renderuje się tak samo z pełną kompozycją; przy zleceniu serii zbuduj jedną
kompozycję i dostarcz dane wierszami, zamiast kopiować pliki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/przeplyw-zwiastunu.md`
