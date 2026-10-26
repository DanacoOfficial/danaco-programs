---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/przyklady.md
temat: "Rozpracowane próby z tego serwera: karta ujęcia, opis, warianty, miary, ocena wzrokiem, wniosek"
---

# Przykłady z pomiarami

## Kiedy czytać ten plik

Gdy chcesz zobaczyć, jak wygląda pętla warianty → miara → wzrok → wybór na prawdziwych liczbach, albo skalibrować, czego się spodziewać po 5 klatkach 352×640.

## Przykład 1: para nad kubkiem, trzy ziarna (10.10.2026)

**Zlecenie:** tło z ruchem do strony herbaciarni: jedno spokojne ujęcie w pionie.

**Karta ujęcia.** Co się zmienia: para unosi się z kubka, kamera powoli zbliża się o kilka procent. Dlaczego: para to „ciepło i pauza”,
ruch jest wolny, więc ujęcie da się zapętlić pod tekstem. Trzy kierunki: (1) para i najazd (wybrany), (2) światło okienne przesuwa się
po stole, (3) kamera mija krawędź kubka i odsłania stół. Wybrany jest pierwszy, bo ma jeden ruch własny przedmiotu i jeden kamery.

**Opis:** `a ceramic cup on a dark wooden table, thin steam rises slowly from the cup, the camera pushes in slightly, warm soft window light from the left`

**Polecenie** (przez kolejkę ciężkich prób, 8 wątków, serwer mocno obciążony — czasy poniżej są zawyżone wobec 91 s z cichego serwera):

```bash
bash $SKILL_DIR/scripts/warianty.sh "OPIS" ujecia/kubek - 352 640 5 "1 2 3"
```

**Wynik ziarna 1** (obejrzane klatki 1 i 5):

| Miara | Wartość | Odczyt |
|---|---|---|
| ruch (pierwsza vs ostatnia klatka) | 0,076 | w zakresie dobrym 0,02–0,12 |
| ostrość klatki środkowej | 148,7 | do porównania z innymi ziarnami |
| jasność | 0,31 | ciemny kadr, zgodnie z opisem |
| estetyka (`ocena-estetyki`, v25) | 4,73 | skala względna; niska nota typowa dla ziarnistej klatki 352×640 |

**Co zobaczył wzrok.** Smuga pary zmienia kształt między klatką 1 a 5, kadr lekko się zbliża, kształt kubka
i uchwytu trzyma się przez wszystkie klatki. Wady: kubek wyszedł niebieski, nie „ciepły” (kolor porcelany model dobiera sam, opis światła go nie narzuca);
na stole drobna ziarnistość z odbiciami — przy 352×640 to cecha rozdzielczości. Wniosek: ruch i kształt przechodzą, kolor wymaga albo zdjęcia
startowego z ciepłym kubkiem, albo słowa o kolorze przedmiotu w opisie (`a warm brown ceramic cup`).

**Wniosek ogólny z przykładu.** Czas jednego wariantu przy obciążonym serwerze potrafi przekroczyć 5 minut, więc trzy warianty planuj na kwadrans, nie na pięć minut;
miara ruchu od razu odróżnia ujęcie z ruchem (0,076) od statycznego (poniżej 0,008), ale kolor i spójność kształtu ocenia tylko wzrok.

## Przykład 2: ożywienie ilustracji z pomiarów obecnej paczki

Wejście: obraz malarski 384×384, opis zmiany `the girl smiles slightly and turns her head to the left`, 5 klatek, 78 s (próbkowanie 13 s, VAE 51 s).
Wynik: ta sama dziewczyna i paleta, głowa lekko obrócona. Zasada: zdjęcie startowe wiąże tożsamość, więc dla postaci zawsze jest lepsze niż sam opis.
Przy 17 klatkach (352×640, 185 s, 23,5 GB) tożsamość twarzy zaczyna odpływać — dłuższą scenę sklejaj z ujęć, każde z ostatniej klatki poprzedniego.

## Przykład 3: za mała rozdzielczość

Opis portretu 192×320, 5 klatek: 30 s, ale postać zniekształcona — oszczędność 60 s uniemożliwiła ocenę wariantów. Wniosek: nie schodź poniżej 352×640 / 384×384,
nawet w próbie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/przyklady.md`
