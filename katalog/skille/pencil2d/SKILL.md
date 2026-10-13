---
name: pencil2d
description: "Eksportuje projekty animacji poklatkowej Pencil2D (.pclx) do MP4, GIF, APNG, AVI i serii PNG bez okna, a paczka dodatkowo składa projekt z klatek PNG z płynnym ruchem kamery (najazd, przesunięcie, obrót), czyli pozwala zrobić animację ręcznie rysowaną z kodu. Zmierzone: 16 klatek 480×270 do MP4 w 2 s. Używaj przy: projekt pclx od ilustratora do wideo, animacja poklatkowa do GIF lub wideo na stronę, klatki narysowane programem zamień w film z ruchem kamery, webm z przezroczystością. Animację wektorową z interpolacją robi synfig, sklejenie gotowych PNG w film ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1151
  program: pencil2d
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.7.0"
---

# pencil2d — animacja poklatkowa z projektu i z klatek

Pencil2D przechowuje animację rysowaną klatka po klatce: warstwy bitmapowe i wektorowe z klatkami kluczowymi
oraz warstwę kamery. Bez okna służy do eksportu: wczytuje projekt `.pclx` i renderuje go przez wbudowaną kamerę do
pliku. Format `.pclx` to archiwum ZIP z `main.xml` i obrazami PNG, więc skrypt paczki składa go z dowolnych klatek
(rysowanych kodem, z Inkscape, z Blendera) i dodaje ruch kamery, którego nie ma w samych klatkach.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pencil2d` 0.7.0 (pakiet systemowy `/usr/bin/pencil2d`), zawsze `QT_QPA_PLATFORM=offscreen` |
| wywołanie | `pencil2d PROJEKT.pclx -o WYNIK.EXT [--width W --height H] [--start N --end N\|last] [--camera NAZWA] [--transparency]` |
| formaty | `mp4` (H.264 yuv420p), `gif`, `apng`, `avi` (mpeg4) jako jeden plik; `png`, `jpg`, `webp`, `bmp`, `tiff` jako seria `wynik0001.ext`, `wynik0002.ext`… |
| nie działa | `mov` (zapisuje serię PNG `wynik.mov0001.png`); `webm` działa od 12.10.2026 dzięki nakładce `bin/pencil2d` (wynik VP9 yuva420p) |
| rozmiar | bez `--width/--height` rozmiar warstwy kamery projektu; wymiary parzyste (nieparzyste psują MP4) |
| skrypty paczki | `zbuduj-pclx.py` (klatki → projekt), `eksport.sh` (eksport z kontrolą, także webm), `klatki-pilki.py` (klatki próbne) |

## Pułapki, które wyłączają program po cichu

- `pencil2d projekt.pclx --width 160` bez `-o` otwiera interfejs i wisi bez końca; zawsze podawaj `-o`.
- Program pilnuje jednej instancji (`pencil2d-process.lock` w katalogu danych); drugie uruchomienie, także eksport `-o`, otwiera modalne ostrzeżenie i bez ekranu wisi bez końca. Nakładka `bin/pencil2d` daje trybowi wsadowemu (`-o`, `--help`, `--version`) osobny katalog danych, więc eksporty idą równolegle i obok otwartego programu; bezpośrednie `/usr/bin/pencil2d` tej ochrony nie ma.
- Błędny albo nieistniejący projekt kończy się kodem 1 i wypisuje tylko informacje o systemie; sprawdzaj kod i plik wyniku.
- Domyślne PNG ma białe tło także tam, gdzie warstwa jest przezroczysta; alfę zachowuje `--transparency`.
- Eksport `webm` dawał plik 0 bajtów (program woła `ffmpeg` bez kodeka i `-pix_fmt`, a FFmpeg 9 wybiera nieobsługiwany `gbrap`); nakładka `bin/pencil2d` dokłada krótki `ffmpeg` z `-pix_fmt yuva420p` dla wyjścia `.webm`, więc `pencil2d p.pclx -o w.webm` działa. `scripts/eksport.sh … wynik.webm` nadal jest dobry do alfy (`PRZEZROCZYSTOSC=1`) i kontroli wyniku.

## Koncepcja przed wykonaniem

Animacja poklatkowa to ruch rozpisany na rysunki; o jakości decyduje czas i odstępy, nie liczba klatek.

1. **Co się dzieje i po co?** Jedna czynność z początkiem, środkiem i końcem (piłka spada, napis wpada na miejsce).
   Napisz ją jednym zdaniem i podziel na pozy kluczowe: start, skrajna poza, lądowanie, odbicie.
2. **Trzy kierunki różniące się ideą:** ruch fizyczny (grawitacja, ściśnięcie, rozciągnięcie), ruch charakterowy
   (zwlekanie, przesada, przytrzymanie pozy), ruch kamery nad statycznym rysunkiem (najazd, przejazd). Wybierz jeden.
3. **Rytm:** 12 kl./s z rysunkiem na dwie klatki daje 6 pozycji na sekundę; gęściej przy szybkim ruchu, rzadziej i
   z przytrzymaniem przy spokojnym (`references/animacja-poklatkowa.md`).
4. **Test koncepcji:** 8–12 klatek w niskiej rozdzielczości, eksport GIF lub MP4 (ok. 1 s), obejrzenie siatki klatek.

Banały do ominięcia: równe odstępy między pozycjami (ruch jak z metronomu), wszystko na jednej klatce kluczowej,
kamera stojąca w miejscu przy dziesięciu rysunkach, zapętlenie bez zgrania pierwszej i ostatniej pozy.

## Szybki start

```bash
python3 $SKILL_DIR/scripts/klatki-pilki.py klatki --klatek 24
python3 $SKILL_DIR/scripts/zbuduj-pclx.py klatki pilka.pclx --fps 12 --kamera 1:1,24:1.2
bash $SKILL_DIR/scripts/eksport.sh pilka.pclx pilka.mp4
bash $SKILL_DIR/scripts/eksport.sh pilka.pclx nakladka.webm 480 270
```

`eksport.sh` wypisuje kodek, wymiary, liczbę klatek i klatkaż wyniku. Własne klatki: pliki `0001.png`, `0007.png`…
(numer pliku to numer klatki kluczowej, obraz trwa do następnej klatki kluczowej) albo dowolne nazwy PNG numerowane po kolei.

## Ruch kamery

`--kamera KLATKA:SKALA[:DX[:DY[:OBRÓT]]],…` ustawia klatki kluczowe warstwy kamery; Pencil2D interpoluje je płynnie
(sprawdzone: skala 1 → 2 na sześciu klatkach, obrót 45°). `DX > 0` przesuwa obraz w prawo, `DY > 0` w dół.
Kamera nie widzi poza obrazem: przy ruchu ustaw `--widok SZERxWYS` mniejszy niż rozmiar klatek, inaczej odsłoni się
puste (białe) pole. Szczegóły formatu: `references/format-pclx.md`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| animacja wektorowa z interpolacją, sceny `.sif` | `synfig` |
| sklejenie gotowych PNG w film bez projektu | `ffmpeg` |
| ruch kamery ze zdjęcia z głębią | `depthflow` |
| animacja tekstu i grafiki w HTML | `hyperframes` |
| ruch postaci ze zdjęcia | `fastwan` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/format-pclx.md` | struktura archiwum `.pclx`, pola `main.xml`, nazewnictwo klatek, warstwy i kamera |
| `references/animacja-poklatkowa.md` | kierunki ruchu różniące się ideą, rytm i odstępy, przytrzymanie, kryteria oceny |
| `references/eksport-i-diagnoza.md` | formaty i opcje eksportu, przezroczystość, dostawa na stronę, objaw → przyczyna → naprawa |
| `scripts/zbuduj-pclx.py` | złożenie projektu z klatek PNG z kamerą |
| `scripts/eksport.sh` | eksport z kontrolą wyniku, także webm i seria klatek |
| `scripts/klatki-pilki.py` | klatki próbne skaczącej piłki do sprawdzenia całego toru |

