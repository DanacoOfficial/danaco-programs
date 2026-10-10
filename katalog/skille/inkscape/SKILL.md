---
name: inkscape
description: "Trening projektanta znaków i grafiki wektorowej: koncepcja przed rysowaniem (rdzeń, idee, test), konstrukcja geometryczna z relacjami i progami, warianty z planszą i pomiarem w 16 px, potem Inkscape 1.4.3 bez okna i gotowe skrypty: komplet plików logo z jednego SVG (tekst na krzywe, SVG na WWW, PDF, PNG 1x/2x/3x, favicony i .ico z kontrolą jakości), warianty kolorystyczne z kontrolą kontrastu WCAG, wektoryzacja logo z PNG (potrace, paleta marki), PDF do druku w CMYK ze spadem i pomiarem TAC, audyt SVG, eksport obiektów po id. Używaj zawsze, gdy zadanie dotyczy grafiki wektorowej: logo, sygnet, favicon, ikony, plansze SVG, wizytówki i druk z SVG, czyszczenie SVG pod stronę, zamiana tekstu na krzywe, odtworzenie wektora z rastra; samo słowo SVG, logo, favicon albo wektor wystarczy. Szybki render SVG do PNG robi resvg, optymalizację SVG na WWW svgo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0572
  program: inkscape
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.4.3"
---

# inkscape

Inkscape działa tu wyłącznie bez okna, jako silnik edycji i eksportu SVG. Ten pakiet służy do przygotowania logo lub grafiki
wektorowej do użycia (strona, druk, aplikacja, klient): zamiana tekstu na krzywe, przycięcie do rysunku, eksport po id, PDF
wektorowy, favicony, warianty barwne, druk CMYK, odtworzenie wektora z rastra.

Nie używaj Inkscape, gdy wystarczy sam render SVG do PNG (`resvg`, 5 razy szybszy: 0,03 s wobec 0,14 s), optymalizacja
SVG na WWW (`svgo`, po Inkscape), retusz rastrów (`magick`, `gimp`), logo 3D i animacja (`blender`, `lottie-narzedzia`),
wieloetapowa edycja SVG przez agenta (`inkscape-mcp`).

## Zacznij od koncepcji, nie od ścieżki

Model rysuje znak poprawny technicznie i pusty. Przy każdym znaku, sygnecie, ikonie aplikacji i logo przejdź kolejność:
**rdzeń (1 zdanie) → złoża znaczeń → 3-5 idei → test koncepcji → konstrukcja z relacji → 3-4 warianty zmieniające jedną relację →
plansza i pomiar → wybór z uzasadnieniem → potok wydania**. Pierwszy krok pracy wizualnej: `wzorce-przegladaj arkusz -k znak`
(obejrzyj arkusze, nazwij 3 cechy dobrych i 3 banały). Metoda ogólna: skille `myslenie-koncepcyjne`, `budowanie-marki`.
Wzorzec jakości: znak Danaco Nexus (łuk jako „n” i drzwi do Twojej przestrzeni, punkt = Twoja AI w środku okręgu łuku), rozpracowany
w `references/koncepcja-znaku.md` i `references/konstrukcja-i-progi.md`.

Miar znaku nie powtarzamy tutaj: `python-ocena` ma `test-znaku.py` (16 i 32 px, minimalna kreska, kontrast, liczba elementów) i `paleta-cvd.py`
(daltonizm, ΔE); wywołuj je. Zmierzone wnioski zmieniające postępowanie: rysunek 16 px **przerysowuje się na siatce pikseli**, nie pogrubia
(iou_16 0,78 → 0,86); różnice między dobrymi wariantami w pomiarze to szum, wybiera koncepcja.

## Model pracy specjalisty

1. Jeden wzorzec, wiele wyjść. Źródłem prawdy jest jeden SVG z tekstem edytowalnym; krzywe, PNG, PDF, favicony i warianty
   generuje skrypt, nigdy ręka. Zmiana w logo to ponowne uruchomienie skryptu.
