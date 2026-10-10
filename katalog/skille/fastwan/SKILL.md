---
name: fastwan
description: "Generuje krótkie ujęcie wideo (do ok. 1–2 s) z opisu po angielsku albo ze zdjęcia startowego modelem FastWan 2.2 TI2V 5B na CPU, bez GPU: 3 kroki próbkowania, CFG 1, wynik WebM 16 kl./s. Zmierzone: 5 klatek 352×640 w 91 s, 384×384 ze zdjęcia w 78 s, 17 klatek ok. 3 min i 23,5 GB RAM. Używaj, gdy zadanie brzmi: ożyw zdjęcie, zrób ujęcie z opisu, krótki ruch do klipu, tło z ruchem do intro, wideo z tekstu. Daje ruch kamery i postaci, nie mówiącą głowę (python-awatar-*), nie dłuższy film (hyperframes, ffmpeg) i nie paralaksę (depthflow)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1129
  program: fastwan
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "2.2 TI2V 5B"
---

# fastwan — krótkie ujęcie z opisu lub zdjęcia na CPU

FastWan to Wan 2.2 TI2V 5B po destylacji: model dyfuzyjny wideo, który zamiast 20–50 kroków robi trzy,
bez prowadzenia CFG. Działa w `sd-cli` (stable-diffusion.cpp, tryb `vid_gen`) na CPU i daje klip, w którym
zmienia się ruch kamery, światło i gest postaci. Czas rośnie z liczbą klatek i pikseli, dlatego praca idzie
od próby 5 klatek do ujęcia docelowego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fastwan` → `sd-cli -M vid_gen` z kompletem modelu, VAE i enkodera tekstu; opcje po poleceniu zastępują domyślne |
| model | `modele/wideo/fastwan2.2-ti2v-5b/FastWan2.2-TI2V-5B-q6_k.gguf`, VAE `wan2.2-ti2v-5b/VAE`, enkoder `enkodery/umt5-xxl-encoder-Q8_0.gguf` |
| domyślnie | 352×640 (pion), 17 klatek (ok. 1 s), sigmy `1.0,0.757,0.522,0.0`, CFG 1, ziarno 42, `-t 16` (zmienna `FASTWAN_WATKI`) |
| wynik | WebM VP8, **16 kl./s** (bez względu na `--fps`), tyle klatek, ile `--video-frames` |
| reguły wymiarów | boki wielokrotnością 32; klatki `4n+1` (5, 9, 13, 17, 21, 25) |
| pamięć | ok. 23,5 GB RAM przy 352×640 i 17 klatkach, ok. 11 GB same wagi — jeden proces naraz |
| ostrzeżenie w logu | `total_steps != custom_sigmas_count - 1, set total_steps to 3` jest zamierzone |

## Koncepcja przed wykonaniem

Ujęcie trwa sekundę, więc niesie jedną myśl: jeden gest, jeden ruch kamery, jedną zmianę światła.

1. **Co się zmienia w ciągu sekundy?** Wybierz jedno: odwraca się głowa, para unosi się z kubka, kamera
   mija krawędź przedmiotu, światło przesuwa się po twarzy. Dwa ruchy naraz model rozmywa.
2. **Trzy kierunki różniące się ideą**, nie wariantami opisu: ruch wnosi znaczenie (spojrzenie w bok
   jako wahanie), ruch odsłania (kamera odkrywa przedmiot), ruch buduje nastrój (powolne światło). Każdy
   kierunek zapisz jednym zdaniem po angielsku w stylu opisu ujęcia.
3. **Zdjęcie startowe czy sam opis?** Zdjęcie wiąże tożsamość, kadr i kolory (`-i`); sam opis daje swobodę,
   ale twarz i dłonie bywają zniekształcone. Do ujęć z konkretną osobą, produktem lub obrazem zaczynaj od zdjęcia.
4. **Test koncepcji:** 5 klatek w docelowych proporcjach, ok. 80–90 s. Obejrzyj siatkę klatek: czy zmienia się to,
   co zaplanowano? Dopiero potem 17 klatek.

Banały do ominięcia: „calm, subtle motion” bez nazwanego ruchu (klatki wyglądają jak to samo zdjęcie), każdy
klip jako najazd na twarz, portret w studiu z rozmytym tłem, prośba o napis lub logo w ujęciu (model nie pisze
tekstu — napis dodaj `ffmpeg`), ręce i szybkie ruchy.

## Pętla pracy: warianty, ocena, wybór, powiększenie

Pierwszy wynik modelu to losowanie. Zamiast niego uczciwa kolejność jest taka:

1. karta ujęcia (`assets/karta-ujecia.yaml`): jedno zdarzenie, dlaczego niesie sens, trzy kierunki;
2. opis po angielsku, a przy konkretnej osobie lub produkcie zdjęcie startowe (najlepiej obraz wybrany wcześniej w `sd-cpp` lub `comfyui`);
3. **trzy warianty w małej rozdzielczości** (ziarna 1 2 3, 352×640, 5 klatek) jednym poleceniem `scripts/warianty.sh`;
4. ocena: `miary.tsv` odsiewa wariant statyczny, rozpadnięty i uszkodzony, a `porownanie.png` obejrzyj narzędziem Read;
5. wybór jednego ziarna z uzasadnieniem w jednym zdaniu;
6. **to samo ziarno i opis** w 17 klatkach i, jeśli zlecenie tego wymaga, w większej rozdzielczości;
7. obróbka (`ffmpeg`: napis, płynność, MP4) i kontrola końcowa.

```bash
bash $SKILL_DIR/scripts/warianty.sh "a ceramic cup on a dark wooden table, thin steam rises slowly, the camera pushes in slightly, warm soft window light from the left" ujecia/kubek - 352 640 5 "1 2 3"
OCENA=1 bash $SKILL_DIR/scripts/warianty.sh "..." ujecia/kubek - 352 640 5 "1 2 3"   # z oceną estetyki środkowej klatki
```

Najmniejsze sensowne wejście to 352×640 (pion) lub 384×384 i 5 klatek: ok. 90 s na wariant. Trzy warianty to kilka minut,
które oszczędzają kilkanaście minut powiększania złego losowania. Reguły oceny: `references/kryteria-jakosci.md`.

## Szybki start

```bash
bash $SKILL_DIR/scripts/ujecie.sh "a ceramic cup on a wooden table, steam rising slowly, soft window light" kubek.webm - 352 640 5
bash $SKILL_DIR/scripts/ujecie.sh "the girl smiles slightly and turns her head to the left" ruch.webm zdjecie.png 384 384 5
bash $SKILL_DIR/scripts/siatka-klatek.sh ruch.webm siatka.png 5
```

Skrypt sprawdza wielokrotności 32 i `4n+1`, uruchamia `fastwan` z `nice` i `timeout`, wypisuje wymiary i liczbę klatek.
Obejrzyj `siatka.png` narzędziem Read: kod wyjścia 0 nie mówi, czy obraz jest dobry.

## Co działa, a co nie (pomiary 10.10.2026)

| Wejście | Czas | Wynik |
|---|---|---|
| opis, 192×320, 5 klatek | 30 s | zniekształcona postać — za mała rozdzielczość |
| opis, 352×640, 5 klatek | 91 s (próbkowanie 14 s, VAE 66 s) | spójny portret, ruch subtelny, miejscami fioletowe plamki światła |
| zdjęcie obrazu, 384×384, 5 klatek | 78 s (próbkowanie 13 s, VAE 51 s) | tożsamość i paleta zachowane, głowa lekko się obraca |
| zdjęcie, 352×640, 17 klatek (02.10.2026) | 185 s, 23,5 GB | spójny ruch osoby, twarz z czasem odpływa od zdjęcia |

Dekodowanie VAE zajmuje większość czasu, więc dla próby zmniejszaj liczbę klatek, nie kroki. Poniżej 320 px
w obu wymiarach nie oceniaj jakości.

## Pułapki

- Opis tylko po angielsku; polski daje przypadkowy obraz.
- Boki spoza wielokrotności 32 i liczba klatek spoza `4n+1` łamią regułę modelu; `ujecie.sh` je odrzuca przed startem.
- Wynik ma 16 kl./s niezależnie od `--fps`; dłuższy czas to więcej klatek, a płynność 30 kl./s daje interpolacja.
- Twarz ze zdjęcia z czasem odpływa; dla dłuższej sceny sklejaj krótkie ujęcia, każde z nowego zdjęcia startowego.
- Zawsze podawaj `-o` ze ścieżką w katalogu projektu; bez niego wynik trafia do bieżącego katalogu.
- Dwa procesy dyfuzyjne naraz kończą się brakiem pamięci; `free -g` przed startem.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| mówiąca głowa, usta pod lektor | `python-awatar-musetalk`, `python-awatar-latentsync`, `python-awatar-ditto` |
| ruch kamery ze zdjęcia z mapą głębi | `depthflow` |
| obraz nieruchomy z opisu | `sd-cpp` |
| animacja tekstu i grafiki, montaż | `hyperframes`, `ffmpeg` |
| płynność 30 kl./s z 16 | interpolacja RIFE w `python-wideo` albo `minterpolate` w `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | kolejność kroków od zlecenia do ujęcia, budżet czasu, decyzje na rozwidleniach |
| `references/kryteria-jakosci.md` | miary i progi odsiewu wariantów, co ocenia wzrok, lista kontrolna przed oddaniem |
| `references/bledy-typowe-agenta.md` | czego agent zwykle nie robi (warianty, miara, ruch w opisie) i jak to naprawić |
| `references/przyklady.md` | rozpracowane próby z tego serwera: opis, warianty, miary, wybór |
| `references/integracje.md` | potok z `sd-cpp`, `comfyui`, `ocena-estetyki`, `python-ocena`, `depthflow`, `ffmpeg`, `hyperframes` |
| `assets/karta-ujecia.yaml` | karta koncepcji ujęcia do wypełnienia przed generowaniem |
| `scripts/warianty.sh` | kilka ziaren w małej rozdzielczości, miary, siatka porównawcza |
| `references/opis-ujecia.md` | pisanie opisu ujęcia po angielsku, ruch kamery, zdjęcie startowe, powtarzalność ziarna, sklejanie ujęć |
| `references/opcje-i-zasoby.md` | opcje `sd-cli` ważne dla wideo, wątki, pamięć, rozmiary, czas, pomiary |
| `references/diagnoza.md` | objaw → przyczyna → naprawa, lista kontrolna przed i po generowaniu |
| `scripts/ujecie.sh` | jedno ujęcie z kontrolą parametrów i wyniku |
| `scripts/siatka-klatek.sh` | siatka klatek do oglądania wyniku |

