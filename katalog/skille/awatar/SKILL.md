---
name: awatar
description: "Generuje offline awatary SVG i PNG z dowolnego tekstu (identyfikator, e-mail, imię): 31 stylów DiceBear 9.4.3 (inicjały, notionists, lorelei, identicon, pixel-art i inne), 6 wariantów Boring Avatars w palecie marki i Multiavatar; ten sam tekst daje zawsze ten sam obraz, bez sieci i bez przechowywania plików. Używaj zawsze, gdy aplikacja, makieta albo strona potrzebuje awatara użytkownika bez zdjęcia (konto, komentarze, czat, lista zespołu, opinie), galerii awatarów do danych testowych albo domyślnej grafiki profilu w kolorach marki, także gdy użytkownik mówi tylko „placeholder zdjęcia profilowego”. Zdjęcia prawdziwych osób: zdjecia-szukaj; ikony interfejsu: danaco-ikona."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka /danaco-nexus/danaco-programs/bin/awatar, Node.js, generator w /danaco-nexus/danaco-programs/zasoby/web/awatary/generator); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0539
  program: awatar
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "DiceBear 9.4.3, Boring Avatars 2.0.4"
---

# awatar — awatary z tekstu, offline

`awatar` zamienia tekst (ziarno) w awatar. Ten sam styl i to samo ziarno dają zawsze identyczny
plik, więc awatar użytkownika nie zmienia się między odsłonami i nie trzeba go przechowywać —
można go generować przy budowie strony albo w backendzie. Działa bez sieci.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| awatar konta bez zdjęcia, komentarze, czat, lista uczestników | **awatar** (`initials`, `boring-beam`) |
| sekcja zespołu lub opinii w makiecie, dane testowe | **awatar** (`notionists`, `lorelei`, galeria) |
| prawdziwe zdjęcia osób | `zdjecia-szukaj` |
| ikony interfejsu (użytkownik, profil) | `danaco-ikona` |
| ilustracje postaci do scen (Open Peeps, Humaaans) | kolekcje ilustracji w `zasoby/grafika/ilustracje` |

## Składnia

```
awatar <styl> <ziarno> [-o plik.svg|plik.png] [--rozmiar 128] [--tlo "#hex"|brak]
       [--promien 0-50] [--kolory "#a,#b,#c,#d,#e"] [--opcje '{"flip":true}']
awatar style
awatar galeria <styl> <katalog> [--ziarna "Ada,Jan"] [--liczba 12] [--png]
```

Bez `-o` SVG trafia na standardowe wyjście; PNG powstaje tylko przy rozszerzeniu `.png`
(render przez resvg). `--promien 50` daje koło, `--kolory` to paleta pięciu barw Boring Avatars.

## Style

| Rodzaj | Style |
|---|---|
| litery i geometria | initials, identicon, glass, rings, shapes, icons, thumbs |
| postacie rysowane | lorelei(-neutral), notionists(-neutral), open-peeps, adventurer(-neutral), big-ears(-neutral), big-smile, croodles(-neutral), dylan, micah, miniavs, personas, toon-head, avataaars(-neutral) |
| piksele i roboty | pixel-art(-neutral), bottts(-neutral), fun-emoji |
| abstrakcyjne w palecie marki | boring-marble, boring-beam, boring-pixel, boring-sunset, boring-ring, boring-bauhaus |
| kolorowe postacie z tłem | multiavatar |

Dobór: serwis instytucji i finanse — `initials` (czytelne, poważne); SaaS i konta — `initials`
albo `boring-beam` w palecie marki; opinie i zespół w makiecie — `notionists`, `lorelei`. Style żartobliwe (`fun-emoji`, `bottts`) tylko w produktach o lekkim tonie.

## Przepisy

### 1. Ten sam tekst — ten sam awatar

```bash przepis
awatar notionists jan@firma.pl -o jan.svg
awatar notionists jan@firma.pl | cmp -s - jan.svg && echo identyczny
grep -c 'jan@firma' jan.svg || true
# oczekiwane: identyczny
# oczekiwane: 0
```

Ziarno nie trafia do pliku, ale jest odtwarzalne: kto zna styl i adres, odtworzy awatar. Gdy
awatar ma nie zdradzać, czyj jest, podawaj jako ziarno identyfikator konta albo skrót adresu.

### 2. Inicjały w kolorze marki do PNG

```bash przepis
awatar initials 'Łucja Żak' --tlo '#1a2b6d' --promien 50 -o lz.svg
grep -o '>ŁŻ</text>' lz.svg
awatar initials 'Łucja Żak' --tlo '#1a2b6d' --promien 50 --rozmiar 256 -o lz.png
magick identify -format '%wx%h %[channels]\n' lz.png
# oczekiwane: >ŁŻ</text>
# oczekiwane: 256x256 srgba
```

Inicjały są tekstem SVG — w przeglądarce rysuje je krój systemowy odbiorcy; PNG ma je już
zamienione na piksele, więc wygląda wszędzie tak samo.

### 3. Boring Avatars w palecie marki

```bash przepis
awatar boring-beam konto-42 --kolory '#1a2b6d,#7c5cff,#f59e0b,#e8e6f0,#0b0d14' -o b.svg
grep -qE 'fill="#(1a2b6d|7c5cff|f59e0b|e8e6f0|0b0d14)"' b.svg && echo paleta-marki
# oczekiwane: paleta-marki
```

Paleta musi mieć pięć kolorów; ziarno wybiera z niej tło i kolor twarzy, a oczy i usta wariantu
`boring-beam` zostają czarne (`#000000`). To najprostszy sposób na awatary spójne z identyfikacją.

### 4. Galeria do danych testowych

```bash przepis
awatar galeria lorelei awatary --liczba 6 --png
ls awatary | wc -l
# oczekiwane: 6
```

Bez `--ziarna` galeria używa kolejnych polskich imion jako ziaren i nazw plików.

## Pułapki

- Nieznany styl kończy się kodem 2 (`nieznany styl`); listę daje `awatar style`.
- Półka npm (`zasoby/web-biblioteki`) ma DiceBear 10, który dla tego samego ziarna rysuje inaczej
  niż 9.4.3 w `awatar`. W jednym projekcie trzymaj jedną wersję, inaczej awatary użytkowników
  zmienią się po migracji.
- `--opcje` przyjmuje JSON opcji konkretnego stylu DiceBear (np. `{"flip":true}`); nieznane klucze
  są pomijane bez błędu — sprawdź wynik wzrokowo.
- Multiavatar ma tło wbudowane; `--tlo brak` je usuwa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `awatar` · danaco-id-0539 · plik `SKILL.md`
