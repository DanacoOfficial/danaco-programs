---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/integrations.md
temat: "Wpięcie oceny w pętle innych programów: comfyui, sd-cpp, tailwindcss, inkscape i resvg; kontrole z kodami wyjścia; granice wobec ocena-estetyki, ssimulacra2 i butteraugli"
---
# Integracje: ocena w pętlach innych programów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy pracujesz w `comfyui`, `sd-cpp`, `tailwindcss` albo `inkscape` i chcesz, by wynik przeszedł maszynową kontrolę, zanim go pokażesz. Każda pętla ma ten sam kształt:
wygeneruj kilka wariantów, zmierz, popraw jedną rzecz, wybierz; różnią się tylko miary i kod wyjścia, który zatrzymuje pętlę.

## Wspólne zasady

- **Kryteria przed wykonaniem.** Przed pierwszym wariantem zapisz, jakie miary i jakie progi uznajesz za gotowe (`references/evaluation-workflow.md`, krok 0). Progi dobrane po zobaczeniu wyniku są wymówką.
- **Tanio najpierw.** Techniczny odsiew całej serii, zgodność z zamówieniem i miary specjalistyczne tylko dla ocalałych, oko dla finalistów.
- **Kod wyjścia jako kontrola.** Skrypty paczki kończą się kodem 0 (zaliczone), 1 (uwagi albo odpada) lub 2 (błąd użycia); pętla `until` i `&&` wystarczą.
- **Jedna zmiana na iterację.** Skrypt wskazuje wadę; poprawiasz tę wadę i mierzysz ponownie. Dwie iteracje bez poprawy to powrót do koncepcji, nie do ustawień.
- **Jeden ciężki proces naraz.** Modele oceny to ok. 1–4 GB każdy; serwer generowania obrazów trzyma kilkanaście GB. Nie uruchamiaj oceny, gdy serwer komfy właśnie rysuje; poczekaj na koniec serii.

## comfyui

Serię kierunków × ziarna robi `szkice.py` z paczki `comfyui` (pliki `output/NAZWA_sZIARNO_00001_.png`, receptury w `receptury.jsonl`). Potem ocena:

```bash
python-ocena $SKILL_DIR/scripts/ocena-obrazu.py "$COMFYUI_KATALOG"/output/*.png > oceny.tsv; echo "kod=$?"
sort -t$'\t' -k1,1 oceny.tsv | column -t -s$'\t'
python-ocena $SKILL_DIR/scripts/zgodnosc.py opisy.tsv --modele ir,clip > zgodnosc.tsv      # opisy.tsv: plik<TAB>krótki opis po angielsku
```

- Progi techniczne dla obrazów z generatora różnią się od progów dla fotografii (`references/ocena-obrazow.md`): użyj tej tabeli, nie progów zdjęć.
- Opis do zgodności jest **krótki** (jedno zdanie o podmiocie i miejscu), nie cały prompt: ImageReward czyta tylko początek opisu, a „kadr, światło, nastrój” obniżają wynik.
- Wolne pole na napis: `miejsce-na-tekst.py` na wybranym obrazie (`references/mapa-uwagi.md`); gdy żadne okno nie daje kontrastu 4,5, kolejna próba na tym samym ziarnie z jaśniejszym opisem wolnej przestrzeni.
- Kolor marki z generatora nie jest wiarygodny (`references/kolor-i-daltonizm.md`): sprawdź `kolor-marki.py` albo dołóż kolor w `magick`.
- Po wyborze: powiększenie `img2img` i ponowna ocena techniczna, bo powiększenie zmienia statystyki obrazu.

## sd-cpp

Seria ziaren jedną komendą na ziarno, jeden proces dyfuzyjny naraz (parametry modelu: paczka `sd-cpp`):

```bash
for z in 1 2 3 4; do
  sd-cpp "$Z_IMAGE" -p "$OPIS" --cfg-scale 1 --steps 4 -W 512 -H 512 --seed "$z" --diffusion-fa -t 8 -o "warianty/z$z.png"
done
python-ocena $SKILL_DIR/scripts/ocena-obrazu.py warianty/*.png
```

Wariant z werdyktem `odpada` wypada bez dyskusji; z `uwaga` zostaje, jeśli zgodność z opisem jest najwyższa w serii. Modele turbo przy 4 krokach dają obrazy bardziej gładkie niż przy 8:
porównuj warianty tej samej liczby kroków (`references/ocena-obrazow.md`).

## tailwindcss

Zrzuty i pomiary DOM (kontrast APCA/WCAG, przepełnienia, stany) robi `zrzuty-i-pomiar.mjs` paczki `tailwindcss`; ta paczka dokłada pomiary pikselowe i porównanie wariantów:

```bash
node $SKILL_DIR/scripts/zrzut-ramki.mjs file://$PWD/wariant-a/index.html zrzuty/a-1280.png --szer 1280 --wys 800
node $SKILL_DIR/scripts/zrzut-ramki.mjs file://$PWD/wariant-a/index.html zrzuty/a-390.png --szer 390 --wys 844
python-ocena $SKILL_DIR/scripts/ocena-ekranu.py zrzuty/a-1280.png zrzuty/a-390.png && echo "bez uwag"
python-ocena $SKILL_DIR/scripts/regresja-wizualna.py wzorzec/a-1280.png zrzuty/a-1280.png --mapa roznice.png
```

- Warianty sekcji (z `bloki-ui`, własne): zrzut każdego w obu szerokościach, `ocena-ekranu.py` na wszystkich naraz, odpadają warianty z uwagami, spośród reszty wybierasz oczami po `skupienie_uwagi`.
- Po zmianie motywu lub tokenów: `regresja-wizualna.py` pilnuje, że zmieniło się tylko to, co miało.
- Ekran aplikacji ocenia się z `--rodzaj aplikacja`.

## inkscape i resvg

Znak i ikona mają własny test (`references/mark-and-icon.md`):

```bash
python-ocena $SKILL_DIR/scripts/test-znaku.py znak.svg && python-ocena $SKILL_DIR/scripts/test-znaku.py znak.svg --tlo "#0d0f17"
inkscape znak.svg --export-type=png --export-width=512 --export-filename=znak-512.png
python-ocena $SKILL_DIR/scripts/kolor-marki.py znak-512.png "#1f4d3a"
python-ocena $SKILL_DIR/scripts/paleta-cvd.py "#1f4d3a" "#e69f00" "#56b4e9"
```

- Pętla: zmiana w Inkscape, eksport, `test-znaku.py`; kończysz, gdy znak zalicza na jasnym i ciemnym tle, a kolor marki ma ΔE co najmniej poniżej 2.
- Grafika z kolorami niosącymi informację (wykres, diagram): `paleta-cvd.py`, a po poprawce PNG po symulacji (`daltonizm.py`) obejrzany w obu zaburzeniach.

## Granice wobec pokrewnych programów

| Zadanie | Program |
|---|---|
| ranking estetyki katalogu obrazów jednym poleceniem | `ocena-estetyki` |
| jakość pliku po kompresji względem wzorca | `ssimulacra2`, `butteraugli` |
| pomiary DOM strony: kontrast, układ, Lighthouse | `playwright`, `lighthouse`, skrypty `tailwindcss` |
| ocena zgodności z briefem i marką | człowiek, z kartą koncepcji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/integrations.md`