## Przepisy

### Pomoc i komplet plików modelu

```bash przepis
fastwan -h | head -3
for p in fastwan2.2-ti2v-5b/FastWan2.2-TI2V-5B-q6_k.gguf wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors enkodery/umt5-xxl-encoder-Q8_0.gguf; do
  test -s /danaco-nexus/danaco-programs/modele/wideo/$p && echo "ok $(basename $p)"
done
# oczekiwane: FastWan 2.2 TI2V 5B
# oczekiwane: ok FastWan2.2-TI2V-5B-q6_k.gguf
# oczekiwane: ok umt5-xxl-encoder-Q8_0.gguf
```

### Skrypt odrzuca błędne parametry zanim ruszy model

```bash przepis
(bash $SKILL_DIR/scripts/ujecie.sh test a.webm - 200 320 5 2>&1 || true) | tail -1
(bash $SKILL_DIR/scripts/ujecie.sh test a.webm - 192 320 6 2>&1 || true) | tail -1
(bash $SKILL_DIR/scripts/ujecie.sh test a.webm brak.png 192 320 5 2>&1 || true) | tail -1
# oczekiwane: boki muszą być wielokrotnością 32
# oczekiwane: liczba klatek musi mieć postać 4n+1
# oczekiwane: brak zdjęcia startowego
```

