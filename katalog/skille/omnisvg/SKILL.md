---
name: omnisvg
description: "Zamienia opis po angielsku albo prosty obraz na SVG pisany przez model OmniSVG 1.1 4B na CPU, bez GPU i bez sieci: z jednego wywołania powstaje kilku kandydatów (domyślnie 3) z prymitywami, krzywymi i kolorami. Trzy opisy ikon (dom z czerwonym dachem, niebieska zębatka, znacznik w kole) dały czytelne SVG w 2–3 z 3 kandydatów, w 4 min 18 s razem z wczytaniem modelu i 16 GB pamięci. Używaj do ikon i prostych logo z opisu tekstowego; dokładny obrys obrazu robi vtracer, prosty znak z obrazu starvector."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie omnisvg, CPU, ok. 16 GB RAM; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1303
  program: omnisvg
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "OmniSVG 1.1 4B (Qwen2.5-VL-3B), bfloat16"
---

# omnisvg

`omnisvg` uruchamia `inference.py` OmniSVG 1.1 4B: dekoder SVG zbudowany na Qwen2.5-VL-3B-Instruct (bfloat16). Model nie rysuje pikseli, tylko pisze polecenia ścieżek
(przesunięcie, odcinek, krzywa, łuk) i kolory jako tokeny, więc wynik to czysty wektor z kilkoma kształtami. Zadanie podajesz opisem po angielsku (`-t`) albo obrazem (`-i`).
Model losuje: z trzech kandydatów zwykle dwóch jest użytecznych, a jeden bywa zepsuty, dlatego polecenie zapisuje wszystkich i trzeba je obejrzeć.

## Wywołanie

```bash
omnisvg -t "a simple flat icon of a house with a red roof" -o dom.svg [--kandydaci 3] [--tokeny 1500] [--png]
omnisvg -i znak.png -o znak.svg [--kandydaci 3] [--tokeny 1500] [--png]
```

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `-t` / `-i` | opis po angielsku albo obraz (dokładnie jedno z nich) | wymagane |
| `-o` | plik wynikowy; kandydaci powstają obok jako `dom-1.svg`, `dom-2.svg`, … | wymagane |
| `--kandydaci` | ile poprawnych kandydatów zebrać (model losuje o 4 więcej i odrzuca puste) | 3 |
| `--tokeny` | limit długości SVG w tokenach, 256–2048 | 1500 |
| `--png` | zapisz też render każdego kandydata (`dom-1.png`, …) | wyłączone |

Wynik `-o`: dla opisu pierwszy poprawny kandydat, dla obrazu kandydat najbliższy obrazowi (średnia różnica pikseli). Zmienna `OMNISVG_WATKI` — wątki (domyślnie 16; na współdzielonym serwerze ustaw 8). Kod 1, gdy model nie dał poprawnego SVG; kod 2 przy błędnym wywołaniu.

## Zmierzone (11.10.2026, 8 wątków, serwer obciążony: load 17–29)

Wczytanie modelu ok. 35 s przy każdym wywołaniu, pamięć szczytowa 16,2 GB. Kandydaci 3 (model losuje 7 i zachowuje 3 poprawne):

| Opis | Czas samego losowania | Wynik |
|---|---|---|
| a simple flat icon of a house with a red roof | 117 s | kandydat 1: dom z czerwonym dachem, kominem i dwoma odcieniami ścian; kandydat 3: dom z drzwiami; kandydat 2 zepsuty (granatowy blok) |
| a minimal logo of a blue gear | 93 s | kandydat 1: zębatka z ośmioma zębami i okręgiem, kandydat 2: zębatka odkształcona, kandydat 3: koła bez zębów |
| a circle with a white check mark inside | 21 s | trzy poprawne znaczniki w kole, różne odcienie szarości |

Pojedynczy kandydat (`--kandydaci 1`) dla tego samego opisu domu dał szary kształt litery V bez dachu: przy jednym kandydacie wynik jest loterią.

Obraz na SVG, 3 kandydatów, SSIM renderu 256 px względem wzorca (ocena `scripts/porownaj-z-wzorcem.py`):

