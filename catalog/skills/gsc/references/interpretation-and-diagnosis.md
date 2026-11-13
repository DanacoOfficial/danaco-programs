---
skill: gsc
danaco-id: danaco-id-1082
program: gsc
plik: references/interpretation-and-diagnosis.md
temat: "Metryki Search Console, diagnoza spadku ruchu, działania dla list z analizy, okresy i filtry przez bibliotekę searchconsole, raport dla klienta"
---

# Interpretacja danych Search Console i diagnoza

Kiedy czytać ten plik: przed wyciąganiem wniosków z eksportu GSC, przy pytaniu „dlaczego spadł ruch”,
przy porównaniu okresów o dowolnych datach albo z filtrem i przy pisaniu raportu SEO dla klienta.

## Metryki

- **Właściwość:** `https://www.strona.pl/` (prefiks URL — jeden protokół i host) albo
  `sc-domain:strona.pl` (domena z subdomenami, http i https).
- **Pozycja** to średnia z najwyższej pozycji witryny przy każdym wyświetleniu. Przy uśrednianiu
  wierszy waż wyświetleniami: `Σ(pozycja × wyświetlenia) / Σ wyświetlenia`. Zwykła średnia przecenia
  ogon (dane próbne paczki: ważona 5,9, zwykła 7,1).
- **CTR zależy od pozycji** i od wyglądu strony wyników (marka, mapa, zakupy, odpowiedź AI) — oceniaj
  go względem krzywej CTR tej witryny.
- **Wymiar `page`** liczy wyświetlenia na adres, właściwość — na witrynę (jedno wyświetlenie z dwoma
  adresami witryny to 1 dla właściwości i 2 dla stron).
- **Okno:** `--dni 90` to od dziś minus 90 dni do dziś; historia sięga 16 miesięcy.

## Diagnoza zmiany ruchu

Porównaj dwa równe okresy (28 do 28 dni, ten sam układ dni tygodnia; przy sezonowości rok do roku):

| Wyświetlenia | Pozycja | CTR | Najczęstsza przyczyna | Działanie |
|---|---|---|---|---|
| spadek | bez zmian | bez zmian | spadek popytu, sezon | sprawdź rok do roku; nie „naprawiaj” strony |
| spadek | gorsza | — | konkurencja, aktualizacja algorytmu, zmiana treści albo adresu | porównaj treść i datę zmian; przekierowania, kanoniczne |
| bez zmian | bez zmian | spadek | zmiana wyglądu wyników, gorszy opis | `copy-serp`: title i opis; dane strukturalne |
| spadek jednej strony, wzrost innej tej frazy | — | — | kanibalizacja, zmiana strony kanonicznej | jedna strona docelowa na intencję |
| zero dla całej sekcji | — | — | wyindeksowanie (`noindex`, robots, 5xx, 404) | `advertools` crawl, nagłówki, mapa witryny |

Wykres dzienny (`--wymiary date`) odróżnia nagły spadek jednego dnia (wdrożenie, aktualizacja, awaria)
od powolnego trendu. `--wymiary device,query` pokazuje, czy fraza traci tylko na telefonach.

## Co zrobić z listami analizy

- **Szanse CTR** — nowy title i opis (`copy-serp` w pikselach), fraza na początku title, konkretna
  korzyść; sprawdź, czy strona odpowiada intencji frazy.
- **Pozycje 8–20** — rozbuduj stronę o sekcję, FAQ, przykłady; linkuj do niej z innych stron tekstem
  zbliżonym do frazy. Nie twórz nowej strony na tę samą frazę.
- **Kanibalizacja** — wybierz stronę docelową (lepsza pozycja i intencja), drugą przekieruj, scal albo
  zmień jej temat; sprawdź `canonical`. Kanibalizacja marki (strona główna i podstrony) zwykle nie
  jest problemem.
- **Marka i bez marki** — wzrost ruchu z marki to zasługa marki, nie SEO.

Progi `--min-wysw` dobieraj do skali: mała witryna 30, sklep z milionem wyświetleń 1000.

## Okresy o dowolnych datach i filtry (biblioteka)

CLI liczy tylko ostatnie N dni. Równe okresy, filtry i typy wyszukiwania daje biblioteka, uruchamiana
Pythonem środowiska `web/searchconsole/srodowisko`:

```python
import csv, searchconsole
konto = searchconsole.authenticate(service_account="klucz.json")   # albo credentials="gsc.json"
w = konto["sc-domain:strona.pl"]
for nazwa, od, do in (("teraz", "2026-08-31", "2026-09-27"), ("przed", "2026-08-03", "2026-08-30")):
    r = (w.query.range(od, do).dimension("query", "page")
           .filter("page", "/blog/", "contains")
           .limit(25000).get())
    with open(f"gsc-{nazwa}.csv", "w", newline="") as f:
        cw = csv.writer(f); cw.writerow(r.rows[0]._fields if r.rows else []); cw.writerows(r.rows)
```

Inne metody: `.search_type("image" | "video" | "news" | "discover")`, wymiary `date`, `device`,
`country`, `searchAppearance`. Operatory filtra: `equals`, `contains`, `notContains` i pokrewne.
Pliki `gsc-teraz.csv` i `gsc-przed.csv` podaj do `analiza-gsc.py … --poprzedni`.

## Raport dla klienta

- Liczby z okresem i właściwością („sc-domain:strona.pl, 31.08–27.09.2026 wobec 03.08–30.08.2026”).
- Pozycja ważona, CTR w kontekście pozycji, marka osobno.
- Każda rekomendacja z dowodem: fraza, strona, wyświetlenia, pozycja, kliknięcia do odzyskania,
  konkretna zmiana.
- Zastrzeżenia: anonimizacja, niepełne ostatnie dni, niepewna przyczynowość (sezon, algorytm).
- Dane klienta trzymaj w jego projekcie, nie w katalogach wspólnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gsc` · danaco-id-1082 · plik `references/interpretation-and-diagnosis.md`
