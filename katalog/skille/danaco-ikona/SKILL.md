---
name: danaco-ikona
description: "Wstawianie ikon SVG z lokalnego zbioru Iconify (222 zestawy, ponad 412 000 nazw, bez internetu) — wyszukiwanie po angielskiej nazwie, podgląd licencji zestawu i renderowanie pojedynczej ikony jako czysty SVG z ustawialnym rozmiarem i kolorem. Sięgaj po ten skill ZAWSZE, gdy budujesz stronę/aplikację i potrzebujesz konkretnej ikony (strzałka, koszyk, użytkownik, ustawienia, logo marki) — zamiast rysować SVG ręcznie albo pobierać ikonę z internetu."
---

# danaco-ikona — dobór i wstawianie ikon z lokalnego zbioru Iconify

`danaco-ikona` daje dostęp do lokalnego lustra Iconify (`/danaco/programy/zasoby/web/ikony/iconify`):
222 zestawy, 412 503 nazwy z aliasami, każda ikona jako czysty SVG. Samo wyjęcie ikony jest proste.
Trudność leży gdzie indziej: **jeden spójny zestaw na cały produkt, ikona zrozumiała bez podpisu
albo z podpisem, dostępność, licencja**. Tego uczy ten skill.

Sprawdzone 02.10.2026 na danaco-nexus: wszystkie polecenia z przepisów, arkusz porównawczy
`references/arkusz_ikon.sh`, nazwy z tabeli w sekcji 3.

## 1. Polecenia

| Podpolecenie | Do czego |
|---|---|
| `zestawy [--kategoria TEKST]` | wykaz zestawów: prefiks, liczba ikon, licencja SPDX, kategoria, nazwa |
| `szukaj FRAZA [--zestaw P] [--limit N]` | podłańcuchowe szukanie po angielskiej nazwie i aliasie (domyślnie 40 wyników; ostatni wiersz `pokazano N z M`) |
| `svg ZESTAW:NAZWA [--rozmiar N] [--kolor CSS] [--wyjscie PLIK]` | jedna ikona; `--rozmiar` ustawia `width`/`height` (viewBox bez zmian) |
| `indeksuj --wyjscie PLIK` | pełny indeks nazw w TSV (412 503 wiersze, < 1 s) — do własnego `grep`/regex |

Kody wyjścia: 0 — sukces, 2 — brak ikony lub zestawu, z gotową podpowiedzią polecenia
(`danaco-ikona szukaj … --zestaw …`). Każde wywołanie to ok. 20–25 ms (start Pythona).
`--kategoria` dopasowuje dokładny tekst kategorii (`"UI 24px"`, `"Material"`, `"Logos"`).

## 2. Wybór zestawu — decyzja na cały projekt, nie na ikonę

Mieszanie zestawów to najczęstszy błąd: ikony różnią się grubością linii, zaokrągleniem rogów,
siatką i stopniem wypełnienia, co widać od razu w pasku nawigacji. **Wybierz jeden zestaw
podstawowy** i bierz z innego tylko to, czego w nim nie ma (logotypy marek, flagi).

| Zestaw | Ikon | Licencja | Styl | Kiedy |
|---|---|---|---|---|
| `lucide` | 1853 | ISC | obrys 2 px, zaokrąglone końce | domyślny wybór do aplikacji i stron; ten sam zestaw co `lucide-react` w magazynie pnpm |
| `tabler` | 6220 | MIT | obrys 2 px, warianty `-filled` | gdy w lucide brakuje motywu — bardzo bliski styl |
| `ph` (Phosphor) | 9072 | MIT | 6 wariantów: `-thin`, `-light`, zwykły (bez przyrostka), `-bold`, `-fill`, `-duotone` | gdy potrzebna zmiana grubości w jednym stylu (np. aktywna zakładka `-fill`) |
| `material-symbols` | 15717 | Apache-2.0 | wypełnione; `-outline`, `-rounded`, `-sharp` | produkty w stylu Material/Android |
| `mdi` | 7447 | Apache-2.0 | wypełnione, gęste | panele techniczne; bardzo dużo motywów branżowych |
| `heroicons` | 1288 | MIT | obrys 1,5 px | strony w stylu Tailwind UI |
| `simple-icons` | 3461 | CC0-1.0 | jednobarwne logotypy marek | logotypy w stopce, przyciski „zaloguj przez” |
| `logos` | 1935 | CC0-1.0 | wielobarwne logotypy | logotypy w oryginalnych kolorach (koloru nie da się zmienić) |