| Obraz | omnisvg: czas, SSIM kandydatów, SVG | starvector | vtracer |
|---|---|---|---|
| łuk z kropką (czarny) | 42 s; 0,999, 0,999, 0,999; 2 elementy, 531 B | 0,991 (73 s) | 0,937 (2225 B) |
| znacznik wyboru w kole | 71 s; 0,977, 0,921, 0,974; 1 ścieżka, 425–552 B | 0,945 (129 s) | 0,983 (2268 B) |
| łuk z blokiem u dołu (zielony) | 452 s; 0,599, 0,649, 0,690; 2–4 elementy, 1003–12 550 B | 1,000 (76 s) | 0,985 |
| lista: kółko i trzy belki | 221 s; 0,947, 0,701, 0,866; 5–17 elementów, 1746–5782 B | zepsute (571 s) | 0,965 (4028 B) |
| pełny niebieski kwadrat | 81 s; wszystkie trzy puste (kod 1) | 1,000 (26 s) | 1,000 |

## Kiedy omnisvg, a kiedy sąsiad

| Zadanie | Wybór |
|---|---|
| ikona lub proste logo z opisu po angielsku, bez rysunku wejściowego | **omnisvg** |
| prosty znak z obrazu: jeden kształt (łuk, znacznik) | **omnisvg** (42–71 s) albo `starvector` (73–129 s, 7 GB zamiast 16 GB) |
| znak z kilkoma kształtami (łuk z blokiem, lista) | `starvector` dla dwóch kształtów, `vtracer` dla reszty |
| logo w kolorze z PNG, wierność co do piksela | `vtracer` |
| znak jednokolorowy z najmniejszą liczbą węzłów | `potrace` |
| ilustracja o wielu kształtach | rysunek ręczny w `inkscape` |

## Granice

1. **Opis tylko po angielsku**, krótki i konkretny („a flat icon of …”); słowa „icon”, „logo”, „symbol” wybierają model ikon (z mniejszą liczbą ścieżek), a „scene”, „character”, „house” wybierają model ilustracji (powolniejszy, więcej ścieżek).
2. **Czas zależy od długości SVG:** 21 s do 117 s dla ikon, ilustracja z tysiącem tokenów to kilka minut.
3. **Płótno 200 jednostek**, kolory dobiera model; ustaw dokładne kolory marki po fakcie w `inkscape`.
4. **Napisy nie działają:** model rysuje kształty, nie litery; napis dodaj osobno.
5. **Pamięć 16 GB** i jedno wywołanie naraz: `free -g` przed startem.
6. **Wczytanie** modelu trwa ok. 35 s przy każdym wywołaniu; kilka ikon zleć jednym plikiem opisów (`inference.py` wprost) albo jednym wywołaniem z `--kandydaci`.

## Przepisy

### Przepis 1: ściągawka

```bash przepis
omnisvg --help > pomoc.txt
grep -c 'OMNISVG_WATKI' pomoc.txt
# oczekiwane: 1
```

### Przepis 2: błędne wywołanie

```bash przepis
omnisvg -t "opis" 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: podaj dokladnie jedno z -i albo -t oraz -o
```

### Przepis 3: ikona z opisu, dwóch kandydatów

```bash przepis
# limit: 900
OMNISVG_WATKI=8 nice -n 10 omnisvg -t "a circle with a white check mark inside" -o znak.svg --kandydaci 2 --tokeny 1000 --png 2> dziennik.txt
grep -c '<svg' znak-1.svg znak-2.svg | paste -sd' '
test -s znak.png && echo render-ok
# oczekiwane: znak-1.svg:1 znak-2.svg:1
# oczekiwane: render-ok
```

### Przepis 4: ocena kandydata względem wzorca

```bash przepis
# limit: 900
cp "$SKILL_DIR/assets/przyklad-luk.png" luk.png
OMNISVG_WATKI=8 nice -n 10 omnisvg -i luk.png -o luk.svg --kandydaci 2 --tokeny 1000 2> dziennik.txt
/danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python -I "$SKILL_DIR/scripts/porownaj-z-wzorcem.py" luk.png luk.svg > porownanie.tsv
cut -f1 porownanie.tsv | paste -sd' '
# oczekiwane: plik luk.svg
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/porownaj-z-wzorcem.py` | gdy oceniasz SVG względem obrazu wzorcowego: SSIM, różne piksele, liczba elementów i rozmiar |
| `assets/przyklad-luk.png` | obraz wejściowy przepisu 4 (łuk z kropką) |
| `assets/przyklad-dom.png` | render najlepszego kandydata dla opisu domu z czerwonym dachem (wzorzec jakości) |
| `assets/przyklad-zebatka.png` | render najlepszego kandydata dla opisu niebieskiej zębatki (wzorzec jakości) |
| `references/pomiary-i-granice.md` | gdy chcesz zobaczyć czasy, pamięć, jakość kandydatów i porównanie z vtracer i starvector |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `omnisvg` · danaco-id-1303 · plik `SKILL.md`
