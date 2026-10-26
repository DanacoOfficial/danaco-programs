---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/przyklad-przeplyw-od-zlecenia.md
temat: "Rozpracowany przebieg zlecenia od briefu do finału: koncepcja, plan kolejki, seria, maska, powiększenie, ocena; z oznaczeniem, co wykonano i obejrzano, a co zwalidowano serwerem"
---
# Przykład: baner pracowni ceramiki, od zlecenia do finału

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zobaczyć całą drogę w jednym miejscu: które decyzje zapadają przed serwerem, co idzie do kolejki i czym kończysz.
Przy każdym kroku zaznaczono stan: **wykonano i obejrzano** albo **zwalidowano serwerem** (graf przeszedł `przeplyw.py sprawdz`, wykonanie na CPU niezmierzone w tej paczce).

## Zlecenie

Pracownia ceramiki potrzebuje tła sekcji na stronie: obraz szeroki, miejsce na nagłówek po lewej, bez wysyłania zdjęć na zewnątrz. Marka mówi o spokoju i ręcznej pracy.

## 1. Koncepcja (przed serwerem)

Rdzeń: „poranek zaczyna się od kubka”. Trzy kierunki o różnych ideach: (a) kubek i długi cień na ścianie (cisza), (b) ręce w glinie przy kole (praca), (c) rząd kubków na półce w kontrświetle (rytm).
Paleta wspólna: terakota, kość słoniowa, jeden kobalt. Medium: miękkie światło, tynk z fakturą. Wolne pole: lewa połowa kadru. Kryterium: bohater w prawej trzeciej, ściana po lewej bez detalu.
Z galerii (`references/wzorce-galerii.md`): jeden bohater, ograniczona paleta, oddech. Banały wykluczone: neonowy gradient i bohater pośrodku.

## 2. Plan kolejki

Szkice kierunków w 512 × 320, dwa ziarna na kierunek (`assets/plan-kolejki-wzor.jsonl` jako wzór; stan: zwalidowano serwerem):

```bash
python3 "$SKILL_DIR/scripts/przeplyw.py" kolejka plan.jsonl --sucho          # podgląd: ile zadań, jakie podmiany
/danaco-nexus/danaco-projects/przebudowa-katalogu-programow/docs/wznowienie-2026-10-10/ciezka-proba.sh \
  python3 "$SKILL_DIR/scripts/przeplyw.py" kolejka plan.jsonl --port "$PORT" --limit 3600 > receptury.jsonl 2> kolejka.log
```

Generowanie obrazu jest próbą ciężką; w tle, po jednym serwerze, najwyżej osiem generowań w zleceniu. Zadania Z-Image idą pod rząd, żeby model wczytał się raz.

## 3. Oko i miary

Każdy z sześciu szkiców otwierasz w pełnym rozmiarze i zapisujesz zdanie o bohaterze, palecie i wolnym polu. Odpadają szkice, które łamią kontrakt: bohater pośrodku zamiast w prawej trzeciej,
zniekształcone ręce w kierunku (b), detal na lewej połowie. Pozostałym liczysz `zgodnosc.py` i `miejsce-na-tekst.py` (`references/seria-i-ocena.md`) i wybierasz jeden z uzasadnieniem w karcie;
rozstrzyga oko, miary tylko porządkują remisy. Wyniki tej serii nie są częścią paczki: wykonaj ją na własnym zleceniu.

## 4. Poprawka jednej wady: maska

Na parapecie brakuje rośliny, którą zlecenie wymienia. Maska prostokątna w prawej trzeciej, prompt tylko dla obszaru (`references/inpainting-z-maska.md`).
Stan: graf zwalidowano serwerem, wgranie obrazu i maski wykonano; wykonanie próbnika niezmierzone. Po wyniku sprawdzasz brzeg w 100% i zerowe zmiany poza maską.

## 5. Powiększenie: wykonano i obejrzano

Wybrany szkic 512 × 320 idzie do `assets/graf-powiekszanie-model.json` (HAT, `scale_by` 0,5). Próba na zdjęciu 192 × 128: wynik 384 × 256 w 105 s w kolejce z postępem; krawędzie ostrzejsze niż w Lanczosie
(`assets/przyklady/powiekszenie-modelem-kontra-lanczos.jpg`). Dla szkicu z dyfuzji, który po powiększeniu ma plastikową fakturę, następny krok to `img2img` (`references/powiekszanie-i-img2img.md`).

## 6. Finał

Napis „Poranek zaczyna się od kubka” składasz w `magick` lub w HTML nad lewą połową, nie w generatorze. Kontrast tekstu z tłem co najmniej 4,5 (`kontrast-napisu.py`).
Formaty: WebP i AVIF przez `rimage`, kontrola `ssimulacra2`. Karta koncepcji z recepturą (`receptury.jsonl`) trafia do klienta razem z obrazem.

## Czego ten przykład uczy

1. Kolejka i oko służą idei: zanim cokolwiek policzy serwer, są bohater, paleta, medium i wolne pole.
2. Błąd konfiguracji wychodzi w sekundy z `sprawdz` i `node_errors`; błąd treści wychodzi dopiero na obrazie, więc obraz oglądasz zawsze.
3. Powiększenie siecią nie zmienia treści, więc nie niszczy wybranego kadru; zmiana treści to osobny, świadomy krok (maska albo `img2img`).

## Powiązane

`references/parametryzacja-i-kolejka.md`, `references/seria-i-ocena.md`, `references/inpainting-z-maska.md`, `references/powiekszanie-modelem.md`, `references/przyklady.md` (przykłady z planszami szkiców).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/przyklad-przeplyw-od-zlecenia.md`
