---
name: api-pl
description: "Klient polskich API publicznych i przewozowych z jednego polecenia — KRS (odpis z Krajowego Rejestru Sądowego, bez klucza), CEIDG, InPost ShipX (punkty odbioru — publiczne, przesyłki — token) i Furgonetka (REST, token). Sięgaj po ten skill przy \"sprawdź dane firmy z KRS po numerze\", \"zweryfikuj kontrahenta\", \"znajdź paczkomaty/punkty odbioru InPost w mieście\", \"sprawdź działalność w CEIDG\", \"zapytaj REST API Furgonetki/InPostu o przesyłkę\". Cienka nakładka na cztery różne API rządowe/przewozowe, nie ogólny klient HTTP."
---

# api-pl — KRS, CEIDG, InPost ShipX, Furgonetka

`api-pl` to skrypt Pythona (sama biblioteka standardowa) z czterema podkomendami. Najczęstsze
zadanie, do którego się go używa, to **weryfikacja kontrahenta** — i tu narzędzie daje tylko surowe
dane. Ten skill uczy, co z nich odczytać, czego w nich NIE ma i czym je uzupełnić.

Sprawdzone 02.10.2026 na danaco-nexus: KRS i punkty InPost działają bez klucza (odpowiedź KRS
ok. 0,2–0,3 s, InPost 0,5 s); `CEIDG_TOKEN`, `INPOST_TOKEN`, `FURGONETKA_TOKEN` nie są ustawione,
więc ścieżki z tokenem są sprawdzone tylko do komunikatu „Brak klucza”.

## 1. Kiedy po co sięgać

| Zadanie | Narzędzie | Klucz |
|---|---|---|
| Dane rejestrowe spółki, fundacji, stowarzyszenia (KRS) | `api-pl krs` | nie |
| Ocena kontrahenta z KRS (reprezentacja, likwidacja, zaległości) | `api-pl --json krs` + `references/kontrahent_krs.py` | nie |
| Status VAT, rachunki z Białej listy, dowód sprawdzenia rachunku | `biala-lista-vat` (osobne polecenie, ten sam katalog programu) | nie |
| Dane z bazy REGON (GUS BIR), także osoby fizyczne | `gus-regon` | `GUS_BIR_KLUCZ` (bez niego środowisko testowe GUS) |
| Jednoosobowa działalność (CEIDG) | `api-pl ceidg` | `CEIDG_TOKEN` |
| Kurs do faktury w walucie | `nbp-kursy` | nie |
| Paczkomaty/punkty w mieście lub pod kodem | `api-pl inpost punkty` | nie |
| Paczkomaty najbliżej adresu (odległość) | `curl` do ShipX z `relative_post_code` (przepis 4) | nie |
| Przesyłki, organizacje InPost; konto Furgonetki | `api-pl inpost przesylka/organizacje/zapytanie`, `api-pl furgonetka` | token klienta |
| e-Faktury KSeF | skill `ksef` | token KSeF |

Jednoosobowa działalność gospodarcza **nie ma** wpisu w KRS — jeśli kontrahent to „Jan Kowalski
Usługi…”, szukaj w CEIDG/REGON/Białej liście, nie w KRS. Spółka cywilna też nie jest w KRS (jej
wspólnicy są w CEIDG).

## 2. Polecenia

```
api-pl [--json] krs NUMER [--rejestr P|S] [--pelny]
api-pl [--json] ceidg --nip N | --regon R | --nazwa TEKST
api-pl [--json] inpost punkty [--miasto M] [--kod NN-NNN] [--typ parcel_locker|pop] [--ile N]
api-pl inpost organizacje | przesylka ID | zapytanie METODA /ŚCIEŻKA [--plik ciało.json]
api-pl furgonetka konto | zapytanie METODA /ŚCIEŻKA [--plik ciało.json]
```

- `--json` jest flagą **globalną** — stoi przed podkomendą (`api-pl --json krs …`), nie po niej.
- `inpost organizacje|przesylka|zapytanie` i `furgonetka …` zawsze wypisują surowy JSON.
- Numer KRS można podać bez zer wiodących (`api-pl krs 6865` = `0000006865`).
- Kody wyjścia: 0 — dane; 1 — „Nie znaleziono”, błąd HTTP (treść RFC 7807 na stderr) albo brak
  klucza. Komunikat braku klucza zaczyna się od `Brak klucza: ustaw zmienną …`.
