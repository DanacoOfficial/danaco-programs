---
skill: ocena-estetyki
danaco-id: danaco-id-0980
program: ocena-estetyki
plik: references/interpretacja-i-progi.md
temat: "Interpretacja ocen estetyki: skale v25 i laion, zgodność modeli, kalibracja progu, kolejność z metrykami technicznymi, czasy"
---

# Interpretacja ocen i progi

## Kiedy czytać ten plik

Gdy ocena ma zdecydować o odrzuceniu wariantu, gdy modele `v25` i `laion` dają różne wyniki, gdy
trzeba ustalić próg dla materiału marki i przy planowaniu czasu oceny dużego katalogu.

## Skale i zgodność modeli

| Materiał (10.10.2026, 384 px) | v25 | laion |
|---|---|---|
| zdjęcie palmy na tle nieba | 5,82 | 4,97 |
| to samo po rozmyciu i szumie | 2,85–3,26 | 3,59 |

Pomiar 02.10.2026 na materiale bez kompozycji (tekstura proceduralna i grafika z tekstem): v25
3,01 i 3,77, laion 4,37 i 4,17 — modele nie zgodziły się nawet co do kierunku. Zasada: gdy `--model oba`
daje zgodny kierunek, ufaj rankingowi; gdy modele się rozjeżdżają, decyduje człowiek.

## Co mierzy, a czego nie

- Ocena to przewidywana atrakcyjność według danych treningowych (fotografia i sztuka cyfrowa), nie
  poprawność techniczna ani zgodność z briefem — obraz w złej palecie marki może dostać wysoką notę.
- Proste grafiki (logo, płaskie kształty) dostają niskie noty z natury modelu, nie z powodu błędu.
- Oceny są względne: porównuj warianty tego samego materiału; pojedyncza liczba nie mówi, czy obraz
  nadaje się do publikacji.

## Kalibracja progu

Oceń 10–20 grafik zaakceptowanych wcześniej przez klienta i przyjmij najniższy wynik jako próg
odrzucenia dla tej klasy materiału. Kalibrację powtórz dla innego typu treści (zdjęcia produktowe,
ilustracje, banery).

## Kolejność z metrykami technicznymi

Najpierw odsiej wady techniczne względem wzorca (`ssimulacra2` poniżej progu, `butteraugli` powyżej),
dopiero potem oceniaj estetykę pozostałych — model estetyki potrafi wysoko ocenić obraz z realnym,
niezauważonym defektem. Zgodność obrazu z opisem (ImageReward, HPS) i metryki pyiqa liczy `python-ocena`.

## Czas i zasoby

Wywołanie z jednym modelem na 2 obrazach 384 px: ok. 12 s, z czego większość to ładowanie SigLIP;
`--model oba`: ok. 48 s (dwie sieci). Każdy kolejny obraz w tym samym wywołaniu to ułamek sekundy, więc
cały katalog oceniaj jednym poleceniem; `--paczka` zmniejsz przy dużych obrazach, `--watki 4` na
wspólnym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocena-estetyki` · danaco-id-0980 · plik `references/interpretacja-i-progi.md`
