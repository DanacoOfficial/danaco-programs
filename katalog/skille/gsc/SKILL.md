---
name: gsc
description: "gsc — klient Google Search Console (biblioteka Python `searchconsole`): rzeczywiste zapytania, strony, kliknięcia, wyświetlenia, CTR i pozycje witryny z podziałem na wymiary, zapis CSV, logowanie OAuth albo kontem usługi (`--konto-uslugi`), oraz skrypt analizy `references/analiza_gsc.py` (pozycja ważona, krzywa CTR witryny, szanse CTR, frazy na pozycjach 8–20, kanibalizacja, marka/bez marki, porównanie okresów). Sięgaj po ten skill przy „na jakie frazy strona wyświetla się w Google”, „dane Search Console za 90 dni”, „dlaczego spadł ruch organiczny”, „które title poprawić”, „kanibalizacja fraz”, „raport SEO dla klienta z danych Google”. Frazy z treści → `slowa-kluczowe`; pytania klientów → `copy-podpowiedzi`; audyt techniczny → `advertools`, `lighthouse`."
license: gsc — skrypt Danaco nad biblioteką `searchconsole` (MIT). Dane podlegają warunkom Google Search Console API (bezpłatne w limitach Google Cloud).
---

# gsc — dane Google Search Console i ich analiza

## 1. Do czego służy

Search Console to jedyne źródło **rzeczywistych** zapytań, którymi ludzie trafiają na witrynę
w Google: ile razy strona się wyświetliła, ile razy kliknięto, na jakiej średniej pozycji. Wszystko
inne na serwerze (`slowa-kluczowe`, `copy-podpowiedzi`, modele językowe) zgaduje albo opisuje
popyt ogólny; `gsc` mówi, co dzieje się z **tą** witryną.

Kiedy NIE używać:
- witryna nie jest zweryfikowana w Search Console konta klienta — narzędzie nie nada dostępu;
- potrzebne wolumeny wyszukiwań całego rynku, trudność fraz, pozycje konkurencji — GSC tego nie ma;
- dane z dzisiaj — raporty mają opóźnienie (zwykle 2–3 dni, ostatnie dni są niepełne);
- audyt techniczny i wydajność — `advertools`, `lighthouse`, `unlighthouse`.

## 2. Uruchamianie i dostęp

| Element | Wartość |
|---|---|
| Polecenie | `gsc` → `/danaco-nexus/danaco-programs/web/searchconsole/srodowisko/bin/python …/program/gsc.py` |
| Biblioteka | `searchconsole` 0.1.0, `google-api-python-client` 2.200, `google-auth-oauthlib` 1.4.1 (bez pandas) |
| Analiza | `/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python` (pandas 3.0.6) + `references/analiza_gsc.py` |
| Rejestr | `rejestr/web.json`, próba `gsc --help` |

```
gsc logowanie KLIENT_OAUTH.json [--poswiadczenia PLIK]      # OAuth, interaktywnie
gsc [--poswiadczenia PLIK | --konto-uslugi KLUCZ.json] wlasciwosci
gsc [...] raport WŁAŚCIWOŚĆ [--dni 90] [--wymiary query,page] [--limit 1000] [-o raport.csv]
```

Opcje globalne (`--poswiadczenia`, `--konto-uslugi`) stoją **przed** podkomendą.

### Dwie drogi dostępu — wybierz konto usługi, gdy pracuje agent

1. **Konto usługi (zalecane do automatyzacji).** Klient tworzy w Google Cloud konto usługi, włącza
   „Google Search Console API”, pobiera klucz JSON, a w Search Console dodaje adres e-mail konta
   usługi jako użytkownika właściwości (uprawnienie „Pełne” albo „Ograniczone” wystarcza do odczytu).
   Potem `gsc --konto-uslugi klucz.json raport …` działa bez przeglądarki i bez wygasania sesji.
   Sprawdzone 02.10.2026 na kluczu próbnym: ścieżka dochodzi do serwera tokenów Google w 0,4 s
   (`invalid_grant: account not found` — oczekiwane dla nieistniejącego konta).
2. **OAuth (konto Google człowieka).** Klient OAuth typu „Desktop app” → `gsc logowanie klient.json`.
   Biblioteka używa przepływu „console”: wypisuje adres, człowiek loguje się, przeglądarka trafia na
   stronę błędu `localhost:8080/?code=…`, a **cały ten adres** wkleja się z powrotem do terminala.
   Każde uruchomienie generuje nowy kod weryfikujący (PKCE), więc kroku nie da się rozbić na dwa
   wywołania — `gsc logowanie` musi wykonać człowiek w swoim terminalu. Wynik: plik poświadczeń
   (domyślnie `~/.config/danaco/gsc.json`).