- Zmienne `CEIDG_URL`, `INPOST_URL`, `FURGONETKA_URL` przestawiają adres bazowy (środowiska testowe,
  np. sandbox ShipX `https://sandbox-api-shipx-pl.easypack24.net`).

## 3. KRS — co jest w odpisie i jak go czytać

Odpis z API Ministerstwa Sprawiedliwości ma sześć działów. Do oceny kontrahenta liczą się:

| Dział | Klucze w JSON | Na co patrzeć |
|---|---|---|
| 1 | `danePodmiotu` (nazwa, forma, NIP, REGON), `siedzibaIAdres`, `kapital` | zgodność nazwy i NIP z fakturą/umową; kapitał zakładowy (sp. z o.o. min. 5000 zł — sam w sobie nic nie gwarantuje) |
| 2 | `reprezentacja` (`sposobReprezentacji`, `sklad`), `prokurenci` | **kto i w jakim składzie może podpisać umowę** |
| 3 | `przedmiotDzialalnosci` (PKD), `wzmiankiOZlozonychDokumentach` | czy PKD pasuje do usługi; czy spółka składa sprawozdania (brak za 2+ lata = sygnał „martwej” spółki) |
| 4 | `zaleglosci`, wierzytelności, egzekucje | zaległości podatkowe/ZUS z tytułem wykonawczym — poważny sygnał ryzyka |
| 6 | `likwidacja`, `rozwiazanieUniewaznienie`, `zawieszenieWznowienie`, upadłość, `polaczeniePodzialPrzeksztalcenie` | likwidacja/upadłość = nie podpisuj bez decyzji; zawieszenie sprawdź po datach |

Sprawdzone 02.10.2026 na próbce 76 numerów KRS (co 7919 od 300000): 7 miało `zawieszenieWznowienie`,
2 `likwidacja`+`rozwiazanieUniewaznienie`, 3 `zaleglosci` w dziale 4 (np. zaległość podatkowa
8247,20 zł z tytułem wykonawczym US) — czyli ok. 15% losowych podmiotów ma wpis wymagający uwagi.
Samo `Nazwa/NIP/Adres` z podsumowania tego nie pokaże.

**Czego w odpisie z API nie ma (i skąd to wziąć):**
- **Nazwiska i PESEL członków zarządu są zamaskowane** (`"N**********"`, `"7**********"`) — API
  podaje liczbę osób i funkcje, nie tożsamość. Do ustalenia, kto podpisuje, potrzebny jest odpis
  z wyszukiwarki ekrs.ms.gov.pl (PDF) albo dokument od kontrahenta.
- Statusu VAT i rachunków → `biala-lista-vat nip NIP`.
- Danych finansowych (przychody, wynik) → Repozytorium Dokumentów Finansowych (przeglądarka).
- Podmiotów wykreślonych → API zwraca „Nie znaleziono” (sprawdzone: wiele niskich numerów,
  np. 100, 174, 211, 1000, daje kod 1) — brak w API ≠ numer nigdy nie istniał.

**Odpis aktualny vs pełny.** Aktualny (`naglowekA`) ma tylko stan bieżący. Pełny (`--pelny`,
`naglowekP`) ma historię: każde pole to lista wpisów z `nrWpisuWprow`/`nrWpisuWykr`; bieżąca
wartość to wpis **bez** `nrWpisuWykr`. Przykład (KRS 6865, sprawdzone): nazwa przechodziła
OPTIMUS TECHNOLOGIE → OPTIMUS → CD PROJEKT RED → CD PROJEKT → CD PROJEKT RED; siedziba Nowy Sącz →
Warszawa. Pełny odpis służy do pytań „od kiedy”, „kto był wcześniej w zarządzie”, „czy była fuzja”.

