---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/common-agent-mistakes.md
temat: "Czego agent zwykle nie robi albo robi źle przy edycji obrazu opisem: zły wybór programu, polecenie po polsku, brak oglądania, ocena miarą zamiast okiem"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Czytaj przed oddaniem wyniku i zawsze wtedy, gdy edycja „jakby zadziałała”, ale coś nie gra. Każdy błąd poniżej jest konkretny: złe zachowanie, dobre zachowanie, powód.

| # | Błąd | Dobrze | Dlaczego |
|---|---|---|---|
| 1 | Polecenie po polsku albo ogólnik („popraw zdjęcie”) | angielskie zdanie: czasownik, obiekt, cecha | kodery tekstu modelu są angielskie; ogólnik nie wskazuje obiektu zmiany |
| 2 | Brak zdania „zostaje” | „keep the jar, the sill and the composition unchanged” z konkretami | bez niego model uznaje cały obraz za materiał do poprawy |
| 3 | Kilka zmian w jednym poleceniu | jedna zmiana na edycję, następne na wyniku | trudniej ocenić, gdy dwie zmiany się plączą; niewłaściwą cofasz tylko razem z dobrą |
| 4 | Od razu finał 512 px / 8 kroków | szkice 256 px / 4 kroki w 2–3 ziarnach, finał z wybranego | finał to 4–8 razy droższy ruch; ziarno decyduje o wyniku mocniej niż liczba kroków |
| 5 | Ten sam wynik w „wariantach” | różne `--seed` (domyślne 42 daje to samo za każdym razem) | nakładka i sd-cli mają stałe ziarno domyślne |
| 6 | Negatywny prompt i CFG 7 „dla jakości” | CFG 1, guidance 2,5; opis tego, co ma być | model destylowany prowadzony guidance; CFG powyżej 1 psuje obraz i podwaja czas |
| 7 | Więcej kroków „dla lepszej jakości” | 8 kroków w finale | pomiar 02.10.2026: 16 kroków dało praktycznie ten sam obraz za 456 s zamiast 240 s |
| 8 | Ocena samą liczbą (np. estetyka) | najpierw oko na planszy i wariantach osobno, potem miara | miara karze rozmycie i szum, nie kontroluje, czy zmiana jest ideą i czy tożsamość została |
| 9 | Brak oglądania pliku (uznanie „kod 0” za sukces) | Read na każdym wybranym PNG; pytania z `quality-criteria.md` | proces kończy się sukcesem także wtedy, gdy zmiana nie zaszła albo dotknęła całego kadru |
| 10 | Edycja zamiast maski, gdy ma zostać reszta co do piksela | `iopaint`, `comfyui` (inpainting) albo nałożenie zmienionego fragmentu `magick` | edycja opisem przelicza cały obraz |
| 11 | Wejście większe niż robocze (np. 4000 px) | najpierw zmniejsz do wielokrotności 16 w proporcjach oryginału | pamięć rośnie z rozmiarem; rozjechane proporcje deformują twarze |
| 12 | Kilka procesów dyfuzyjnych równolegle | jeden naraz, `free -g` przed startem | po 12–14 GB każdy; na zajętym serwerze kończy się to zabiciem procesu |
| 13 | Banał jako „zmiana” (rozmyte biuro, filtr HDR) | koncepcja zmiany z `change-concept.md` | technicznie poprawna edycja bez idei jest wynikiem słabym |
| 14 | Długi napis w poleceniu | krótkie słowo w cudzysłowie, reszta `magick` | model zniekształca litery, zwłaszcza polskie znaki |
| 15 | Wynik bez ziarna i polecenia | karta zmiany z ziarnem, parametrami i oryginałem | bez tego „to samo, ale…” trzeba zaczynać od zera |

## Test przed oddaniem

Odpowiedz na piśmie: czy po minucie patrzenia na oryginał i wynik wskażę, co się zmieniło, i czy jest to ta jedna zmiana, o którą poproszono? Jeśli wskazujesz dwie albo trzy,
edycja ruszyła resztę kadru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/common-agent-mistakes.md`