2. Plik oddany na zewnątrz nie zależy od niczego: tekst w krzywych, brak fontów, brak odwołań http, `viewBox` obecny,
   strona przycięta do rysunku.
3. Kontrola to pomiar, nie oglądanie: liczba `<text>`, `pdffonts`, wymiary PNG, RMSE przed i po tym samym silnikiem,
   kontrast WCAG, TAC. Oko dopiero na końcu, na planszy podglądu.
4. Logo musi działać w jednym kolorze i w 16 px, inaczej to ilustracja, nie znak (`references/rzemioslo-logo.md`).
5. Inkscape milczy przy błędach: brakujący krój podmienia bez komunikatu, zły id pomija z kodem 0, `--export-margin` ignoruje.
   Każdy eksport kończ sprawdzeniem pliku wynikowego.

## Na tym serwerze

`inkscape` to nakładka `/danaco-nexus/danaco-programs/bin/inkscape` (Inkscape 1.4.3, pakiet systemowy). Zawsze `inkscape WEJ [opcje] -o WYJ`:
bez `-o`, `--export-*` albo `--actions` program próbuje otworzyć okno i wisi, więc w skryptach dawaj też `timeout`.
Ostrzeżenia `PangoFT2FontMap` i `GtkRecentManager` na stderr są nieszkodliwe; oceniaj kod wyjścia i plik (`2>/dev/null`).
Kroje bierze fontconfig (3284 pliki z `/danaco-nexus/danaco-programs/zasoby/kroje`); `fc-match "Nazwa"` musi zwrócić tę samą nazwę.

| Opcja | Działanie |
|---|---|
| `-o PLIK`, `--export-type=png,pdf,svg,eps,ps` | wyjście, kilka typów naraz |
| `-w N`, `-h N`, `--export-dpi=N` | rozmiar PNG (jeden wymiar zachowuje proporcje, oba rozciągają) |
| `-T` (`--export-text-to-path`) | tekst na krzywe (SVG, PDF, EPS; w PNG bez znaczenia) |
| `-l` (`--export-plain-svg`) | SVG bez `inkscape:` i `sodipodi:` |
| `--export-area-drawing` | strona równa rysunkowi (usuwa puste pole, zmienia viewBox) |
| `--export-id=ID --export-id-only` | jeden obiekt bez reszty |
| `--vacuum-defs` | usuwa nieużywane gradienty i filtry z `<defs>` |
| `--query-all`, `--query-id=ID --query-width` | geometria: `id,x,y,w,h` |
| `--actions="a;b:arg;export-do"` | łańcuch operacji w jednym procesie (`references/akcje-i-zaawansowane.md`) |
| `--export-margin` | ignorowane w 1.4.3 (PDF i PNG); margines przez `magick` albo viewBox |

## Przepisy

Pliki wzorcowe leżą w `assets/`: `logo-wzor.svg` (tekst Figtree, gradient, id `sygnet`) i `wizytowka.svg` (85×55 mm, tło do krawędzi).

### Konstrukcja znaku z relacji i kontrola geometrii

```bash przepis
python3 $SKILL_DIR/scripts/konstrukcja-luku.py wy --grubosc 12 --punkt 6.5
inkscape wy/wariant-2-srodek.svg --query-all 2>/dev/null | grep -E '^(path|circle)1'
# oczekiwane: OK
# oczekiwane: path1,23,22,50,53
# oczekiwane: zapisano: wariant-1-prog.svg
```

Relacje (średnica punktu = promień światła łuku, odstęp = promień punktu, noga = oś + 3) dają kod 1, gdy wymiar wyszedł poza 8%.
Wymień figury w skrypcie na własną konstrukcję, relacje zostaw: `references/konstrukcja-i-progi.md`.

### Plansza wariantów z pomiarem w 16 px

