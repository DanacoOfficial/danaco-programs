---
name: glyphhanger
description: "Zbiera znaki faktycznie użyte na stronie (glyphhanger 6.0.0, Chrome bez okna: tekst z HTML, z JavaScriptu i z CSS content, osobno dla każdej rodziny kroju) i tnie krój TTF lub OTF do podzbioru WOFF2 albo WOFF przez pyftsubset, z gotowym blokiem @font-face i unicode-range; bez przeglądarki tnie też według listy znaków (polskie litery, US_ASCII). Używaj zawsze, gdy trzeba odchudzić kroje na stronie, zrobić krój nagłówków tylko z użytych znaków, wyznaczyć unicode-range do @font-face albo sprawdzić, jakich znaków potrzebuje witryna, także gdy użytkownik nie wymienia programu. Podzbiór o z góry znanym zakresie bez analizy strony robią pyftsubset i hb-subset, szukanie krojów kroje-szukaj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, Chrome headless z /danaco-nexus/danaco-programs/bin/chrome, adresy zdalne wymagają sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0566
  program: glyphhanger
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "6.0.0"
---

# glyphhanger — znaki ze strony i podzbiór kroju

`glyphhanger` otwiera stronę w Chrome bez okna, zbiera punkty kodowe tekstu wyrenderowanego dla
każdej `font-family` i wypisuje je jako `unicode-range`. Z `--subset` przekazuje listę do
`pyftsubset` (fontTools z własnego środowiska programu) i zapisuje `<krój>-subset.woff2` obok kroju
źródłowego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `glyphhanger` → nakładka `/danaco-nexus/danaco-programs/bin/glyphhanger` (Node; ustawia `PUPPETEER_EXECUTABLE_PATH` na Chrome i dokłada `grafika/glyphhanger/srodowisko/bin` z `pyftsubset` do `PATH`) |
| wersja | 6.0.0 |
| czas | około 3 s na lokalny plik HTML (start Chrome), około 2,5 s dla samej listy znaków |
| kroje do prób | `/danaco-nexus/danaco-programs/zasoby/kroje` (np. `Figtree[wght].ttf`) |

Uruchamiaj z `env -u DISPLAY` i `timeout 60`: współdzielony ekran X bywa zawieszony, a Chrome
z odziedziczonym `DISPLAY` potrafi czekać bez końca. Pojedyncze zawieszenie ponów.

Kiedy co innego: zakres znaków znany z góry (łacina z polskimi literami) bez analizy strony — także
`pyftsubset` albo `hb-subset`; dobór kroju — `kroje-szukaj`; podgląd glifów — `hb-view`.

## Opcje

| Opcja | Działanie |
|---|---|
| `plik.html`, `https://…` | strona do analizy (kilka adresów naraz dozwolone) |
| `--string` | znaki zamiast kodów `U+` |
| `--json` | wynik osobno dla każdej rodziny (`"*"` = wszystkie) |
| `--family='Plex,sans-serif'` | tylko wskazane rodziny |
| `--onlyVisible` | pomija tekst niewidoczny (`display:none`) |
| `--whitelist=znaki`, `--US_ASCII` | znaki dodane zawsze; same w sobie wystarczą bez strony i bez Chrome |
| `--subset=krój.ttf --formats=woff2,woff` | cięcie kroju; wynik `krój-subset.woff2` w katalogu kroju |
| `--css` | blok `@font-face` z `unicode-range` (z `--subset` także plik `krój.css`) |
| `--spider`, `--spider-limit=N` | przejście po lokalnych odnośnikach strony (domyślnie 10 adresów) |
| `--timeout` | limit nawigacji jednej strony |

## Przepisy

### 1. Podzbiór łaciński z polskimi literami bez przeglądarki

Dla treści zmiennej (CMS, formularze) bezpieczniejszy jest stały zakres językowy niż znaki jednej
strony.

```bash przepis
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" figtree.ttf
glyphhanger --whitelist="ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”–—" --US_ASCII --subset=figtree.ttf --formats=woff2 > log.txt 2>&1
grep -o 'U+20-7E[^ ]*' log.txt | cut -c1-30
ls figtree-subset.woff2
[ "$(wc -c < figtree-subset.woff2)" -lt 20000 ] && echo "podzbiór poniżej 20 KB"
# oczekiwane: U+20-7E,U+D3,U+F3,U+104-107
# oczekiwane: figtree-subset.woff2
# oczekiwane: podzbiór poniżej 20 KB
```