Pliki poświadczeń i kluczy: prawa 600, osobny plik na klienta (`gsc-klient-x.json`), nigdy w
repozytorium, nigdy wypisywane na ekran. Podawaj ścieżkę, nie treść.

## 3. Jak czytać dane Search Console (wiedza, bez której wnioski są błędne)

- **Właściwość** to `https://www.strona.pl/` (prefiks URL — tylko ten protokół i host) albo
  `sc-domain:strona.pl` (cała domena z subdomenami i http/https). Dokładny zapis daje `gsc wlasciwosci`.
- **Pozycja** to średnia z najwyższej pozycji witryny przy każdym wyświetleniu. Uśredniając wiersze,
  **ważysz wyświetleniami**: `Σ(pozycja×wyświetlenia)/Σwyświetlenia`. Zwykła średnia przecenia
  frazy z ogona (w próbie: ważona 11,2, zwykła 11,8).
- **CTR zależy od pozycji** — oceniaj go względem krzywej CTR tej witryny, nie jednej liczby
  z internetu. Ta sama pozycja ma inny CTR dla fraz z marką, dla zapytań z mapą, zakupami czy
  odpowiedzią AI na stronie wyników.
- **Anonimizacja:** rzadkie zapytania Google ukrywa. Raport z wymiarem `query` ma mniej kliknięć
  niż ten sam okres bez niego albo z samym `page` — nie dodawaj sum z różnych zestawów wymiarów.
- **Wymiary zmieniają liczby:** `page` liczy wyświetlenia per URL, właściwość — per witryna (jedno
  wyświetlenie z dwoma adresami witryny to 1 dla właściwości, 2 dla stron).
- **Okno czasu:** `--dni 90` = od dziś minus 90 dni do dziś (sprawdzone: `2026-07-05 … 2026-10-02`);
  ostatnie 2–3 dni są niepełne — przy porównaniach okresów odetnij je. Historia według dokumentacji Google sięga 16 miesięcy.
- **Limity wierszy:** biblioteka pobiera po 25 000 wierszy na żądanie i sama stronicuje do `--limit`;
  Google według dokumentacji zwraca dla właściwości najwyżej ok. 50 000 wierszy na dzień i typ
  wyszukiwania. Wynik z liczbą wierszy równą `--limit` jest ucięty — podnieś limit albo zawęź okres.
- Biblioteka sama ogranicza tempo do ok. 1 żądania na sekundę (`query.py`: odczekuje do pełnej sekundy między żądaniami).

## 4. Diagnoza zmiany ruchu — tabela decyzji

Porównaj dwa równe okresy (np. 28 dni do 28 dni, ten sam układ dni tygodnia; przy sezonowości rok
do roku) na poziomie frazy i strony:

| Wyświetlenia | Pozycja | CTR | Najczęstsza przyczyna | Działanie |
|---|---|---|---|---|
| ↓ | bez zmian | bez zmian | spadek popytu, sezon | sprawdź rok do roku; nie „naprawiaj” strony |
| ↓ | ↓ (liczba rośnie) | — | utrata pozycji: konkurencja, aktualizacja algorytmu, zmiana treści/URL | porównaj treść i datę zmian; przekierowania, kanoniczne |
| bez zmian | bez zmian | ↓ | zmiana wyglądu wyników (reklamy, odpowiedź AI, mapa), gorszy snippet | `copy-serp`: title i opis; dane strukturalne |
| ↓ dla jednej strony, ↑ dla innej tej frazy | — | — | kanibalizacja albo zmiana strony kanonicznej | jedna strona docelowa na intencję |
| 0 dla całej sekcji | — | — | wyindeksowanie (`noindex`, robots, błąd 5xx/404) | `advertools crawl`, nagłówki, mapa witryny |

## 5. Przepisy

### Przepis 1. Lista właściwości i pierwszy raport

```bash
gsc --konto-uslugi "$KLUCZ" wlasciwosci                      # sc-domain:strona.pl siteFullUser
gsc --konto-uslugi "$KLUCZ" raport sc-domain:strona.pl --dni 90 --wymiary query,page --limit 25000 -o "$TMPDIR/gsc-90.csv"
head -3 "$TMPDIR/gsc-90.csv"
# query,page,clicks,impressions,ctr,position
```

