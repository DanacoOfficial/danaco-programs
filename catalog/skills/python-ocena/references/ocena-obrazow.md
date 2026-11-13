---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/ocena-obrazow.md
temat: "Ocena zdjęć i obrazów z generatora: miary techniczne, zgodność z opisem, estetyka, ranking serii; progi dla zdjęć i dlaczego nie dla obrazów z generatora; pomiar na seriach z comfyui"
---
# Ocena obrazów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz serię obrazów (z `comfyui`, `sd-cpp`, ze stocku, z aparatu) i trzeba odsiać wady, sprawdzić zgodność z zamówieniem i wybrać najlepszy wariant.
Wynik pomiaru nie zastępuje oglądania obrazu: anatomia, kadr, napisy i artefakty to zadanie oka.

## Trzy pytania, trzy rodzaje miar

| Pytanie | Miary | Skrypt |
|---|---|---|
| czy obraz jest technicznie czysty (ostrość, szum, kompresja, kontrast tonalny) | NIQE, BRISQUE, MUSIQ, CLIP-IQA, rozstęp jasności | `ocena-obrazu.py` |
| czy przedstawia to, co zamówiono | ImageReward, HPSv2.1, CLIP ViT-L/14 | `zgodnosc.py` |
| czy się podoba (estetyka, kompozycja, nastrój) | `v25`, LAION aesthetic | `ocena-estetyki`, `ocena-obrazu.py --dodatkowe laion_aes` |

Każde pytanie ma inną cenę: techniczne miary kosztują sekundy na serię, zgodność i estetyka drugą rodzinę modeli. Wynik jest użyteczny tylko w swojej klasie: nie mieszaj miar w jedną liczbę, dopóki nie wiesz,
co każda znaczy w tej populacji obrazów.

## Zdjęcia i obrazy zbliżone do zdjęć

Progi (zmierzone na 60 zdjęciach i 360 pogorszeniach, `references/progi.md`): NIQE do 6,6, MUSIQ od 54, CLIP-IQA od 0,54, rozstęp jasności od 0,38; werdykt z liczby gorszych miar: 0 dobry,
1 uwaga, 2 i więcej odpada. Reguła odrzuca 95–100% rozmyć, powiększeń, szumu i JPEG-ów i przepuszcza 97% dobrych zdjęć.

```bash
python-ocena $SKILL_DIR/scripts/ocena-obrazu.py zdjecia/*.jpg > oceny.tsv; echo "kod=$?"
column -t -s$'\t' oceny.tsv
```

Obrazy dłuższe niż 640 px są zmniejszane do tego rozmiaru przed pomiarem, bo miary zależą od rozmiaru: ta sama scena ma NIQE 8,6 w 256 px, 3,9 w 640 px i 5,7 po powiększeniu do 1280 px
(8 scen). Obrazy poniżej 480 px mierz ostrożnie; nie powiększaj ich przed pomiarem.

Estetyka (`v25`): zdjęcia dobre mają średnio 6,22 (odchylenie 0,64), po rozmyciu 5 px 4,67, po szumie 4,47, po JPEG jakości 8 4,64; próg 5,4 przepuszcza 90% dobrych. W serii zdjęć tej samej klasy
różnica `v25` poniżej 0,5 jest w granicach rozrzutu klasy (odchylenie 0,64): wybór między takimi wariantami należy do oka.

## Obrazy z generatora: dlaczego inne progi

Progi dla zdjęć opisują populację fotografii z aparatu: ostre, z naturalnym szumem i teksturą. Obraz z generatora ma gładkie gradienty, grain filmowy albo brak szczegółu w tle i dla NIQE, MUSIQ i CLIP-IQA
wygląda jak wada. Zmierzono (10 obrazów Z-Image Turbo, `assets/kalibracja/generowane.tsv`): werdykt z progów zdjęć dał 1 „dobry”, 5 „uwaga”, 4 „odpada”, a jedyny „dobry” obraz nie przedstawiał zamówionej sceny
(ImageReward −1,59). Dobry własny obraz (krzesło w całości, miękkie światło, wolna ściana) dostał „odpada”: NIQE 9,07, CLIP-IQA 0,45. Dlatego:

