---
skill: depthflow
danaco-id: danaco-id-1128
program: depthflow
plik: references/concept-and-framing.md
temat: "Wybór zdjęcia, ocena mapy głębi, kierunki ruchu i przygotowanie kadru pod paralaksę"
---

# Koncepcja i kadr

## Kiedy czytać ten plik

Czytaj, zanim wybierzesz zdjęcie i ruch, oraz gdy wynik wygląda płasko, rozmazuje krawędzie albo ma smugi po bokach kadru.

## Zdjęcie, które się nadaje

| Dobre | Złe |
|---|---|
| przedmiot lub postać przed tłem w wyraźnym odstępie | płaska grafika, ilustracja bez planów |
| krajobraz z pierwszym planem, środkiem i horyzontem | tekst, zrzuty ekranu, interfejsy |
| wnętrze z korytarzem, schodami, perspektywą | produkt na jednolitym tle bez podłoża (głębia nie ma różnic: ruch to zwykłe przesunięcie) |
| portret z rozmytym tłem | odbicia, szyby, lustro, niebo za gałęziami |

## Mapa głębi: ocena przed renderem

```bash
glebia foto.jpg --16bit -o glebia.png
ffmpeg -nostdin -v error -y -i foto.jpg -i glebia.png -filter_complex "[0:v]scale=640:-1[a];[1:v]scale=640:-1,format=rgb24[b];[a][b]hstack" -frames:v 1 -update 1 obok.png
```

Obejrzyj `obok.png` narzędziem Read. Dobra mapa: pierwszy plan jasny z ostrym konturem, tło ciemne i gładkie.
Wada: ciemne „dziury” w środku obiektu, jasne niebo, poszarpana trawa. W ruchu te miejsca falują. Wada mapy
nie zniknie przy zmianie siły; popraw zdjęcie (przytnij, usuń odbicia) albo wybierz inne.

## Kierunki ruchu różniące się ideą

| Idea | Ruch | Siła | Do czego |
|---|---|---|---|
| ujawnienie planów: przedmiot odsłania się przed tłem | `poziomo` | 0,3 | produkt, wnętrze, hero strony |
| wciągnięcie widza w twarz lub detal | `dolly` | 0,4–0,5 | portret, zwiastun, rozdział |
| spokojne tło pod tekstem | `okrag` | 0,2–0,25 | pętla pod hasłem lub formularzem |
| obrót wokół punktu ostrości | `orbita` | 0,3 | przedmiot w centrum |
| otwarcie albo zamknięcie sceny | `najazd`, `odjazd` | 0,5 | początek i koniec filmu, przejście |

Nie wszystkie zdjęcia znoszą ten sam ruch: portret z bliska zniesie `dolly`, krajobraz — `poziomo`, produkt na
podłożu — `orbita`. Test koncepcji (2 s, 320 px, ta sama siła) pokazuje to w kilka sekund.

## Przygotowanie kadru

- **Proporcje wyniku równe proporcjom zdjęcia.** Gdy zdjęcie 1:1 trafia do kadru 16:9, DepthFlow nie przycina go
  i nie rozciąga, tylko dociąga skrajne piksele w smugi po bokach (sprawdzone na portrecie 1432×1432 w 640×360:
  zdjęcie w środku, rozmyte paski po bokach). Przytnij zdjęcie do proporcji wyniku wcześniej:
  `ffmpeg -nostdin -i foto.jpg -vf "crop=iw:iw*9/16" kadr.jpg`.
- Pion 9:16: zdjęcie pionowe, `-w 1080 -h 1920`, mapa głębi z tego samego zdjęcia.
- Rozdzielczość zdjęcia co najmniej taka jak wyniku; niższą podnieś `realesrgan` przed paralaksą.
- Ciemne zdjęcia przy podglądzie rozjaśnij (`eq=brightness=0.2:gamma=1.6`), aby zobaczyć artefakty krawędzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depthflow` · danaco-id-1128 · plik `references/concept-and-framing.md`
