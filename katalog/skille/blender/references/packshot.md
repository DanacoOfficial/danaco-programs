# Packshot i render produktu – rzemiosło fotografa produktowego

Narzędzie: `scripts/studio-produkt.py` (cyklorama, 3 światła Area, HDRI, kadr automatyczny, DOF,
tryb przezroczysty z cieniem, turntable). Czytaj przy zdjęciach produktu do sklepu, katalogu,
kampanii, na stronę.

## Model mentalny

1. **Skala rzeczywista.** Model w metrach (butelka 0,26 m, zegarek 0,045 m). Od skali zależą: głębia
   ostrości (f/8 przy 0,9 m daje ostry produkt i miękkie tło), wielkość źródeł światła względem
   produktu (miękkość cieni), odbicia HDRI. `--wysokosc` przeskalowuje model z pliku.
2. **Światło opisuje kształt.** Klucz z boku-góry-przodu (45°) buduje bryłę, wypełnienie (25%)
   otwiera cienie, kontra z tyłu (pasek) rysuje krawędź i oddziela od tła. Stosunek klucz:wypełnienie
   4:1 – katalog; 8:1 – dramatycznie; 2:1 – płasko, e-commerce.
3. **Metal i szkło pokazują otoczenie.** HDRI studyjne (`studio_small_08`, `white_studio_02`,
   `ferndale_studio_08`) przy mocy 0,3–0,6 daje odbicia; samo światło Area na metalu = czarne pola.
4. **Tło nie konkuruje.** Cyklorama (bez horyzontu) w barwie neutralnej lub barwie marki przygaszonej;
   produkt jaśniejszy lub bardziej nasycony niż tło.
5. **Ekspozycja na produkt, nie na tło.** Prześwietlenia < 0,5% pikseli; biel tła e-commerce
   dodaj w postprodukcji (tryb przezroczysty + `magick -background white -alpha remove`), nie
   przepalając sceny.

## Liczby z pomiarów (WaterBottle z gltf-sample-assets, 0,26 m)

| Ustawienie | Wynik |
|---|---|
| moc bazowa `STUDIO_E` 900 W/m² | tło 240/255, **36,8% pikseli przepalonych** – blado, produkt bez rysunku |
| 400 | tło 224, 0,40% przepalonych |
| **200 (domyślne)** | tło 209 (zadane #d9d6d0 = 217), 0,16% – złoto butelki z pełnym gradientem |
| podgląd 800×800 / 32 próbki | 6,9 s |
| finał 1600×1600 / 128 próbek, 8 wątków | 95 s, 2,7 GB RAM, szum tła 0,09% |
| przezroczyste 600×600 / 32 | 4,6 s, PNG RGBA z cieniem |
| turntable 24 kl. 480×480 / 16 | 44–45 s (1,9 s/kl.), MP4 35 kB, szew pętli 5,87% ≈ krok sąsiednich klatek 6,06% |

## Wymagania sklepów (typowe – sprawdź regulamin konkretnego)

- Tło czysto białe RGB 255,255,255, produkt zajmuje ~85% dłuższego boku, bez napisów i ramek,
  min. 1000–1600 px na dłuższym boku (zoom), sRGB, JPEG/PNG.
- Przepis: `--przezroczyste --margines 1.18` → `magick alfa.png -background white -alpha remove -alpha off produkt.jpg`;
  cień miękki z shadow catchera zostaje (wygląda naturalniej niż „wycięty” produkt).

## Kadry (ustaw `--kat`, `--elewacja`, `--ogniskowa`)

| Kadr | Parametry | Do czego |
|---|---|---|
| 3/4 (domyślny) | `--kat 25 --elewacja 12` | główne zdjęcie, widać front i bok |
| front | `--kat 0 --elewacja 5` | etykieta, porównania wariantów |
| góra | `--elewacja 60` | zegarki, kosmetyki płaskie, flatlay |
| hero nisko | `--elewacja 3 --ogniskowa 50` | monumentalnie, kampania |
| detal | `--ogniskowa 135 --przyslona 2.8 --margines 0.6` | faktura, logo na produkcie (kadr ciasny) |

Ogniskowa 85–135 mm – brak zniekształceń kształtu; 35–50 mm tylko świadomie (perspektywa).

## Typowe błędy w obrazie

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| blado, tło białe zamiast szarego | za dużo światła | `STUDIO_E` 150–250 albo `--klucz 0.6` |
| metal czarny lub płaski | brak czego odbijać | inne HDRI, `--hdri-moc 0.6`, obróć produkt `--kat` |
| produkt „lewituje” | model z pustą przestrzenią pod siatką / origin | skrypt stawia dół obwiedni na z=0 – sprawdź, czy model nie ma niewidocznych obiektów |
| ucięty kadr | `--margines` za mały przy szerokim produkcie | 1,3–1,5 |
| nieostry przód | f-stop za mały przy bliskim kadrze | `--przyslona 8–11` (detal 2,8–4 świadomie) |
| barwa produktu inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę; przygaś kolor bazowy materiału lub look „AgX - Base Contrast” |
| kamera/światła z pliku psują scenę | glTF z własnymi światłami | skrypt usuwa je przy imporcie |