```bash przepis
python3 $SKILL_DIR/scripts/konstrukcja-luku.py wy > /dev/null
python-ocena $SKILL_DIR/scripts/plansza-wariantow.py wy/plansza.png $SKILL_DIR/assets/luk-16-na-siatce.svg wy/wariant-2-srodek.svg
# oczekiwane: luk-16-na-siatce.svg	1.91	zalicza
# oczekiwane: wariant-2-srodek.svg	1.88	zalicza
# oczekiwane: plansza: wy/plansza.png
```

Obejrzyj `wy/plansza.png` (Read), potem uruchom `test-znaku.py` z paczki `python-ocena` na tych samych plikach: rysunek 16 px na siatce ma iou_16 0,86 i zalicza, pomniejszony sygnet 0,78 i odpada. Wtedy przerysuj, nie pogrubiaj (`references/warianty-i-ocena.md`).

### Komplet plików logo (najczęstsze zlecenie)

```bash przepis
bash $SKILL_DIR/scripts/zestaw-logo.sh $SKILL_DIR/assets/logo-wzor.svg wy sygnet 240
ls wy
# oczekiwane: WYNIK: wszystkie kontrole przeszły
# oczekiwane: favicon.ico
# oczekiwane: logo-krzywe.svg
```

`ID_SYGNETU` podaj zawsze, gdy logo ma znak: favicon z całego poziomego logo jest nieczytelny. Szerokość CSS to szerokość logo
w nagłówku strony (zwykle 160–280 px). Skrypt kończy się kodem 1, gdy którakolwiek kontrola nie przejdzie; wtedy nie oddawaj plików.
Id sygnetu znajdziesz przez `inkscape logo.svg --query-all`. Wynik i liczby: `references/przyklad-zestaw-logo.md`.

### Warianty barwne z kontrolą kontrastu

```bash przepis
bash $SKILL_DIR/scripts/zestaw-logo.sh $SKILL_DIR/assets/logo-wzor.svg wy sygnet 240 > /dev/null
python3 $SKILL_DIR/scripts/warianty-logo.py wy/logo-krzywe.svg wy/warianty --jasne "#F4F1EA" --ciemne "#1E2A23" --akcent "#2E7D4F" --detal "#FFFFFF"
# oczekiwane: OK  negatyw
# oczekiwane: OK  mono-czarne
# oczekiwane: plansza: wy/warianty/plansza.png
```

`--detal` to barwy elementów wewnątrz znaku (prześwity); bez tego w wersjach jednobarwnych znikają. „SŁABO” (poniżej 3:1) jest sygnałem
dla projektu, nie dla skryptu: zaproponuj korektę barwy z liczbą (`references/przyklad-warianty-kolorystyczne.md`).

### Tekst na krzywe i czysty SVG do przekazania

```bash przepis
inkscape $SKILL_DIR/assets/logo-wzor.svg -T -l --vacuum-defs --export-area-drawing -o wyj.svg 2>/dev/null
/usr/bin/grep -c '<text' wyj.svg || true
/usr/bin/grep -c 'inkscape:' wyj.svg || true
# oczekiwane: 0
```

Jeśli krój nie jest dostępny (`fc-match` zwraca inną nazwę), nie zamieniaj na krzywe: utrwalisz krój zastępczy. Najpierw zdobądź krój.
Dla WWW dodatkowo `svgo --multipass wyj.svg -o wyj-web.svg`.

### Druk: PDF w CMYK ze spadem i pomiarem TAC

```bash przepis
PROFIL=/usr/share/color/icc/ISOcoated_v2_bas.ICC bash $SKILL_DIR/scripts/druk-cmyk.sh $SKILL_DIR/assets/wizytowka.svg wiz.pdf 3
# oczekiwane: fonty:    0
# oczekiwane: TAC max:  272%
# oczekiwane: spad:     zadrukowany
```

Źródło w mm (`viewBox` w mm), tło od −spad. Profil wg papieru: powlekany `ISOcoated_v2_bas.ICC`, niepowlekany `PSO_Uncoated_ISO12647_bas.ICC`.
Czytaj wynik: fonty 0, format = netto + 2 × spad, TAC do 300% (powlekany), „spad zadrukowany”. Progi: `references/druk.md`.

