---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/kryteria-jakosci.md
temat: "Po czym poznać ujęcie dobre i słabe: miary, progi, lista kontrolna przed oddaniem"
---

# Kryteria jakości ujęcia

## Kiedy czytać ten plik

Czytaj przy ocenie wariantów i przed oddaniem ujęcia. Miary maszynowe odsiewają wady oczywiste; wybór między
poprawnymi wariantami robi wzrok na siatce klatek.

## Miary z `warianty.sh`

| Miara | Jak liczona | Próg | Znaczenie |
|---|---|---|---|
| ruch | średnia różnica (0–1, odcienie szarości) między pierwszą a ostatnią klatką | poniżej 0,008 STATYCZNY; powyżej 0,20 ROZPAD; dobre 0,02–0,12 | ujęcie bez ruchu to zdjęcie; powyżej 0,20 zwykle zmienia się cała scena |
| ostrość | wariancja laplasjanu klatki środkowej (×1e4) | porównuj tylko warianty tej samej sceny | niższa niż u pozostałych o połowę: rozmycie lub rozpad kształtu |
| jasność | średnia szarości środkowej klatki | poniżej 0,04 lub powyżej 0,96 USZKODZONY | czarny lub biały kadr |
| dryf od zdjęcia | różnica ostatniej klatki od zdjęcia startowego | większy od 0,25: tożsamość odpłynęła | tylko przy zdjęciu startowym |
| estetyka | `ocena-estetyki` środkowej klatki (`OCENA=1`), skala ok. 1–10 | wyższa z dwóch bliskich ruchem wariantów | względna: różnica poniżej 0,3 nic nie rozstrzyga |

Progi 0,008 i 0,20 są ostrożnymi progami odsiewu ustawionymi wokół jedynego pomiaru dobrego ujęcia (0,076, `przyklady.md`); to nie ocena piękna. Gdy pojawi się ujęcie z wyraźnie innym ruchem, które wzrok uznaje za dobre, przesuń próg i zapisz to w przykładach.

Przeliczenie miar bez ponownego generowania: `ISTNIEJACE=1 OCENA=1 bash scripts/warianty.sh "x" KATALOG - 352 640 5 "1 2 3"`.

## Co ocenia wzrok na siatce klatek

1. **Ruch zgodny z karty ujęcia** — zmienia się to, co zaplanowano, a nie coś innego.
2. **Spójność kształtu** — kubek ma w ostatniej klatce ten sam kształt co w pierwszej; twarz ma dwoje oczu, nos
   i usta na swoich miejscach; dłonie się nie mnożą.
3. **Ciągłość światła i koloru** — brak migotania odcienia między klatkami, brak fioletowych plam.
4. **Kadr** — podmiot nie ucięty, miejsce pod napis (jeśli będzie) wolne.
5. **Stabilność tła** — tło nie „pływa” bardziej niż wynika z ruchu kamery.

## Lista kontrolna przed oddaniem

- wymiary i liczba klatek zgodne z zamówieniem (`ffprobe`);
- werdykt OK w `miary.tsv` dla wybranego ziarna;
- siatka klatek obejrzana, nie tylko policzona;
- ujęcie docelowe powstało z tego samego ziarna i opisu co wariant;
- napis, jeśli jest, dołożony `ffmpeg`, nie wygenerowany modelem;
- plik w katalogu projektu, nie w bieżącym katalogu roboczym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/kryteria-jakosci.md`