Kolumny CSV: wymiary w kolejności z `--wymiary`, potem `clicks, impressions, ctr, position`.
Bez `-o` wiersze idą na stdout rozdzielane tabulatorem, bez nagłówka.

### Przepis 2. Analiza jednym poleceniem

```bash
/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python /danaco-nexus/danaco-programs/katalog/skille/gsc/references/analiza_gsc.py \
  "$TMPDIR/gsc-90.csv" --marka 'kawa i spółka|kawaispolka' --min-wysw 100
```

Sprawdzone 02.10.2026 na danych próbnych (31 wierszy, 10 fraz, 7 stron) — skrypt wypisuje:
1. podsumowanie: kliknięcia, wyświetlenia, CTR, **pozycja ważona** (11,2 przy zwykłej 11,8);
2. **krzywą CTR tej witryny** w koszykach pozycji (`2: 16,0%`, `3: 7,7%`, `4-5: 6,0%`, `6-10: 2,4%`,
   `11-20: 0,8%`);
3. **szanse CTR** — pozycja ≤ 10, CTR poniżej połowy typowego dla koszyka, z szacunkiem utraconych
   kliknięć (w próbie: „ekspres do kawy” na `/ekspresy`, pozycja 3,2, CTR 1,5% przy typowym 7,7% →
   ok. 161 kliknięć do odzyskania);
4. **frazy tuż za czołówką** (pozycje 8–20, dużo wyświetleń) — kandydaci do rozbudowy treści;
5. **kanibalizację** — frazy, dla których ≥ 2 strony mają ≥ 10% wyświetleń;
6. podział **marka / bez marki** (wzrost ruchu z marki to zasługa marki, nie SEO);
7. z `--poprzedni okres.csv` — największe spadki i wzrosty kliknięć fraz z pozycjami przed i po.

Progi (`--min-wysw`, 10% udziału, połowa typowego CTR) dobieraj do skali witryny: dla małej witryny
`--min-wysw 30`, dla sklepu z milionem wyświetleń — 1000.

### Przepis 3. Co zrobić z każdą listą

- **Szanse CTR** → przepisz title i meta description (skill `copy-seo-badanie`, `copy-serp`
  w pikselach), fraza na początku title, konkretna korzyść, bez upychania. Sprawdź, czy strona
  odpowiada intencji frazy — niski CTR bywa sygnałem, że wynik nie pasuje do pytania.
- **Pozycje 8–20** → treść strony odpowiada na frazę? Dodaj sekcję, FAQ, przykłady; linkuj do strony
  z innych stron witryny tekstem zbliżonym do frazy. Nie twórz nowej strony na tę samą frazę.
- **Kanibalizacja** → wybierz stronę docelową (ta z lepszą pozycją i intencją), drugą przekieruj,
  scal albo zmień jej temat; sprawdź `canonical`. Kanibalizacja „marki” (strona główna i podstrony)
  zwykle nie jest problemem.
- **Spadki** → tabela z rozdziału 4.

### Przepis 4. Okresy o dowolnych datach i filtry (biblioteka zamiast CLI)

CLI liczy tylko „ostatnie N dni”. Do porównania równych okresów, filtrów i innych typów wyszukiwania
użyj biblioteki (składnia z kodu `searchconsole/query.py`; zakres dat sprawdzony funkcją
`utils.daterange`):

```python
# /danaco-nexus/danaco-programs/web/searchconsole/srodowisko/bin/python okresy.py
import csv, searchconsole
konto = searchconsole.authenticate(service_account="klucz.json")   # albo credentials="gsc.json"
w = konto["sc-domain:strona.pl"]
for nazwa, od, do in (("teraz", "2026-08-31", "2026-09-27"), ("przed", "2026-08-03", "2026-08-30")):
    r = (w.query.range(od, do).dimension("query", "page")
           .filter("page", "/blog/", "contains")          # operator: equals, contains, notContains…
           .limit(25000).get())
    with open(f"gsc-{nazwa}.csv", "w", newline="") as f:
        cw = csv.writer(f); cw.writerow(r.rows[0]._fields if r.rows else []); cw.writerows(r.rows)
```

Inne metody zapytania: `.search_type("image"|"video"|"news"|"discover")`, wymiary `date`, `device`,
`country`, `searchAppearance`. Pliki `gsc-teraz.csv` i `gsc-przed.csv` → przepis 2 z `--poprzedni`.
Okresy po 28 dni, ten sam układ tygodni, ostatnie 3 dni pominięte.

### Przepis 5. Trend dzienny i urządzenia

