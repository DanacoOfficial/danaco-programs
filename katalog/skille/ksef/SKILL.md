---
name: ksef
description: "Prowadzi e-fakturę w KSeF 2.0 od danych do UPO (ksef-client 0.17.1): budowa faktury FA(3) z JSON skryptem zamiast ręcznego XML, kontrola sum i schematu przed wysyłką, wysyłka online i wsadowa na TEST z UPO, kody odrzucenia z naprawą, korekty, pobieranie faktur zakupowych, faktury z polskimi znakami, groszami i walutą (kurs NBP, status nabywcy z białej listy). Używaj zawsze, gdy zadanie brzmi: wystaw i wyślij fakturę do KSeF, zbuduj XML FA(3), sprawdź fakturę przed wysyłką, KSeF odrzucił fakturę, skoryguj fakturę, pobierz faktury zakupowe, faktura w euro do KSeF, sprawdź awarię KSeF, przećwicz integrację fakturowania na środowisku testowym. Odpowiedzi środowiska testowego są fikcyjne."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do api-test.ksef.mf.gov.pl (TEST) albo środowiska klienta; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0102
  program: ksef
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "ksef-cli 0.17.1"
---

# ksef: e-faktura od danych do UPO

`ksef` (ksef-cli 0.17.1, API KSeF 2.7.1) loguje się, wysyła faktury FA(3), czeka na status i UPO, listuje i
pobiera faktury. Paczka uczy całego cyklu, bo wysyłka to mała część pracy: reszta to poprawne dane, kwoty i
naprawa odrzuceń.

**Trzy fakty, które zmieniają sposób pracy** (sprawdzone na TEST 10.10.2026):

1. **KSeF sprawdza tylko schemat.** Faktura ze złą kwotą łączną, korekta ze zmyślonym numerem KSeF i faktura z
   zepsutymi polskimi literami dostały status 200. Przyjętej faktury nie da się usunąć, tylko skorygować.
   Dlatego agent kontroluje treść sam (`scripts/audyt-fa3.py`).
2. **XML buduje skrypt, nie agent.** `scripts/buduj-fa3.py` z danych JSON liczy kwoty na `Decimal`, pilnuje
   kolejności elementów i escapuje znaki. Ręczny XML psuje się na kolejności, sumach i `&`.
3. **Limity są niskie:** lista faktur 20 zapytań na godzinę, pobieranie 16 na minutę, zakres listy 100 dni.
   Pętla bez planu kończy się `429` na prawie godzinę (`references/sesje-wsad-i-limity.md`).

## Kiedy ten program, a kiedy inny

| Zadanie | Narzędzie |
|---|---|
| zbuduj XML z danych, sprawdź treść | `scripts/buduj-fa3.py`, `scripts/audyt-fa3.py` (ta paczka) |
| zgodność z XSD, token TEST | `ksef-narzedzia waliduj`, `ksef-narzedzia test-token` |
| wysyłka, status, UPO, lista, pobieranie | `ksef` |
| status VAT nabywcy, rachunek | `biala-lista-vat` |
| kurs do faktury w walucie | `nbp-kursy do-faktury` |
| dane firmy z rejestru | `gus-regon`, `api-pl krs` (opisy w `references/integracje.md`) |
| własny kod integracji klienta | `python-api-pl` |

## Przebieg zlecenia

1. **Środowisko:** TEST w próbach, PROD tylko na polecenie klienta z jego tokenem. W raporcie zawsze podaj, które.
2. **Dane:** skopiuj najbliższy wzorzec z `assets/` (`faktura-vat`, `-grosze`, `-brutto`, `-eur`, `-zwolniona`,
   `-odwrotne-obciazenie`, `korekta`). Kwoty jako napisy.