## Przepisy

### Wersja i opcje programu

```bash przepis
export QT_QPA_PLATFORM=offscreen
pencil2d --help | grep -E -- '--export|--transparency|--camera' | wc -l
test -x /usr/bin/pencil2d && echo program-na-miejscu
# oczekiwane: 3
# oczekiwane: program-na-miejscu
```

### Klatki, projekt, MP4 i kontrola liczby klatek

```bash przepis
python3 $SKILL_DIR/scripts/klatki-pilki.py klatki --klatek 12 --szer 240 --wys 136 >/dev/null
python3 $SKILL_DIR/scripts/zbuduj-pclx.py klatki pilka.pclx --fps 12
bash $SKILL_DIR/scripts/eksport.sh pilka.pclx pilka.mp4
# oczekiwane: projekt pilka.pclx: 12 klatek kluczowych
# oczekiwane: h264,240,136,12/1,12
```

### Ruch kamery z przytrzymaniem klatki

```bash przepis
mkdir tlo && python3 $SKILL_DIR/scripts/klatki-pilki.py tlo --klatek 1 --szer 320 --wys 180 >/dev/null
python3 $SKILL_DIR/scripts/zbuduj-pclx.py tlo najazd.pclx --widok 160x90 --kamera 1:1,12:2:30:0
bash $SKILL_DIR/scripts/eksport.sh najazd.pclx najazd.gif
# oczekiwane: długość 12 klatek, 160x90
# oczekiwane: gif,160,90
```

### Webm z przezroczystością przez serię PNG

```bash przepis
python3 $SKILL_DIR/scripts/klatki-pilki.py klatki --klatek 4 --szer 128 --wys 72 >/dev/null
python3 $SKILL_DIR/scripts/zbuduj-pclx.py klatki p.pclx >/dev/null
PRZEZROCZYSTOSC=1 bash $SKILL_DIR/scripts/eksport.sh p.pclx p.webm
bash $SKILL_DIR/scripts/eksport.sh p.pclx seria.png 64 36
# oczekiwane: vp9,128,72,12/1,4
# oczekiwane: seria: 4 plików
```

### Błędne dane są odrzucane

```bash przepis
python3 $SKILL_DIR/scripts/klatki-pilki.py klatki --klatek 2 --szer 64 --wys 36 >/dev/null
python3 $SKILL_DIR/scripts/zbuduj-pclx.py klatki p.pclx >/dev/null
(bash $SKILL_DIR/scripts/eksport.sh p.pclx x.mp4 63 35 2>&1 || true) | tail -1
(bash $SKILL_DIR/scripts/eksport.sh p.pclx x.mov 2>&1 || true) | tail -1
(python3 $SKILL_DIR/scripts/zbuduj-pclx.py brak-katalogu x.pclx 2>&1 || true) | tail -1
# oczekiwane: wymiary muszą być parzyste
# oczekiwane: nieobsługiwane rozszerzenie 'mov'
# oczekiwane: brak plików PNG
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pencil2d` · danaco-id-1151 · plik `SKILL.md`