### 2. Znaki ze strony: JavaScript, CSS content i tekst ukryty

Program widzi tekst dopisany skryptem i `::after { content }`. Tekst ukryty (`display:none`) liczy się,
dopóki nie dodasz `--onlyVisible`.

```bash przepis
# limit: 240
cat > strona.html <<'KONIEC'
<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>
h1{font-family:"Plex"} p{font-family:sans-serif} .ukryty{display:none} h1::after{content:" §"}</style></head>
<body><h1>Zażółć</h1><p>Cena: 120 zł</p><p class="ukryty">QQQ</p>
<script>document.querySelector('p').textContent += ' — nowość';</script></body></html>
KONIEC
env -u DISPLAY timeout 90 glyphhanger ./strona.html --string > wszystkie.txt
env -u DISPLAY timeout 90 glyphhanger ./strona.html --string --onlyVisible > widoczne.txt
grep -q '§' wszystkie.txt && grep -q 'ś' wszystkie.txt && echo "skrypt i content: są"
echo "Q w całości: $(grep -c Q wszystkie.txt), Q w widocznych: $(grep -c Q widoczne.txt || true)"
# oczekiwane: skrypt i content: są
# oczekiwane: Q w całości: 1, Q w widocznych: 0
```

### 3. Krój nagłówków: znaki jednej rodziny, podzbiór i @font-face

`--family` ogranicza analizę do rodziny z CSS strony; `--css` zapisuje gotowy blok obok kroju.
Adres w `src` to ścieżka z wywołania — popraw ją na publiczną ścieżkę strony.

```bash przepis
# limit: 240
cat > strona.html <<'KONIEC'
<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>h1{font-family:"Naglowek"}</style></head>
<body><h1>Zażółć gęślą</h1><p>Zwykły akapit z innym krojem.</p></body></html>
KONIEC
mkdir -p kroje
cp "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" kroje/figtree.ttf
env -u DISPLAY timeout 90 glyphhanger ./strona.html --family=Naglowek --subset=kroje/figtree.ttf --formats=woff2 --css > log.txt 2>&1
ls kroje
grep -o 'font-family: Naglowek' kroje/figtree.css
grep -c 'unicode-range' kroje/figtree.css
# oczekiwane: figtree-subset.woff2
# oczekiwane: font-family: Naglowek
# oczekiwane: 1
```

### 4. Cała witryna

```bash przepis-bez-uruchomienia
# powód: wymaga działającej witryny z podstronami; mechanizm opisany w pomocy programu (--spider)
env -u DISPLAY timeout 600 glyphhanger https://strona-klienta.pl --spider --spider-limit=30 --json > znaki.json
```

## Wybór: podzbiór dokładny czy zakres językowy

| Treść | Wariant | Przykład (Figtree, 62,7 KB TTF) |
|---|---|---|
| stała: logo, nagłówki, landing bez CMS | znaki strony (przepis 3) | 3,7 KB WOFF2 |
| zmienna: CMS, formularze, wyszukiwarka | ASCII + polskie litery (przepis 1) | 14,1 KB WOFF2 |

Dokładny podzbiór przy treści zmiennej kończy się brakującymi literami w nowych tekstach —
przeglądarka podstawi inny krój i powstanie widoczna łata.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program wisi bez wyjścia | Chrome i współdzielony `DISPLAY` | `env -u DISPLAY timeout 60`, ponów |
| brak liter w nowych tekstach | podzbiór z jednej strony | `--whitelist`, `--spider` albo zakres językowy |
| plik wynikowy nie w katalogu roboczym | `-subset` zapisuje obok kroju | kopiuj krój do katalogu projektu przed cięciem |
| `src: url(kroje/…)` w CSS | ścieżka z wywołania | popraw na ścieżkę publiczną |
| `WARNING: FFTM NOT subset` | tabela bez znaczenia dla renderu | ignoruj |
| podzbiór zawiera znaki ukrytego tekstu | domyślnie liczony cały DOM | `--onlyVisible` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glyphhanger` · danaco-id-0566 · plik `SKILL.md`