### Audyt SVG przed publikacją lub wgraniem do CMS

```bash przepis
bash $SKILL_DIR/scripts/kontrola-svg.sh $SKILL_DIR/assets/logo-wzor.svg
# oczekiwane: OK     viewBox obecny
# oczekiwane: OSTRZ. 2 elementów <text>
# oczekiwane: WYNIK: bez błędów
```

Wykrywa brak viewBox, `<text>` i brakujące kroje, osadzone rastry, odwołania http, `<script>` i `on*=` (XSS w SVG wgrywanym na stronę), foreignObject,
filtry, śmieci edytorów, nadmiar precyzji.

### Eksport wielu obiektów po id

```bash przepis
bash $SKILL_DIR/scripts/eksport-po-id.sh $SKILL_DIR/assets/logo-wzor.svg wyj 128 '^(sygnet|logotyp)'
# oczekiwane: sygnet → 74x128
# oczekiwane: WYNIK: 2 wyeksportowanych, 0 pominiętych
```

Skrypt pomija id o zerowej geometrii (gradienty z `<defs>`) i raportuje brakujące pliki.

### Klient ma tylko PNG lub JPG logo

Wektoryzacja: `wektoryzuj-kolory.sh logo.png logo.svg '#FFFFFF,#2E7D4F,#1E2A23' 6` (paleta marki z tłem na początku listy, dokładne barwy,
dwa razy mniej ścieżek niż tryb automatyczny) albo `wektoryzuj.sh skan.png znak.svg 55 '#000000' 4` (jedna barwa). Drobny tekst złóż krojem
zamiast wektoryzować, gradienty i cienie odtwórz ręcznie w SVG; zawsze oglądaj `*-porownanie.png`
(`references/przyklad-wektoryzacja-logo-klienta.md`). Sygnet jako jeden kontur (grawer, wycinarka, maska CSS): łańcuch `--actions`
w `references/akcje-i-zaawansowane.md`.

## PNG o zadanym rozmiarze

- Na ekran: `-w` = szerokość CSS razy 1, 2, 3; DPI nie ma znaczenia, liczą się piksele.
- Do druku z rastra: `--export-dpi=300` przy wymiarach SVG w mm (`width="85mm"`).
- Margines: `magick wyj.png -bordercolor none -border 20 wyj-m.png`, bo `--export-margin` nie działa.
- Tło pełne (apple-touch-icon, JPG): `-b "#FFFFFF" -y 1` albo `magick … -background X -alpha remove`.

## Kryteria jakości efektu

| Kryterium | Próg i metoda |
|---|---|
| tekst w plikach oddawanych | 0 `<text>` w SVG, 0 fontów w `pdffonts` |
| wierność po przekształceniach | RMSE poniżej 1% tym samym silnikiem (`resvg` przed i po) |
| SVG na WWW | viewBox jest, poniżej 10 kB dla logo, brak `inkscape:`, `sodipodi:` i skryptów |
| PNG | dokładne wymiary 1x/2x/3x, kanał alfa (`srgba`), sRGB 8 bit |
| favicon | z sygnetu, kwadrat, 16/32/48 w `.ico`; wypełnienie favicon-16 od 15% do 70% pikseli |
| kontrast wariantów | grafika co najmniej 3:1, tekst deskryptora co najmniej 4,5:1 |
| druk | format netto + spad, TAC do 300% (powlekany), tekst od 6 pt, linie od 0,25 pt |

Lista kontrolna przed oddaniem: `fc-match` dla każdego kroju zwraca ten krój; skrypt zakończył się „WYNIK: wszystkie kontrole przeszły”; obejrzana plansza
podglądu; warianty (pozytyw, negatyw, mono czarne i białe, sam sygnet); apple-touch-icon z tłem pełnym; druk PDF CMYK ze spadem i TAC;
nazwy plików małymi literami bez spacji i polskich znaków; klient dostaje też źródło SVG z tekstem edytowalnym.