3. **Kontekst:** `python3 $SKILL_DIR/scripts/kontekst-faktury.py dane.json` (status nabywcy, kurs).
4. **XML:** `python3 $SKILL_DIR/scripts/buduj-fa3.py dane.json -o faktura.xml --raport-vat`.
5. **Kontrole:** `python3 $SKILL_DIR/scripts/audyt-fa3.py faktura.xml` i `ksef-narzedzia waliduj faktura.xml`: oba muszą być czyste.
6. **Wysyłka:** `ksef send online --invoice faktura.xml --wait-status --wait-upo --save-upo upo.xml`.
7. **Zapis i raport:** numer KSeF, status, UPO, środowisko; przy odrzuceniu kod i `hint` (`references/kody-odrzucenia.md`).

Szczegóły decyzji na każdym kroku: `references/przeplyw-pracy.md`.

## Przygotowanie sesji

`~` jest zamknięte do zapisu, a profil i sesja trafiają do `$HOME/.config/ksef-cli`. Keyringu brak, więc bez
`KSEF_CLI_TOKEN_STORE_KEY` sesja nie przetrwa do następnego wywołania (`AUTH_ERROR`, kod 3).

```bash
export HOME=$TMPDIR/ksef-dom KSEF_CLI_TOKEN_STORE_KEY='fraza-lokalna-zadania'
mkdir -p "$HOME"
ksef-narzedzia test-token --nip 5261040828 --opis "integracja-proba" --zapisz "$TMPDIR/tok.txt"
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active
KSEF_TOKEN=$(cat "$TMPDIR/tok.txt") ksef auth login-token
```

- Token klienta tylko w zmiennej `KSEF_TOKEN`, nigdy w `--ksef-token` (widoczny w `ps` i transkrypcie).
- NIP `Podmiot1` faktury musi być NIP kontekstu logowania (inaczej 410).
- NIP 5261040828 jest wspólnym, publicznym kontekstem TEST; widać w nim cudze faktury próbne.
- Tokenów produkcyjnych klienta nie ma wśród sekretów serwera; klient podaje własny plik 0600.

## Przepisy

Każdy przepis ustawia `HOME` na katalog przepisu, więc nie zostawia profili w koncie. Przepisy z siecią używają
TEST, a numer faktury jest unikalny w każdym uruchomieniu.

### Wersja

```bash przepis
export HOME=$PWD
ksef --version
# oczekiwane: ksef-cli 0.17.1
```

### Status Latarni w JSON

```bash przepis
export HOME=$PWD
ksef --json lighthouse status | jq -r '"ok=\(.ok) status=\(.data.status != null)"'
# oczekiwane: ok=true status=true
```

### Profil środowiska TEST

```bash przepis
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
ksef --json profile list | jq -r '.data.profiles[0] | "\(.name) \(.env) \(.base_url)"'
# oczekiwane: t TEST https://api-test.ksef.mf.gov.pl
```

### Polecenie bez logowania: AUTH_ERROR i kod 3

```bash przepis
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
ksef --json invoice list --from 2026-10-01 --to 2026-10-10 > wynik.json || echo "kod=$?"
jq -r '.errors[0].code' wynik.json
# oczekiwane: kod=3
# oczekiwane: AUTH_ERROR
```

### Grosze: VAT od sumy stawki, nie z wierszy

Sześć wierszy po 1,30 zł netto: VAT od sumy 7,80 to 1,79, a suma VAT z wierszy dałaby 1,80.

```bash przepis
python3 "$SKILL_DIR/scripts/buduj-fa3.py" "$SKILL_DIR/assets/faktura-grosze.json" -o f.xml --raport-vat 2>&1
grep -o '<P_14_1>[^<]*</P_14_1><P_15>[^<]*' f.xml
python3 "$SKILL_DIR/scripts/audyt-fa3.py" f.xml
ksef-narzedzia waliduj f.xml
# oczekiwane: VAT od sumy 1.79, suma VAT z wierszy 1.80  ROZNICA +0.01
# oczekiwane: <P_14_1>1.79</P_14_1><P_15>9.59
# oczekiwane: OK	f.xml
```