**Rejestr P i S.** P — przedsiębiorcy (spółki, także fundacje i stowarzyszenia prowadzące działalność
gospodarczą), S — stowarzyszenia, fundacje, ZOZ-y bez działalności. Gdy „Nie znaleziono” w P,
sprawdź S (przykład: KRS 116212 — Związek OSP RP — jest tylko w S).

**Sumy kontrolne** (zanim zapytasz API o numer z faktury — literówka daje „nie znaleziono”):
- NIP: wagi 6,5,7,2,3,4,5,6,7; suma mod 11 = ostatnia cyfra (mod 11 = 10 → NIP nieprawidłowy).
- REGON-9: wagi 8,9,2,3,4,5,6,7; REGON-14: 2,4,8,5,0,9,7,3,6,1,2,4,8; suma mod 11 mod 10.
- Pułapka: KRS podaje REGON jednostki głównej jako 14 cyfr z dopisanym `00000`
  (`49270733300000`) — to NIE jest poprawny REGON-14 (suma się nie zgadza), sprawdzaj pierwsze 9 cyfr.

## 4. Przepisy

### Przepis 1 — karta kontrahenta z KRS (najczęstsze zadanie)

```
api-pl --json krs 6865 | python3 /danaco-nexus/danaco-programs/katalog/skille/api-pl/references/kontrahent_krs.py
```
Wynik (sprawdzone 02.10.2026, skrócone):
```
Nazwa:        CD PROJEKT RED SPÓŁKA AKCYJNA
KRS / stan:   0000006865 / 10.08.2026 (ostatni wpis 10.08.2026)
NIP / REGON:  7342867148 [OK] / 49270733300000 [OK]
Kapital:      99910510,00 PLN
Organ:        ZARZĄD; osob w skladzie: 7
Reprezentacja: … DWAJ CZŁONKOWIE ZARZĄDU DZIAŁAJĄCY ŁĄCZNIE ALBO JEDEN … ŁĄCZNIE Z PROKURENTEM.
Prokura:      2 os.; rodzaje: ['ŁĄCZNA Z INNYM PROKURENTEM LUB CZŁONKIEM ZARZĄDU']
PKD glowne:   62.10.A DZIAŁALNOŚĆ W ZAKRESIE PROGRAMOWANIA GIER KOMPUTEROWYCH
Sprawozdanie: ostatnie zlozone 30.06.2026 za OD 01.01.2025 DO 31.12.2025
Ostrzezen brak.
```
Kod wyjścia skryptu: 0 — brak sygnałów, 2 — są ostrzeżenia (dział 4, dział 6 poza przekształceniami,
zła suma NIP, sprawozdanie starsze niż rok poprzedni). Dla KRS 585084 skrypt wypisał
`dzial 6: likwidacja` i `rozwiazanieUniewaznienie`.

Decyzje po karcie:
- Reprezentacja „łącznie” (dwóch członków, członek + prokurent) → umowa podpisana przez jedną osobę
  jest wadliwa; poproś o drugi podpis albo pełnomocnictwo.
- Likwidacja/upadłość w dziale 6 → nie zawieraj umowy bez decyzji właściciela; przy likwidacji
  reprezentuje likwidator, nie zarząd.
- `zawieszenieWznowienie` → porównaj `dataZawieszenia` i `dataWznowienia`; brak daty wznowienia =
  działalność zawieszona.
- Zaległości w dziale 4 → ryzyko niewypłacalności; przy przedpłacie odmów lub zabezpiecz.
- Potem zawsze `biala-lista-vat sprawdz NIP RACHUNEK` przed przelewem (powyżej 15 000 zł brutto
  zapłata na rachunek spoza listy pozbawia kosztu podatkowego i grozi solidarną odpowiedzialnością
  za VAT; zachowaj `requestId` jako dowód). Sprawdzone: `biala-lista-vat nip 7342867148` → status
  „Czynny”, 59 rachunków, 1,1 s.

### Przepis 2 — pola z odpisu do dalszego przetwarzania