Licencje w całym zbiorze (policzone z `zestawy`): 103 × MIT, 51 × CC-BY-4.0, 30 × Apache-2.0,
10 × CC0-1.0, 7 × OFL-1.1, 6 × CC-BY-SA-4.0, pojedyncze GPL-2.0/3.0, MPL-2.0 i **jeden
CC-BY-NC-SA-4.0 (`cbi`, niekomercyjny)**. Decyzja:
- MIT/ISC/Apache/CC0 — wolno w produkcie klienta bez warunków (zachowaj informację o licencji
  w pliku licencji projektu, nie przy ikonie).
- CC-BY / CC-BY-SA (np. `solar`, `arcticons`) — wymagają przypisania autora w materiale; w aplikacji
  klienta zwykle niewygodne, więc wybierz zestaw MIT o podobnym stylu.
- GPL — nie wstawiaj do zamkniętego produktu klienta.
- `cbi` — nigdy w materiale komercyjnym.

## 3. Dobór konkretnej ikony

**Szukaj po angielsku i znaczeniem z konwencji UI, nie dosłownym tłumaczeniem.** `szukaj strzalka`
→ 0 wyników z komunikatem „nazwy ikon są po angielsku”; `szukaj dom` → `file-icons:dom`,
`lucide:dome`, `material-symbols:domain` — przypadkowe podłańcuchy. Zawsze przejrzyj kilka
pierwszych wyników i obejrzyj je (arkusz, przepis 2), zanim wybierzesz.

Słownik najczęstszych funkcji (wszystkie nazwy `lucide` sprawdzone 02.10.2026):

| Funkcja w interfejsie | lucide | Uwaga |
|---|---|---|
| strona główna | `house` (alias `home`) | |
| konto, profil / zespół | `user` / `users` | |
| ustawienia | `settings` | koło zębate — nie „narzędzia” (`wrench`) |
| szukaj / filtruj | `search` / `filter` | |
| powiadomienia | `bell` | |
| koszyk / płatność / paragon | `shopping-cart` / `credit-card` / `receipt` | |
| dostawa / przesyłka | `truck` / `package` | |
| usuń / edytuj / kopiuj | `trash-2` / `pencil` / `copy` | `edit` to alias starszej nazwy |
| pobierz / wyślij plik | `download` / `upload` | |
| zaloguj / wyloguj | `log-in` / `log-out` | |
| menu / zamknij | `menu` / `x` | |
| dalej / wstecz | `chevron-right` / `arrow-left` | szewron = nawigacja w liście, strzałka = akcja „przejdź” |
| informacja / ostrzeżenie / błąd / sukces | `info` / `triangle-alert` / `circle-alert` / `circle-check` | aliasy starych nazw `alert-triangle`, `alert-circle` działają |
| link zewnętrzny / udostępnij | `external-link` / `share-2` | |
| telefon / adres / e-mail | `phone` / `map-pin` / `mail` | |
| termin / godzina | `calendar` / `clock` | |
| pokaż / ukryj hasło | `eye` / `eye-off` | |
| firma | `building-2` | |
| ulubione / ocena | `heart` / `star` | |

Zasady rozpoznawalności:
- Ikony powszechnie rozumiane bez podpisu: dom, szukaj, menu, zamknij, koszyk, użytkownik, kosz,
  drukarka, telefon, mail. Wszystko inne (np. „archiwizuj”, „synchronizuj”, „raporty”) — **ikona
  plus tekst**. Ikona bez podpisu dla abstrakcyjnej funkcji to przeciętny wynik.
- Jedna ikona = jedno znaczenie w całym produkcie. Jeśli `settings` jest „Ustawienia”, nie używaj
  go też dla „Konfiguracja raportu”.
- Stan aktywny pokazuj wariantem wypełnionym z tej samej rodziny (`ph:house` → `ph:house-fill`,
  `tabler:home` → `tabler:home-filled`), nie innym zestawem.
- Kierunkowe ikony (strzałki, „wstecz”) w interfejsach RTL odwraca się — w polskich nie.
- Logotypy marek: `simple-icons` lub `logos`, w oryginalnym kolorze marki; nie przerabiaj kształtu
  ani kolorów (wytyczne marek tego zabraniają). Kolor oficjalny podaj `--kolor` dla
  `simple-icons` (np. `simple-icons:facebook --kolor '#0866FF'`).

## 4. Rozmiar, kolor, grubość

- Siatka zestawów UI to 24 × 24. Typowe rozmiary: **16** (tekst w tabeli, etykiety), **20**
  (przyciski, pola formularza), **24** (nawigacja, paski narzędzi), 32–48 (puste stany, kafelki).
  Na arkuszu (przepis 2) przy 16 px ikony obrysowe 2 px nadal są czytelne, Phosphor regular robi się
  bardzo cienki, a gęste ikony `mdi` zlewają się w plamę — przy 16 px wybieraj prostsze motywy.