### Audyt łapie VAT policzony z wierszy

KSeF przyjąłby taką fakturę (schemat jej nie odrzuca), a audyt zgłasza błąd E04.

```bash przepis
python3 "$SKILL_DIR/scripts/buduj-fa3.py" "$SKILL_DIR/assets/faktura-grosze.json" -o f.xml
python3 -c "
t = open('f.xml', encoding='utf-8').read().replace('<P_14_1>1.79', '<P_14_1>1.80').replace('<P_15>9.59', '<P_15>9.60')
open('zla.xml', 'w', encoding='utf-8').write(t)"
ksef-narzedzia waliduj zla.xml
python3 "$SKILL_DIR/scripts/audyt-fa3.py" zla.xml || echo "kod=$?"
# oczekiwane: OK	zla.xml
# oczekiwane: E04 P_14_1=1.80, a VAT od sumy netto 7.80 to 1.79
# oczekiwane: kod=2
```

### Faktura w euro: VAT w złotych

```bash przepis
python3 "$SKILL_DIR/scripts/buduj-fa3.py" "$SKILL_DIR/assets/faktura-eur.json" -o eur.xml
grep -o '<P_14_1>[^<]*</P_14_1><P_14_1W>[^<]*</P_14_1W><P_15>[^<]*</P_15><KursWalutyZ>[^<]*' eur.xml
python3 "$SKILL_DIR/scripts/audyt-fa3.py" eur.xml
# oczekiwane: <P_14_1>609.49</P_14_1><P_14_1W>2669.38</P_14_1W><P_15>3259.44</P_15><KursWalutyZ>4.3797
# oczekiwane: OK	eur.xml
```

### Kurs i status nabywcy przed budową

```bash przepis
python3 "$SKILL_DIR/scripts/kontekst-faktury.py" "$SKILL_DIR/assets/faktura-eur.json"
# oczekiwane: nabywca: Czynny: ORLEN SPÓŁKA AKCYJNA
# oczekiwane: kurs: zgodny: kurs w danych 4.3797, NBP 4.3797 (195/A/NBP/2026 z 2026-10-07
```

### Korekta różnicowa

```bash przepis
python3 "$SKILL_DIR/scripts/buduj-fa3.py" "$SKILL_DIR/assets/korekta.json" -o kor.xml
grep -o '<P_13_1>[^<]*</P_13_1><P_14_1>[^<]*</P_14_1><P_15>[^<]*' kor.xml
python3 "$SKILL_DIR/scripts/audyt-fa3.py" kor.xml
ksef-narzedzia waliduj kor.xml
# oczekiwane: <P_13_1>-23.93</P_13_1><P_14_1>-5.50</P_14_1><P_15>-29.43
# oczekiwane: OK	kor.xml
```

### Polskie znaki i ampersand; zepsute litery tylko audyt widzi

```bash przepis
python3 "$SKILL_DIR/scripts/buduj-fa3.py" "$SKILL_DIR/assets/faktura-vat.json" -o f.xml
grep -o 'Żółć &amp; Spółka Sp. z o.o.' f.xml | head -n 1
python3 -c "
t = open('f.xml', encoding='utf-8').read().replace('Żółć', 'Żółć'.encode('utf-8').decode('latin-1'))
open('moj.xml', 'w', encoding='utf-8').write(t)"
ksef-narzedzia waliduj moj.xml
python3 "$SKILL_DIR/scripts/audyt-fa3.py" moj.xml || echo "kod=$?"
# oczekiwane: Żółć &amp; Spółka Sp. z o.o.
# oczekiwane: OK	moj.xml
# oczekiwane: E13 ślad podwójnego kodowania
# oczekiwane: kod=2
```

### Cykl na TEST: wysyłka z UPO, duplikat i odrzucenie schematu