```
api-pl --json krs 6865 > "$TMPDIR/krs.json"
jq -r '.odpis.dane.dzial2.reprezentacja.sposobReprezentacji' "$TMPDIR/krs.json"
jq -r '.odpis.dane.dzial3.przedmiotDzialalnosci.przedmiotPrzewazajacejDzialalnosci[]
       | "\(.kodDzial).\(.kodKlasa).\(.kodPodklasa) \(.opis)"' "$TMPDIR/krs.json"
jq '[.odpis.dane.dzial6 | to_entries[] | select(.value != null and .value != []) | .key]' "$TMPDIR/krs.json"
```
Wartości liczbowe są napisami z przecinkiem (`"99910510,00"`) — przed obliczeniami zamień `,` na `.`.

### Przepis 3 — wiele numerów naraz (lista z arkusza)

```
while read -r n; do
  api-pl --json krs "$n" > "$TMPDIR/krs-$n.json" 2>/dev/null || { echo "$n BRAK"; continue; }
  python3 /danaco-nexus/danaco-programs/katalog/skille/api-pl/references/kontrahent_krs.py < "$TMPDIR/krs-$n.json" \
    > "$TMPDIR/karta-$n.txt"; echo "$n kod=$?"
  sleep 0.5
done < numery.txt
```
Sprawdzone: 76 zapytań po kolei bez błędu i bez blokady (ok. 0,25 s na zapytanie). API nie
publikuje limitu — przy setkach numerów zostaw przerwę, a „BRAK” sprawdź jeszcze w `--rejestr S`.

### Przepis 4 — punkty InPost: miasto, kod, najbliższe

```
api-pl inpost punkty --miasto Kraków --ile 5            # paczkomaty (domyślnie --typ parcel_locker)
api-pl inpost punkty --miasto Kraków --typ pop --ile 5  # punkty obsługi (sklepy, kioski)
api-pl inpost punkty --kod 02-255                       # dokładnie ten kod pocztowy
```
Sprawdzone 02.10.2026: Kraków — 774 paczkomaty, 108 punktów POP; `--miasto Krakow` (bez „ó”) i
`--miasto krakow` → 0; `--kod 00340` (bez myślnika) → 0; `--kod 00-340` → 0, bo pod tym kodem
akurat nie ma paczkomatu. **Filtry są dosłowne, a 0 wyników kończy się kodem 0** — zero nie znaczy
„brak w okolicy”. `Znaleziono:` to liczba wszystkich dopasowań, `--ile` ogranicza tylko wypisane.

Najbliższe punkty względem kodu pocztowego (tego `api-pl` nie ma — ShipX publicznie przez `curl`):
```
curl -s "https://api-shipx-pl.easypack24.net/v1/points?relative_post_code=00-340&max_distance=1000&per_page=5" \
 | jq -r '.items[] | "\(.name)\t\(.distance) m\t\(.address.line1)"'
```
Sprawdzone: dla 00-340 w promieniu 1 km — 17 punktów, najbliższe WAW95M i WAW444M (118 m). Do
formularza zamówienia podawaj 3–5 najbliższych z odległością, nie listę całego miasta.

### Przepis 5 — CEIDG, przesyłki, Furgonetka (z tokenem)

```
CEIDG_TOKEN=… api-pl ceidg --nip 1234567890      # token ze zmiennej, nie z argumentu
api-pl inpost przesylka 123456789                  # INPOST_TOKEN z Managera Paczek klienta
api-pl inpost zapytanie GET "/v1/organizations/ORG_ID/shipments?status=delivered"
api-pl furgonetka zapytanie POST /packages --plik "$TMPDIR/paczka.json"
```
Niesprawdzone merytorycznie (brak tokenów na serwerze). Zasady:
- Najpierw sandbox (`INPOST_URL=https://sandbox-api-shipx-pl.easypack24.net`) — POST na produkcji
  tworzy realną przesyłkę i koszt.
- GET jest bezpieczny; POST/PUT/DELETE w `zapytanie` zmieniają stan konta przewoźnika — przed
  wysłaniem pokaż użytkownikowi ciało żądania.
- `--plik` musi być poprawnym JSON (skrypt robi `json.load`); błąd składni = traceback Pythona,
  nie błąd API.