- Kolor: najlepiej zostaw `currentColor` (bez `--kolor`) i ustaw kolor w CSS rodzica — ikona przejmie
  kolor tekstu, stan `:hover`, `:disabled` i tryb ciemny bez generowania nowych plików. `--kolor`
  wpisuje kolor na sztywno — używaj do plików statycznych (favicon, PDF, e-mail).
- Mechanizm koloru zależy od zestawu: `lucide`/`tabler` — `stroke` na `<g>`; `mdi`/
  `material-symbols` — `fill` na `<path>`; `logos` — kolory zaszyte, `--kolor` po cichu ignorowany.
- Grubość obrysu nie ma opcji w poleceniu. Gdy przy 16 px ikona wygląda za grubo, zmień atrybut:
  `danaco-ikona svg lucide:bell --rozmiar 16 | sed 's/stroke-width="2"/stroke-width="1.75"/'`.
  Zmieniaj grubość jednakowo dla wszystkich ikon danego rozmiaru, nie pojedynczo.
- Kontrast: ikona niosąca informację (status, błąd) potrzebuje kontrastu min. 3:1 z tłem (WCAG 1.4.11);
  dekoracyjna — nie.
- Cel dotykowy przycisku z samą ikoną: min. 24 × 24 px (WCAG 2.2 AA), zalecane 44 × 44 na telefonie —
  powiększaj obszar `padding`iem przycisku, nie samą ikonę.

## 5. Dostępność — SVG z polecenia jej nie zawiera

Wynik `svg` to `<svg xmlns=… width=… height=… viewBox=…>` bez `aria-*`, `role` ani `<title>`. Dodaj:

```html
<!-- ikona obok tekstu: dekoracyjna, czytnik ją pomija -->
<button><svg aria-hidden="true" focusable="false" …>…</svg> Usuń</button>

<!-- przycisk z samą ikoną: nazwa na przycisku, nie w SVG -->
<button aria-label="Usuń pozycję"><svg aria-hidden="true" focusable="false" …>…</svg></button>

<!-- samodzielna ikona niosąca informację -->
<svg role="img" aria-label="Błąd" …>…</svg>
```

Wstawianie z Pythona (dekoracyjna ikona inline):
```python
import subprocess
svg = subprocess.run(["danaco-ikona", "svg", "lucide:trash-2", "--rozmiar", "20"],
                     capture_output=True, text=True, check=True).stdout.strip()
svg = svg.replace("<svg ", '<svg aria-hidden="true" focusable="false" class="ikona" ', 1)
html = f'<button type="button">{svg}<span>Usuń</span></button>'
```

## 6. Przepisy

### Przepis 1 — zestaw ikon dla nowego projektu

1. Wypisz funkcje interfejsu wymagające ikon (nawigacja, akcje, statusy).
2. `danaco-ikona zestawy --kategoria "UI 24px"` → wybierz zestaw (sekcja 2), sprawdź licencję.
3. Dla każdej funkcji: nazwa ze słownika (sekcja 3) albo
   `danaco-ikona szukaj "TEMAT" --zestaw lucide --limit 10`.
4. Arkusz kandydatów (przepis 2) — oceń spójność i czytelność w 16/24 px.
5. Wygeneruj pliki jednym poleceniem i zapisz listę `funkcja → zestaw:nazwa` w projekcie (np.
   `ikony.tsv`), żeby kolejne ekrany używały tych samych ikon:
   ```bash
   mkdir -p src/ikony
   while IFS=$'\t' read -r funkcja id; do
     danaco-ikona svg "$id" --wyjscie "src/ikony/$funkcja.svg"
   done < ikony.tsv
   ```

### Przepis 2 — arkusz porównawczy kandydatów (kontrola wizualna)

```bash
/danaco/programy/katalog/skille/danaco-ikona/references/arkusz_ikon.sh "$TMPDIR/arkusz.png" \
  lucide:house tabler:home ph:house mdi:home material-symbols:home-outline heroicons:home \
  solar:home-2-linear iconoir:home
```
Każda ikona w 16, 24 i 48 px obok siebie, z podpisem; 8 ikon w ok. 1 s (sprawdzone 02.10.2026).
Obejrzyj PNG (narzędziem Read) i oceń: czy ikony jednej rodziny mają tę samą grubość, czy motyw jest
rozpoznawalny w 16 px, czy wypełnione i obrysowe nie są pomieszane. Kolor: `ARKUSZ_KOLOR='#7c3aed'`.