```bash
gsc --konto-uslugi "$KLUCZ" raport sc-domain:strona.pl --dni 120 --wymiary date --limit 200 -o "$TMPDIR/dni.csv"
gsc --konto-uslugi "$KLUCZ" raport sc-domain:strona.pl --dni 28 --wymiary device,query --limit 25000 -o "$TMPDIR/urz.csv"
```

Na wykresie dziennym (`date`) widać nagły spadek w jednym dniu (wdrożenie, aktualizacja algorytmu,
awaria) w odróżnieniu od powolnego trendu (sezon, konkurencja). Ostatnie 2–3 dni zawsze „spadają”
— to niepełne dane. Telefon vs komputer: inna pozycja tej samej frazy na telefonie sugeruje problem
z wersją mobilną (szybkość, układ).

### Przepis 6. Zachowanie bez dostępu (do skryptów)

```bash
gsc wlasciwosci; echo $?
# brak poswiadczen /danaco-nexus/danaco-user/admin/.config/danaco/gsc.json - najpierw: gsc logowanie klient_oauth.json
# 1
gsc --konto-uslugi brak.json wlasciwosci; echo $?     # brak klucza konta uslugi brak.json → 1
gsc logowanie nie_ma.json                              # Traceback z searchconsole/auth.py — sprawdź plik przed wywołaniem
```

Kod 1 przy braku dostępu (sprawdzone 02.10.2026). Plik klienta OAuth sprawdzaj przed `logowanie`:
`python3 -c "import json,sys; d=json.load(open(sys.argv[1])); assert 'installed' in d" klient.json`.

## 6. Raport dla klienta — kryteria dobrego wyniku

- Liczby z okresem i właściwością („sc-domain:strona.pl, 31.08–27.09.2026 vs 03.08–30.08.2026”).
- Pozycja ważona, nie zwykła średnia; CTR w kontekście pozycji.
- Marka oddzielona od reszty.
- Każda rekomendacja z dowodem: fraza, strona, wyświetlenia, pozycja, szacunek kliknięć do
  odzyskania, konkretna zmiana (nowy title, scalenie stron).
- Zastrzeżenia: dane anonimizowane, ostatnie dni niepełne, przyczynowość niepewna (sezon, algorytm).
- Wykresy i arkusz: skill `xlsx` albo `data:create-viz`; zmiany title sprawdź w `copy-serp`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak poswiadczen …` (kod 1) | brak pliku OAuth | `--poswiadczenia PLIK` albo `--konto-uslugi` |
| `invalid_grant` | klucz unieważniony, zła para klucz–konto, cofnięta zgoda OAuth | nowy klucz / ponowne `logowanie` |
| błąd HTTP 403 z API (brak uprawnień; komunikat Google, nie odtworzony tutaj) | konto bez dostępu do tej właściwości | dodaj e-mail konta usługi w GSC → Użytkownicy |
| pusta lista właściwości | konto usługi niedodane do żadnej | jw. |
| błąd 403/404 przy jednej właściwości, inne działają | zły zapis (`https://strona.pl/` vs `sc-domain:strona.pl`, brak `www`) | skopiuj z `gsc wlasciwosci` |
| liczba wierszy = `--limit` | dane ucięte | wyższy `--limit`, krótszy okres, filtr |
| sumy kliknięć nie zgadzają się z panelem | anonimizacja, inny zestaw wymiarów | porównuj raporty o tych samych wymiarach |
| „spadek” w ostatnich dniach | dane niepełne | odetnij 3 ostatnie dni |
| `-o` nie zapisywał pliku (do 01.10.2026) | `to_dataframe()` wymagało pandas | naprawione 02.10.2026: zapis modułem `csv` |

## 8. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `copy-serp`, skill `copy-seo-badanie` | nowe title i opisy dla listy „szanse CTR” |
| `slowa-kluczowe`, `osadzenia-pl` | czy treść strony pokrywa frazy z GSC; grupowanie fraz w tematy |
| `advertools crawl`, `lychee` | stan techniczny stron, które straciły wyświetlenia |
| `copy-podpowiedzi` | frazy, których witryna jeszcze nie ma w GSC (nowe treści) |
| skill `xlsx` | arkusz dla klienta z tabelami z przepisu 2 |

## 9. Licencja

`gsc.py` — skrypt Danaco; `searchconsole` — MIT. Dostęp do danych reguluje regulamin Google Search
Console API; dane pozostają pod kontrolą konta klienta. Raporty z danymi klienta trzymaj w jego
projekcie, nie w katalogach wspólnych.