1. **Nie traktuj werdyktu `ocena-obrazu.py` jako kontroli dla obrazów z generatora.** Używaj liczb do **porównania wariantów tej samej serii** i do wykrycia obrazów uszkodzonych (rozstęp jasności poniżej 0,38,
   obraz jednolity, `kontrola-obrazu.sh` z paczki `comfyui`).
2. **Zgodność z opisem jest pierwszą kontrolą** i działa jak dla zdjęć: obraz spoza zamówienia miał ImageReward −1,59 (strefa niepewna) i CLIP 0,156 (poniżej 0,16), reszta serii od 0,69 do 1,52 i od 0,25. Kontrola „ImageReward powyżej 0”
   odrzuca takie obrazy niezależnie od ich „technicznej czystości”.
3. **Ranking w serii** (`rankinguj-warianty.py`): odchylenia od średniej serii z miar technicznych i podwójnie ważona zgodność. W pomiarze na 8 obrazach ten sam brief
   („a wooden chair in an empty room next to a wall”) skrypt postawił na ostatnim miejscu obraz spoza zamówienia (wynik −1,19 wobec −0,09 dla przedostatniego), choć miary techniczne oceniały go najlepiej.
4. **Oko decyduje o artefaktach**: anatomia, napisy, spójność sceny.
5. Chcesz progów bezwzględnych dla własnego generatora i stylu: skalibruj je (`references/kalibracja.md`, zbiór dobrych wybrany oczami z własnych wyników, słabych z odrzuconych, po co najmniej 10).

## Zgodność z opisem

`zgodnosc.py PARY.tsv` czyta wiersze „plik, opis” i podaje ImageReward, HPSv2.1 i cosinus CLIP (modele po kolei, `--modele ir,hps,clip` zawęża). Pomiar: 60 zdjęć z własnym opisem i z opisem innego zdjęcia (3–6 słów po angielsku):

| Miara | AUC | trafny opis lepszy dla tego samego obrazu | trafne: mediana | nietrafne: mediana | próg niezgodności |
|---|---:|---|---:|---:|---:|
| ImageReward | 0,976 | 58 z 60 | 0,08 | −2,27 | poniżej −2,0 |
| HPSv2.1 | 0,966 | 59 z 60 | 0,23 | 0,14 | poniżej 0,18 |
| CLIP ViT-L/14 | 0,957 | 57 z 60 | 0,22 | 0,10 | poniżej 0,16 |

Co z tego wynika:

- Opis nietrafny odpada pewnie (95% nietrafnych poniżej −1,98 w ImageReward), a trafny często nie osiąga zera: ImageReward ma medianę trafnych 0,08, dziesiąty percentyl −1,40. Dlatego **strefa niepewna** (−2,0 do 0)
  to „rozstrzygnij okiem”, a nie „zgodny”.
- Trzy miary zgadzają się co do kierunku w 57–59 z 60 par; gdy ImageReward i CLIP mówią co innego, obejrzyj obraz.
- Opis ma być **krótki** i opisywać to, co widać (podmiot, miejsce): ImageReward czyta 35 tokenów, CLIP 77, a „kadr, światło, nastrój” z promptu generatora obniżają wynik.
- Opis po angielsku. Zgodność z opisem nie jest zgodnością z ideą (rdzeń marki, przekaz): to sprawdza oko i test koncepcji.

## Ranking serii

Do wyboru jednego wariantu z serii służy `rankinguj-warianty.py`: odchylenia od średniej serii dla miar technicznych i podwójnie ważone dla zgodności z opisem, wynik łączny i dolny kwartyl serii jako „slaby”.

```bash
python-ocena $SKILL_DIR/scripts/rankinguj-warianty.py warianty/*.png --opis "a single birch chair in an empty room" | column -t -s$'\t'
```

Skrypt wymaga co najmniej czterech obrazów, bo odchylenie w serii z trzech to szum. Wynik jest względny: mówi, który wariant jest lepszy od pozostałych, nie czy jest dobry. Tę drugą decyzję podejmuje kontrakt akceptacji
i oko.

## Czego nie mierzą te miary

Anatomii i spójności sceny (dodatkowy palec, krzywe oparcie), poprawności napisów w obrazie, zgodności z marką, ani idei. Obraz z doskonałymi miarami może być płaski i bez przekazu; wtedy wracasz do koncepcji
(`references/evaluation-workflow.md`, krok 0), a nie do kolejnego ziarna.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/ocena-obrazow.md`
