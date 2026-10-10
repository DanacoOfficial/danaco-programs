---
name: oslllo-svg-fixer
description: "Zamienia ikony SVG rysowane obrysem (stroke, jak Lucide, Tabler, Feather) na wypełnione kontury (oslllo-svg-fixer 6.0.1): rastruje każdą ikonę i trasuje ją z powrotem do jednej ścieżki z fill-rule evenodd, tak że okrąg z obrysem staje się pierścieniem, a plus z dwóch linii jedną figurą. Używaj zawsze, gdy ikony liniowe mają trafić do fontu ikon (fantasticon), do narzędzia wymagającego wypełnień (nanoemoji, wycinarka, haft, grawer) albo gdy obrys ma się skalować razem z ikoną, także gdy użytkownik nie wymienia programu. Ikony już wypełnione od razu idą do fantasticon lub svg-sprite, samą optymalizację robi svgo, wektoryzację bitmapy potrace."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0587
  program: oslllo-svg-fixer
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "6.0.1"
---

# oslllo-svg-fixer — obrys ikon na wypełnienie

Font ikon i wiele narzędzi produkcyjnych widzą tylko wypełnione kształty: linia z `stroke` ma
w nich zerową szerokość i znika. `oslllo-svg-fixer` rysuje każdą ikonę do bitmapy w zadanej
rozdzielczości i trasuje ją z powrotem do jednej zamkniętej ścieżki, więc wynik wygląda tak samo,
ale składa się z samych wypełnień.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `oslllo-svg-fixer` → nakładka `/danaco-nexus/danaco-programs/bin/oslllo-svg-fixer` (Node, pakiet w `grafika/ikony-eksport/program/node_modules/oslllo-svg-fixer`) |
| wersja | 6.0.1 (`--version`) |
| czas | około 2,5 s dla 3 ikon przy domyślnej rozdzielczości 600 (start przeglądarki rastrującej) |
| kody wyjścia | 0 sukces; 1 brak katalogu docelowego (komunikat `ERR: destination path … does not exist` i ślad stosu) |

Kiedy co innego: ikony już wypełnione — od razu `fantasticon` albo `svg-sprite`; zmniejszenie pliku —
`svgo`; bitmapa do wektora — `potrace`; kontrola reguł zestawu — `svglint`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-s`, `--source` | katalog z SVG albo pojedynczy plik |
| `-d`, `--destination` | katalog wynikowy (nazwy plików bez zmian) |
| `--sd`, `--strict-destination` | `true` (domyślnie): błąd, gdy katalog wynikowy nie istnieje; `false`: program go zakłada |
| `--sp`, `--show-progress` | pasek postępu; w skryptach `--sp false` |
| `--tr`, `--trace-resolution` | rozdzielczość rastra pośredniego, domyślnie 600; wyżej = gładsze łuki, dłużej i większy plik |

## Przepisy

### 1. Katalog ikon liniowych na wypełnienia

Okrąg z obrysem staje się pierścieniem: dwie podścieżki (zewnętrzna i wewnętrzna) z `fill-rule="evenodd"`.

```bash przepis
mkdir -p liniowe wypelnione
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/></svg>' > liniowe/kolo.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>' > liniowe/plus.svg
oslllo-svg-fixer -s liniowe -d wypelnione --sp false > /dev/null
ls wypelnione
grep -o 'stroke="none"' wypelnione/kolo.svg
grep -o 'fill-rule="evenodd"' wypelnione/kolo.svg
echo "podścieżki pierścienia: $(grep -o 'M[0-9]' wypelnione/kolo.svg | wc -l)"
# oczekiwane: kolo.svg
# oczekiwane: stroke="none"
# oczekiwane: fill-rule="evenodd"
# oczekiwane: podścieżki pierścienia: 2
```

### 2. Kolor sterowany z CSS i optymalizacja wyniku

Wynik ma `fill="black"` zapisane na ścieżce, a na `<svg>` zostają stare atrybuty obrysu. Do sprite'a
i SVG inline podmień kolor na `currentColor`, potem przepuść plik przez `svgo` — trasowane współrzędne
mają trzy miejsca po przecinku i zajmują sporo miejsca.

```bash przepis
mkdir -p liniowe wynik
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>' > liniowe/plus.svg
oslllo-svg-fixer -s liniowe -d wynik --sp false > /dev/null
sed -i 's/fill="black"/fill="currentColor"/' wynik/plus.svg
przed=$(wc -c < wynik/plus.svg)
svgo -q wynik/plus.svg -o wynik/plus.min.svg
po=$(wc -c < wynik/plus.min.svg)
[ "$po" -lt "$przed" ] && echo "svgo zmniejszył plik"
grep -o 'fill="currentColor"' wynik/plus.min.svg
# oczekiwane: svgo zmniejszył plik
# oczekiwane: fill="currentColor"
```

### 3. Katalog docelowy: błąd albo automatyczne założenie

```bash przepis
mkdir -p liniowe
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="2"><path d="M4 4l16 16"/></svg>' > liniowe/ukos.svg
kod=0; oslllo-svg-fixer -s liniowe -d brak --sp false > log.txt 2>&1 || kod=$?
grep -o 'destination path brak does not exist' log.txt | sed -n 1p; echo "kod: $kod"
oslllo-svg-fixer -s liniowe -d nowy --sd false --sp false > /dev/null
ls nowy
# oczekiwane: destination path brak does not exist
# oczekiwane: kod: 1
# oczekiwane: ukos.svg
```

### 4. Pojedynczy plik i rozdzielczość trasowania

`-s` przyjmuje też jeden plik. Wyższe `--tr` wygładza łuki kosztem czasu i rozmiaru: dla okręgu 24 px
plik przy 100 miał 872 B, przy 1200 — 1243 B. Proste ikony z odcinków nie zyskują nic.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="2"><circle cx="12" cy="12" r="9"/></svg>' > kolo.svg
oslllo-svg-fixer -s kolo.svg -d niska --sd false --tr 100 --sp false > /dev/null
oslllo-svg-fixer -s kolo.svg -d wysoka --sd false --tr 1200 --sp false > /dev/null
[ "$(wc -c < wysoka/kolo.svg)" -gt "$(wc -c < niska/kolo.svg)" ] && echo "wyższa rozdzielczość: więcej węzłów"
# oczekiwane: wyższa rozdzielczość: więcej węzłów
```

## Kontrola wyniku

- Obejrzyj co najmniej jedną ikonę z łukami po konwersji (`resvg wynik/ikona.svg -w 256 podglad.png`):
  zbyt niskie `--tr` daje kanciaste krzywe, wtedy powtórz tylko te ikony z `--tr 1200`.
- Ikony już wypełnione też są trasowane na nowo (ścieżka się zmienia) — nie przepuszczaj ich bez
  potrzeby, bo tracisz oryginalne, czyste węzły.
- Tekst w ikonie (`<text>`) zamień najpierw na krzywe w edytorze; trasowanie z fontem zastępczym
  zmieni kształt liter.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ikona w sprite'cie zawsze czarna | `fill="black"` na ścieżce | `sed 's/fill="black"/fill="currentColor"/'` (przepis 2) |
| `ERR: destination path … does not exist`, kod 1 | brak katalogu wynikowego | `mkdir -p` albo `--sd false` |
| kody ANSI i pasek w logu | domyślny pasek postępu | `--sp false` |
| plik większy niż źródło | trasowane współrzędne | `svgo` po konwersji |
| postrzępione łuki | niska rozdzielczość rastra | `--tr 1200` dla ikon z krzywymi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oslllo-svg-fixer` · danaco-id-0587 · plik `SKILL.md`