## Łańcuchy z innymi programami

`svgo` (kompresja SVG po Inkscape), `resvg` (szybki, wierny render i porównania), `magick` (marginesy, dopełnienie do kwadratu, `.ico`, plansze,
`compare`), `potrace` (wektoryzacja), `gs`, `pdfinfo`, `pdffonts`, `pdfimages`, `qpdf` (druk i kontrola PDF), `oxipng` i `pngquant` (kompresja PNG po eksporcie;
`pngquant` jest stratny, nie stosuj go do logo z gradientem bez sprawdzenia), `logo3d` (logo w krzywych jako wejście 3D), `lottie-narzedzia` (animacja
logo rozbitego na warstwy po id), `blender` (makiety).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/konstrukcja-luku.py` | szkielet konstrukcji znaku z relacjami i trzema wariantami położenia punktu |
| `scripts/plansza-wariantow.py` | plansza wariantów 128/64/32/16 px na dwóch tłach i pomiar najcieńszej kreski |
| `scripts/zestaw-logo.sh` | komplet plików logo z jednego SVG z kontrolą |
| `scripts/warianty-logo.py` | warianty barwne logo i kontrast WCAG |
| `scripts/druk-cmyk.sh` | PDF do druku w CMYK ze spadem i pomiarem TAC |
| `scripts/kontrola-svg.sh` | audyt cudzego SVG przed publikacją |
| `scripts/eksport-po-id.sh` | eksport wielu obiektów z planszy lub sprite'u |
| `scripts/wektoryzuj.sh` | wektoryzacja rastra w jednej barwie |
| `scripts/wektoryzuj-kolory.sh` | wektoryzacja rastra z paletą marki |
| `assets/logo-wzor.svg`, `assets/wizytowka.svg` | pliki wzorcowe do prób i przepisów |
| `assets/luk-wariant-1-prog.svg` | wariant 1: punkt na linii stóp, do porównań na planszy |
| `assets/luk-wariant-2-srodek.svg` | wariant 2: punkt w środku okręgu łuku, wzór konstrukcji z relacji |
| `assets/luk-wariant-3-domkniecie.svg` | wariant 3: punkt zastępuje stopę, przykład wariantu odrzuconego z powodem |
| `assets/luk-16-na-siatce.svg` | rysunek 16 px na siatce pikseli jako wzór przerysowania |
| `references/koncepcja-znaku.md` | przed rysowaniem: rdzeń, złoża, idee, test; rozpracowany znak Nexusa i wnioski z galerii |
| `references/konstrukcja-i-progi.md` | siatka, relacje wymiarów, korekta optyczna, rysunek 16 px, tabela progów |
| `references/warianty-i-ocena.md` | jak robić warianty, co oglądać na planszy, tabela decyzji, zmierzone wyniki |
| `references/bledy-typowe-agenta.md` | 14 błędów typowych i lista przed oddaniem |
| `references/potok-wydania.md` | query-all, akcje, krzywe, svgo, PNG/PDF/EPS, odesłania do druku CMYK |
| `references/rzemioslo-logo.md` | projektowanie i ocena logo, paczka dla klienta, favicony |
| `references/druk.md` | CMYK, spady, TAC, profile ICC, pułapki Ghostscripta |
| `references/akcje-i-zaawansowane.md` | łańcuchy `--actions`, PDF wielostronicowe, wybór silnika |
| `references/bledy.md` | gdy wynik jest dziwny albo polecenie kończy się błędem |
| `references/przyklad-zestaw-logo.md` | przebieg kompletu plików logo z liczbami kontroli |
| `references/przyklad-warianty-kolorystyczne.md` | przebieg wariantów barwnych i korekta barwy przy słabym kontraście |
| `references/przyklad-wektoryzacja-logo-klienta.md` | przebieg wektoryzacji logo z PNG klienta |
| `references/przyklad-wizytowka-druk.md` | przebieg wizytówki do druku w CMYK ze spadem i TAC |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `SKILL.md`