## 5. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Nie znaleziono podmiotu … w rejestrze P` | numer w rejestrze S, wykreślony albo literówka | `--rejestr S`; sprawdź sumę kontrolną NIP z faktury; wykreślonych API nie zwraca |
| `Błąd HTTP 400` z `traceId` | numer poza zakresem (np. `0000000000`) | popraw numer |
| `Znaleziono: 0` w InPost | brak polskich znaków, kod bez myślnika, kod bez paczkomatu | pisownia z diakrytykami; `NN-NNN`; przepis 4 z `relative_post_code` |
| nazwa/forma w wyniku jako lista słowników | stara wersja skryptu przy `--pelny` | naprawione 02.10.2026 (pole bieżące = wpis bez `nrWpisuWykr`) |
| traceback przy `zapytanie --plik` | plik nie jest poprawnym JSON | `jq . plik.json` przed wysłaniem |
| `Brak klucza: ustaw zmienną …` | brak tokenu w środowisku | ustaw zmienną w sesji; nigdy w argumencie ani w pliku skilla |
| dane „Stan na” sprzed miesięcy | to data ostatniego wpisu w rejestrze, nie data pobrania | normalne; `dataCzasOdpisu` to chwila pobrania |
| członkowie zarządu jako `N*****` | API maskuje dane osobowe | odpis PDF z ekrs.ms.gov.pl albo dokument od kontrahenta |

Naprawione 02.10.2026 w `api_pl.py` (kopia `kopie-programow/api-pl-api_pl.py.przed`): `--pelny` bez
`--json` kończył się `KeyError: 'naglowekA'`, a rejestr P dla nieistniejącego numeru wypisywał
`null` z kodem 0 — teraz oba rejestry dają „Nie znaleziono…” z kodem 1.

## 6. Kontrola jakości wyniku

Wynik weryfikacji kontrahenta jest dobry, gdy:
1. NIP z faktury/umowy = NIP z KRS **i** z Białej listy (trzy źródła zgodne), suma kontrolna OK.
2. Wiadomo, kto podpisuje: sposób reprezentacji przeczytany, liczba podpisów zgodna z umową.
3. Dział 4 i 6 sprawdzone (skrypt z przepisu 1 zwraca 0 albo każde ostrzeżenie jest opisane).
4. Rachunek do przelewu sprawdzony `biala-lista-vat sprawdz` w dniu zapłaty, `requestId` zapisany.
5. W raporcie podana data `stanZDnia` i data pobrania — rejestr się zmienia.

Przeciętny wynik to samo „firma istnieje, NIP się zgadza” — bez reprezentacji, działów 4/6 i
rachunku taka weryfikacja nie chroni przed żadnym z realnych ryzyk.

## 7. Dane osobowe i klucze

- Tokeny tylko w zmiennych środowiska (`CEIDG_TOKEN`, `INPOST_TOKEN`, `FURGONETKA_TOKEN`,
  `GUS_BIR_KLUCZ`); nigdy w argumentach (widoczne w `ps` i historii) ani w plikach wynikowych.
- CEIDG i Biała lista zwracają dane osób fizycznych (imię, nazwisko, adres) — pobieraj w
  konkretnym celu, wyniki trzymaj w `$TMPDIR` lub katalogu projektu, nie w `~`, i usuwaj po pracy.
- Brak pamięci podręcznej: każde wywołanie to zapytanie do API; potrzebujesz stanu z danego dnia —
  zapisz JSON z datą w nazwie.

## 8. Łączenie z innymi programami

- `biala-lista-vat`, `gus-regon`, `nbp-kursy` — sąsiednie polecenia w
  `/danaco-nexus/danaco-programs/dokumenty/api-pl/program/` (opis w README.md tego katalogu).
- `ksef` (skill) — wystawianie e-faktur po weryfikacji nabywcy; NIP z karty kontrahenta.
- `jq`, `duckdb` — zestawienie wielu kart (przepis 3) w tabelę; `carbone-render` — raport PDF z
  wynikami weryfikacji.

Licencja: skrypt wewnętrzny Danaco. Dane KRS i Białej listy — publiczne, bezpłatne; ShipX i
Furgonetka — na warunkach umowy klienta z przewoźnikiem.
