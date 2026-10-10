---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/przyklad-wektoryzacja-logo-klienta.md
temat: "Przykład 3: klient ma tylko małe PNG – odtworzenie wektora"
---

# Przykład 3: klient ma tylko małe PNG – odtworzenie wektora

## Kiedy czytać ten plik

Czytaj ten plik, gdy klient przysłał logo tylko jako PNG lub JPG i chcesz zobaczyć przebieg wektoryzacji z paletą marki oraz ocenę wyniku.


**Zadanie.** Klient przysłał logo jako PNG 400×133 px (płaskie barwy, białe tło). Potrzebny wektor
do druku.

**Decyzje.**
- Logo płaskie, 3 barwy + tło → `wektoryzuj-kolory.sh` z PALETĄ marki (barwy dokładne). Tryb
  automatyczny (k-średnie, N=4) dał barwy uśrednione z antyaliasingu (#BACDC2, #69967C, #2B583E) –
  do druku bezużyteczne bez ręcznej korekty.
- Biała żyłka = barwa tła → zostaje prześwitem (poprawne dla logo na białym).

**Polecenia.**
```bash
bash $SKILL_DIR/scripts/wektoryzuj-kolory.sh klient.png logo-wektor.svg 4 6                       # automatycznie
bash $SKILL_DIR/scripts/wektoryzuj-kolory.sh klient.png logo-wektor.svg '#FFFFFF,#2E7D4F,#3A3A3A,#1E2A23' 6
```

**Wynik (01.10.2026):**

| Tryb | barwy | SVG | ścieżek | RMSE vs wejście |
|---|---|---|---|---|
| auto N=3 | #9FB8AA #356449 | 27 521 B | 64 | 3,86% |
| auto N=4 | #BACDC2 #69967C #2B583E | 39 010 B | 95 | 3,40% |
| auto N=5 | 4 barwy pośrednie | 55 694 B | 126 | 3,35% |
| paleta marki | #2E7D4F #3A3A3A #1E2A23 | 20 792 B | 46 | 4,02% |

Podgląd: `wektoryzacja-porownanie.png` (lewo wejście, prawo wektor z paletą).

**Ocena.** RMSE nie jest jedyną miarą: auto N=5 ma najniższe RMSE, ale 126 ścieżek i fałszywe barwy
(obwódki z antyaliasingu jako osobne kształty). Paleta marki: 2× mniejszy plik, barwy dokładne,
RMSE 4% wynika z ostrych krawędzi vs rozmyte wejście – to zaleta. Wada widoczna na podglądzie:
deskryptor (drobny tekst) wyszedł grubszy. Profesjonalnie: tekst odtwarza się krojem
(rozpoznany Figtree 500, `fc-match Figtree`) i zamienia na krzywe, wektoryzuje się tylko sygnet.

Jednobarwnie (`wektoryzuj.sh`, skan zaszumiony 960 px): próg 55%, turdsize 2 → 33 ścieżki,
0,71% różnicy pikseli; próg 40% → 7 ścieżek, 0,23% – ale zgubił jasną zieleń i deskryptor
(binaryzacja odcięła jasne barwy). Niska różnica względem binaryzacji ≠ wierność logo: zawsze
oglądaj podgląd.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/przyklad-wektoryzacja-logo-klienta.md`