### Ujęcie z opisu: 5 klatek 128×128 jako próba przepływu

```bash przepis
# limit: 600
bash $SKILL_DIR/scripts/ujecie.sh "a red ball rolling on a table" proba.webm - 128 128 5 2>/dev/null
bash $SKILL_DIR/scripts/siatka-klatek.sh proba.webm siatka.png 5
# oczekiwane: vp8,128,128,5
# oczekiwane: klatek 5, w siatce 5
```

### Warianty: jedno ziarno, miary i siatka porównawcza

```bash przepis
# limit: 900
bash $SKILL_DIR/scripts/warianty.sh "a red ball rolling on a table" w - 128 128 5 "1" 2>/dev/null | head -1
test -s w/porownanie.png && echo porownanie-gotowe
awk -F'\t' 'NR>1' w/miary.tsv | wc -l
# oczekiwane: ziarno
# oczekiwane: porownanie-gotowe
# oczekiwane: 1
```

### Siatka klatek z gotowego filmu

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=128x128:r=16:d=1 -c:v libvpx proba.webm
bash $SKILL_DIR/scripts/siatka-klatek.sh proba.webm siatka.png 4
test -s siatka.png && echo siatka-gotowa
# oczekiwane: klatek 16, w siatce 4
# oczekiwane: siatka-gotowa
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `SKILL.md`