### Przepis 3 — sprite zamiast wielu plików

Przy 10+ ikonach na stronie złóż je w jeden plik i odwołuj się przez `<use>`:
```bash
svg-sprite --symbol --symbol-dest . --symbol-sprite ikony.svg src/ikony/*.svg -D public
# wynik public/ikony.svg: <symbol id="house" viewBox="0 0 24 24">… (id = nazwa pliku)
# w HTML: <svg aria-hidden="true" class="ikona"><use href="/ikony.svg#house"/></svg>
```
Komponent w React: zamiast plików użyj pakietu `lucide-react` (ten sam rysunek, tree-shaking;
`danaco-zasoby szukaj lucide --rodzaj biblioteka`). Nazwy różnią się zapisem: `trash-2` → `Trash2`.

### Przepis 4 — favicon i PNG

```bash
danaco-ikona svg lucide:house --rozmiar 64 --kolor '#7c3aed' --wyjscie dom.svg
resvg -w 512 dom.svg dom-512.png       # z SVG renderuj zawsze w docelowym rozmiarze, nie skaluj PNG
```
Ikona UI jako favicon jest za cienka przy 16 px karty przeglądarki — dla faviconu weź wariant
wypełniony albo pogrubiony (`ph:house-bold`, `tabler:home-filled`) i sprawdź PNG 16 px wzrokiem.

### Przepis 5 — szukanie wzorcem, którego `szukaj` nie obsługuje

```bash
danaco-ikona indeksuj --wyjscie "$TMPDIR/ikony.tsv"
/usr/bin/grep -P '^tabler:.*-filled\t' "$TMPDIR/ikony.tsv" | head    # 1057 wypełnionych w tabler
```
Plik ma 412 503 wiersze — trzymaj go w `$TMPDIR`, nie w repozytorium.

## 7. Typowe błędy i jak je rozpoznać w wyniku

| Objaw w wyniku | Przyczyna | Naprawa |
|---|---|---|
| ikony w pasku mają różne grubości i rogi | zmieszane zestawy | jeden zestaw podstawowy; arkusz przed wstawieniem |
| ikona nie zmienia koloru przy `:hover` | `--kolor` wpisał kolor na sztywno | generuj bez `--kolor`, kolor w CSS (`color:`) |
| `--kolor` nic nie zmienił | zestaw wielobarwny (`logos`) | to celowe; dla jednobarwnego logo `simple-icons` |
| czytnik ekranu czyta „grafika” albo nic przy przycisku | brak `aria-label`/`aria-hidden` | sekcja 5 |
| 0 wyników lub dziwne trafienia | polskie słowo lub podłańcuch | angielski temat ze słownika; `--zestaw` |
| ikona rozmyta przy 16 px | gęsty motyw, ułamkowe położenie | prostszy motyw; rozmiary 16/20/24, bez 17/18 |
| `brak ikony …` kod 2 | nazwa z innego zestawu albo stara | wykonaj podpowiedziane `szukaj` |
| licencja CC-BY bez przypisania w produkcie | nie sprawdzono kolumny licencji | zestaw MIT/ISC/Apache albo przypisanie autora |

## 8. Kontrola jakości przed oddaniem

1. Wszystkie ikony z jednego zestawu (wyjątki: logotypy, flagi) — `/usr/bin/grep -ho 'stroke-width="[0-9.]*"' src/ikony/*.svg | sort | uniq -c` pokazuje jedną wartość.
2. Licencje użytych zestawów spisane w pliku licencji projektu.
3. Każda ikona bez tekstu ma `aria-label` na elemencie interaktywnym; dekoracyjne `aria-hidden`.
4. Arkusz (przepis 2) obejrzany w docelowych rozmiarach i kolorze.
5. Poprawny XML: `xmllint --noout src/ikony/*.svg`. `svgo` daje na tym zbiorze ok. 0,3% (pliki są już
   zoptymalizowane) — nie jest potrzebny.

## 9. Łączenie z innymi programami

- `danaco-zasoby` — szersze szukanie (biblioteki komponentów ikon, Lottie, ilustracje); gdy potrzebna
  animowana ikona — `danaco-zasoby szukaj TEMAT --rodzaj animacja`.
- `resvg` (PNG), `svg-sprite` (sprite), `fantasticon` (font ikon z katalogu SVG),
  `oslllo-svg-fixer` (obrys → wypełnienie przed budową fontu).
- `design-systemowy` (skill pluginu) — tokeny rozmiarów i kolorów, w które wpinasz ikony.

Licencja: zależna od zestawu (sekcja 2). Skrypt `danaco-ikona` — narzędzie wewnętrzne Danaco.
