---
skill: synonimy
danaco-id: danaco-id-0455
program: synonimy
plik: references/zrodla-dane-i-licencje.md
temat: "Źródła danych synonimów: Słowosieć 4.2, Wikisłownik, tezaurus OpenOffice, wordfreq i Morfeusz 2; ścieżki, rozmiary, licencje, skala Zipfa"
---

# Źródła danych, skala Zipfa i licencje

## Kiedy czytać ten plik

Czytaj go, gdy trzeba ustalić, skąd pochodzi dany synonim, gdzie leżą dane i co wolno z nich opublikować, jak
interpretować skalę Zipfa i znaczniki rejestru, albo gdy `synonimy` kończy się komunikatem o braku danych. Opis
dotyczy programu `synonimy` w wersji 1.0 (warsztat-copy z 1 października 2026).

## Spis treści

1. Skąd pochodzą synonimy
2. Ścieżki i rozmiary danych
3. Skala Zipfa
4. Rejestr i emocja
5. Licencje i atrybucja
6. Błędy związane z danymi

## 1. Skąd pochodzą synonimy

Program łączy trzy źródła naraz i odmienia wynik do formy słowa z tekstu:

| Źródło | Co daje |
|---|---|
| Słowosieć 4.2 (plWordNet) | znaczenia (synsety) z definicją i przykładem, relacje: synonimy, wyrazy bliskoznaczne, silniejsze i słabsze, antonimy, węższe (hiponimy), szersze (hiperonimy); adnotacja emocji plWordNet-emo |
| Wikisłownik | synonimy, antonimy, kolokacje i związki frazeologiczne z haseł (122 396 haseł polskich), kwalifikatory rejestru |
| tezaurus OpenOffice (mythes-pl) | proste synonimy bez odmiany, często wyrazy silniejsze i bardziej potoczne |
| wordfreq | częstość słów w skali Zipfa |
| Morfeusz 2 (słownik SGJP) | odmiana synonimów do formy słowa z tekstu |

Prosty tezaurus bez odmiany daje program `tezaurus`, a odmianę fraz program `odmiana`.

## 2. Ścieżki i rozmiary danych

- Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`synonimy.py`, biblioteka `copylib/`), środowisko
  `…/warsztat-copy/srodowisko` (uv, Python 3.12, morfeusz2 1.99.15, wordfreq 3.1.1), nakładka `synonimy` w
  `/danaco-nexus/danaco-programs/bin`.
- Dane (`/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane`, tylko do odczytu):
  - `wikislownik.sqlite` (76 MB): 122 396 haseł polskiego Wikisłownika (kolokacje, związki frazeologiczne, synonimy,
    antonimy, wymowa IPA, kwalifikatory);
  - `leksykon.sqlite` (8 MB): ze Słowosieci 4.2 dane o 10 991 jednostkach z adnotacją emocji i 108 011 z kwalifikatorem
    rejestru (pot., książk., specj., urz., daw., posp., wulg.).
- Słowosieć 4.2 (synsety, relacje): `/danaco-nexus/danaco-programs/tresci/tekst-pl/dane/slowosiec-4.2.sqlite`.
- Tezaurus OpenOffice: `/usr/share/mythes/th_pl_PL_v2.*`.

Wszystko działa lokalnie, bez kluczy API i bez wysyłania tekstu poza serwer. Czas zapytania wynosi około 0,3 s.

## 3. Skala Zipfa

Skala Zipfa (wordfreq) mierzy, jak często słowo występuje w polszczyźnie:

| Zipf | Przykład | Znaczenie |
|---|---|---|
| 7 | i, w | najczęstsze |
| 6 | dom, czas | bardzo częste |
| 5 | kawa, oferta | częste |
| 4 | ekspres, rabat | zwykłe |
| 3 | aromatyczny | znane, ale rzadsze |
| poniżej 3 | | rzadkie (znacznik `[rzadkie]`) |
| poniżej 2 | | bardzo rzadkie lub specjalistyczne |

W tekstach dla szerokiego odbiorcy celuj w słowa z Zipf co najmniej 3,5. Słowa poniżej 3 dawaj tylko świadomie:
branżowe, luksusowe, dla efektu. Opcja `--min-zipf N` odrzuca wyrazy rzadsze niż N (domyślnie 2,0; dla tekstów B2C
ustaw 3).

## 4. Rejestr i emocja

Znaczniki rejestru z kwalifikatorów słownikowych: `[pot.]` (potoczny), `[książk.]` (książkowy), `[specj.]`
(specjalistyczny), `[urz.]` (urzędowy), `[daw.]` (dawny), `[posp.]` (pospolity), `[wulg.]` (wulgarny). Znacznik rejestru
pojawia się, gdy występuje on w co najmniej 60% znaczeń słowa. Emocja `[+0.5]` pochodzi z plWordNet-emo i ma skalę od
−1 do +1.

Mapa decyzji: B2C swobodnie dopuszcza `pot.` (kasa, forsa); B2B i finanse wymagają słów neutralnych (środki, kapitał);
luksus używa wyrazów rzadszych, ale nie urzędowych. Opcja `--bez-rejestru "książk.,specj.,daw."` odrzuca wyrazy z podanymi
kwalifikatorami.

## 5. Licencje i atrybucja

| Zasób | Licencja |
|---|---|
| Słowosieć (plWordNet) 4.2, CLARIN-PL, plWordNet-emo | licencja plWordNet, wzorowana na WordNet; użycie komercyjne dozwolone |
| Wikisłownik | CC BY-SA 3.0 (także GFDL) |
| tezaurus mythes-pl | LGPL-2.1 |
| Morfeusz 2 i SGJP | BSD-2-Clause |
| wordfreq | Apache-2.0 (dane CC BY-SA 4.0) |

Przy publikowaniu fragmentów danych słownikowych (definicji, przykładów) podaj źródło. W samych tekstach reklamowych
korzystasz z wiedzy o języku, a nie z utworu, więc atrybucja nie jest wymagana.

## 6. Błędy związane z danymi

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak danych: …sqlite` | brak dostępu do katalogu danych | uprawnienia i ścieżka; zmienna `WARSZTAT_COPY` |
| `brak synonimów dla „…”` | forma nieznana, nazwa własna, literówka | podaj formę podstawową; `--min-zipf 0` |
| synonim bez formy w nawiasie | wyraz wielowyrazowy z tezaurusa albo brak formy w SGJP | odmień ręcznie programem `odmiana` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synonimy` · danaco-id-0455 · plik `references/zrodla-dane-i-licencje.md`