```bash przepis
# limit: 300
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef-narzedzia test-token --nip 5261040828 --opis "przepis-skilla-ksef" --zapisz "$PWD/tok.txt" > /dev/null
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
KSEF_TOKEN=$(cat tok.txt) ksef auth login-token | grep -o 'saved: True'
python3 - <<PYTHON
import json
d = json.load(open("$SKILL_DIR/assets/faktura-grosze.json"))
d["numer"] = "FV/PRZEPIS/" + "$(date +%s%N)"
json.dump(d, open("dane.json", "w"), ensure_ascii=False)
PYTHON
python3 "$SKILL_DIR/scripts/buduj-fa3.py" dane.json -o f.xml
ksef --json send online --invoice f.xml --wait-status --wait-upo --save-upo upo.xml | jq -r '"status=\(.data.status_code) upo=\(.data.upo_bytes > 1000)"'
ksef --json send online --invoice f.xml --wait-status | jq -r '.errors[0].message' || true
python3 -c "
t = open('f.xml', encoding='utf-8').read().replace('FV/PRZEPIS/', 'FV/BRAKJST/').replace('<JST>2</JST>', '')
open('bezjst.xml', 'w', encoding='utf-8').write(t)"
ksef --json send online --invoice bezjst.xml --wait-status | jq -r '.errors[0].message' || true
# oczekiwane: saved: True
# oczekiwane: status=200 upo=true
# oczekiwane: Invoice processing failed with status 440.
# oczekiwane: Invoice processing failed with status 450.
```

### Pobieranie faktur zakupowych (limit godzinowy listy)

```bash przepis-bez-uruchomienia
# powód: lista faktur ma limit 20 zapytań na godzinę we wspólnym kontekście TEST, a przepisy skilla by go zużywały
python3 "$SKILL_DIR/scripts/pobierz-faktury.py" --od 2026-07-01 --do 2026-10-10 --katalog zakupy
```

### Wsad i logowanie podpisem

```bash przepis-bez-uruchomienia
# powód: wsad tworzy kilka faktur w sesji na wspólnym TEST przy każdym uruchomieniu; logowanie XAdES wymaga certyfikatu klienta
ksef send batch --dir wsad/ --wait-status --save-session partia1
ksef auth login-xades --help
```

## Pułapki

1. **Bez `KSEF_CLI_TOKEN_STORE_KEY`** sesja nie jest zapisywana; każde polecenie po logowaniu kończy się `AUTH_ERROR` (kod 3).
2. **`HOME`** przestaw na katalog zadania; `~` jest zamknięte do zapisu.
3. **Zakres `invoice list`** najwyżej 100 dni (`VALIDATION_ERROR`, kod 2); uprawnienia (`AUTH_ERROR`) są sprawdzane wcześniej.
4. **`--page-size`** 10–250, `--page-offset` to numer strony od 0.
5. **Zakupowe tylko z `--subject-type Subject2 --date-type PermanentStorage`**: po `Issue` gubisz faktury wystawione datą wsteczną.
6. **Limity:** lista 20 zapytań na godzinę, pobieranie 16 na minutę; `Retry-After` czytaj z `hint`.
7. **`send batch --wait-upo`** potrafi zwrócić `RETRY_EXHAUSTED` przy przyjętych fakturach, a `upo wait --batch-auto` wisi; patrz `references/sesje-wsad-i-limity.md`.
8. **PROD wysyła prawdziwe faktury**; ćwicz na `--env TEST`, a w raporcie zaznacz, że odpowiedzi TEST są fikcyjne.
9. **Latarnia** pokazuje też stare komunikaty bez `end`; oceniaj daty `start` i `published`.
10. **`--json`** stoi przed podpoleceniem (`ksef --json invoice list`); wynik ma `ok`, `command`, `profile`, `data`, `errors`, `meta`.
11. **Odrzucona faktura nie zajmuje numeru, przyjęta zajmuje go na stałe** (440 nawet przy zmienionej treści).

## Wynik jest dobry, gdy

`audyt-fa3.py` i `waliduj` czyste, `status_code` 200, numer KSeF i plik UPO zapisane przy fakturze, środowisko
podane, a dla korekty sprawdzona faktura pierwotna. Pełna lista kontrolna: `references/bledy-typowe-agenta.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | od zlecenia do UPO: kolejność kroków, kontrole i co zapisać w raporcie |
| [references/kwoty-i-zaokraglenia.md](references/kwoty-i-zaokraglenia.md) | faktura z kilkoma wierszami, ceny brutto, waluta; błędy E03 do E07 |
| [references/kody-odrzucenia.md](references/kody-odrzucenia.md) | `send` zwrócił `ok: false` (410, 440, 450 i błędy klienta), oraz co KSeF przyjmie mimo błędu |
| [references/korekty.md](references/korekty.md) | trzeba poprawić przyjętą fakturę |
| [references/faktury-zakupowe.md](references/faktury-zakupowe.md) | pobieranie faktur zakupowych i sprzedażowych, filtry, okna, limity |
| [references/sesje-wsad-i-limity.md](references/sesje-wsad-i-limity.md) | wysyłka wsadowa, UPO sesji, `429`, ponawianie po przerwaniu |
| [references/polskie-znaki-i-xml.md](references/polskie-znaki-i-xml.md) | dane z Excela lub CSV, `&` w nazwie, krzaczki w KSeF |
| [references/integracje.md](references/integracje.md) | biała lista VAT, kurs NBP, rejestry, kod klienta, zestawienia w `duckdb` |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | przed pierwszą wysyłką i przy nietypowym wyniku; lista kontrolna |
| [references/przyklady-rozpracowane.md](references/przyklady-rozpracowane.md) | cztery zlecenia od początku do końca z wynikami z TEST |
| [references/obowiazek-i-tryby-awaryjne.md](references/obowiazek-i-tryby-awaryjne.md) | terminy obowiązku klienta, skutki prawne wysyłki, awaria KSeF |
| [scripts/buduj-fa3.py](scripts/buduj-fa3.py) | zawsze, gdy powstaje XML faktury z danych JSON |
| [scripts/audyt-fa3.py](scripts/audyt-fa3.py) | przed każdą wysyłką: sumy, NIP, rachunek, daty, korekta, znaki |
| [scripts/kontekst-faktury.py](scripts/kontekst-faktury.py) | przed budową: status nabywcy w dniu faktury i zgodność kursu NBP |
| [scripts/pobierz-faktury.py](scripts/pobierz-faktury.py) | pobranie faktur z okresu do katalogu z indeksem, z obsługą limitów |
| [assets/faktura-vat.json](assets/faktura-vat.json) | wzór: trzy stawki, rachunek, KRS w stopce |
| [assets/faktura-grosze.json](assets/faktura-grosze.json) | wzór rozjazdu groszowego |
| [assets/faktura-brutto.json](assets/faktura-brutto.json) | wzór cen brutto (stawki 5 i 8, zapłacona kartą) |
| [assets/faktura-eur.json](assets/faktura-eur.json) | wzór faktury w walucie z kursem |
| [assets/faktura-zwolniona.json](assets/faktura-zwolniona.json) | wzór sprzedaży zwolnionej z podstawą prawną i stawki 8 |
| [assets/faktura-odwrotne-obciazenie.json](assets/faktura-odwrotne-obciazenie.json) | wzór odwrotnego obciążenia (stawka `oo`) |
| [assets/korekta.json](assets/korekta.json) | wzór korekty różnicowej |

NIP-y w `assets/` (5261040828, 7740001454) mają poprawną sumę kontrolną i służą do prób na TEST; nazwy firm są
zmyślone. Przy pracy dla klienta podstaw jego dane.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `SKILL.md`
