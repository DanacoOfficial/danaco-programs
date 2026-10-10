---
name: ksef-narzedzia
description: "Waliduje pliki XML faktur wobec oficjalnego schematu XSD FA(3) 1-0E bez sieci, loguje się na środowisko TEST KSeF wbudowanym certyfikatem testowym i pokazuje limity, generuje token KSeF TEST do zapisu w pliku 0600; paczka dodaje kontrolę merytoryczną faktury (sumy według stawek, P_15, ilość razy cena, NIP, IBAN, daty), której XSD nie robi. Używaj zawsze przed wysłaniem faktury do KSeF i gdy zadanie brzmi: sprawdź fakturę XML, czy faktura FA(3) jest poprawna, dlaczego KSeF odrzuca XML, token testowy KSeF do prób integracji, limity sesji KSeF."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; waliduj bez sieci, test-logowanie i test-token wymagają dostępu do api-test.ksef.mf.gov.pl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0103
  program: ksef-narzedzia
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "ksef2 0.22.2, XSD FA(3) 1-0E"
---

# ksef-narzedzia — walidacja FA(3) i token KSeF TEST

Skrypt Pythona (`dokumenty/api-pl/program/ksef_narzedzia.py`, biblioteka `ksef2` 0.22.2) z trzema
podpoleceniami. Wysyłkę, UPO i pobieranie faktur obsługuje osobny program `ksef`.

**Najważniejsza lekcja (sprawdzona 02.10.2026 na KSeF TEST):** faktura z błędną kwotą brutto przeszła walidację
XSD i została przyjęta przez KSeF z nadanym numerem. KSeF sprawdza tylko schemat. Faktury przyjętej nie da się
usunąć — błąd naprawia wyłącznie faktura korygująca. Dlatego przed wysyłką zawsze oba sprawdzenia:
`scripts/kontrola-fa3.py` (treść) i `ksef-narzedzia waliduj` (schemat).

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| poprawność XML wobec XSD FA(3), bez sieci | `ksef-narzedzia waliduj` |
| sumy, stawki, NIP, IBAN, daty w fakturze | `python3 $SKILL_DIR/scripts/kontrola-fa3.py` |
| token do prób integracji na TEST | `ksef-narzedzia test-token` |
| wysyłka, UPO, lista i pobieranie faktur, Latarnia | `ksef` |
| status VAT nabywcy, kurs do faktury w walucie | `biala-lista-vat`, `nbp-kursy do-faktury` |
| własny kod integracji | `python-api-pl` (biblioteki `ksef2`, `ksef_client`) |

## Wywołanie

```
ksef-narzedzia waliduj PLIK.xml [PLIK.xml …]
ksef-narzedzia test-logowanie [--nip NIP]
ksef-narzedzia test-token [--nip NIP] [--opis OPIS] [--zapisz PLIK]
python3 $SKILL_DIR/scripts/kontrola-fa3.py PLIK.xml [PLIK.xml …]
```

- `waliduj` wypisuje wiersz `OK` albo `BLAD` z komunikatem schematu na plik; kod 1, gdy którykolwiek jest błędny.
- `test-logowanie` i `test-token` działają wyłącznie na środowisku TEST (certyfikat testowy, bez klucza klienta).
  NIP 5261040828 jest powszechnie używany na publicznym TEST — widać tam cudze faktury próbne.
- `test-token --zapisz PLIK` zapisuje token z prawami 600 i wypisuje tylko numer referencyjny. Bez `--zapisz`
  token trafia na ekran — nie używaj tego w sesji agenta. `--opis` ma co najmniej 5 znaków.
- `kontrola-fa3.py`: kod 0 — bez błędów, 2 — błędy (uwagi nie zmieniają kodu).

Wzór poprawnej faktury: `/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml`.

## Przepisy

### Wzorcowa faktura przechodzi oba sprawdzenia

```bash przepis
F=/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
python3 "$SKILL_DIR/scripts/kontrola-fa3.py" "$F"
ksef-narzedzia waliduj "$F"
# oczekiwane: OK	/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
```

### Błąd kwot przechodzi XSD, a kontrola go łapie

```bash przepis
F=/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
sed -e 's#<P_15>1230.00</P_15>#<P_15>1203.00</P_15>#' -e 's#<P_8B>1.0000</P_8B>#<P_8B>2.0000</P_8B>#' "$F" > zla.xml
ksef-narzedzia waliduj zla.xml
python3 "$SKILL_DIR/scripts/kontrola-fa3.py" zla.xml || echo "kod=$?"
# oczekiwane: OK	zla.xml
# oczekiwane: P_15=1203.00, a suma netto + VAT = 1230.00
# oczekiwane: wiersz 1: ilosc 2.0000 x cena 1000.00 != wartosc 1000.00
# oczekiwane: kod=2
```

### Błąd schematu: NIP spoza wzorca

```bash przepis
F=/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
sed 's#<NIP>9876543210</NIP>#<NIP>0876543210</NIP>#' "$F" > zly-nip.xml
ksef-narzedzia waliduj zly-nip.xml || echo "kod=$?"
# oczekiwane: SCHEMAV_CVC_PATTERN_VALID
# oczekiwane: kod=1
```

### Brak JST i GV u nabywcy

```bash przepis
F=/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
grep -v -e '<JST>' -e '<GV>' "$F" > bez-jst.xml
ksef-narzedzia waliduj bez-jst.xml || echo "kod=$?"
# oczekiwane: Missing child element(s)
# oczekiwane: kod=1
```

### Termin płatności przed datą wystawienia

```bash przepis
F=/danaco-nexus/danaco-programs/dokumenty/api-pl/program/przyklad-fa3.xml
sed 's#<Termin>2026-10-12</Termin>#<Termin>2026-09-01</Termin>#' "$F" > termin.xml
python3 "$SKILL_DIR/scripts/kontrola-fa3.py" termin.xml || echo "kod=$?"
# oczekiwane: termin platnosci 2026-09-01 przed data wystawienia 2026-09-28
```

### Logowanie na TEST i limity

```bash przepis
ksef-narzedzia test-logowanie --nip 5261040828 | grep -E '"max_invoices"' | head -n 1
# oczekiwane: "max_invoices": 10000
```

### Token TEST zapisany w pliku 600

```bash przepis
ksef-narzedzia test-token --nip 5261040828 --opis "proba-skilla-ksef" --zapisz "$PWD/token.txt" | cut -d' ' -f1-2
stat -c '%a' token.txt
# oczekiwane: token zapisany:
# oczekiwane: 600
```

## Pułapki

1. **XSD nie sprawdza treści.** Sumy, stawki i NIP kontrahenta sprawdza `kontrola-fa3.py`; stawkę dla towaru
   i podzieloną płatność — księgowość.
2. **`JST` i `GV` w `Podmiot2`** są wymagane po `Adres`; zgubione przy kopiowaniu bloków dają `Missing child
   element(s)`.
3. **Zamiana sprzedawcy z nabywcą** przez podmianę całych elementów łamie kolejność schematu; przenoś tylko
   `DaneIdentyfikacyjne` i `Adres`.
4. **Token na ekranie** jest widoczny w transkrypcie; zawsze `--zapisz` z plikiem w `$TMPDIR` albo katalogu
   zadania i usuń go po pracy.
5. **TEST jest publiczny i współdzielony** — nie wysyłaj tam prawdziwych danych klientów.
6. **Wiersze w cenach brutto (`P_11A`)** skrypt kontroli tylko zgłasza jako uwagę, bez sprawdzania sum.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/budowa-fa3-i-bledy.md](references/budowa-fa3-i-bledy.md) | gdy generujesz XML FA(3), dobierasz pola sum do stawki, rodzaj faktury albo tłumaczysz błąd schematu |
| [scripts/kontrola-fa3.py](scripts/kontrola-fa3.py) | przed każdą wysyłką faktury: kontrola sum, NIP, IBAN, dat i danych korekty |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef-narzedzia` · danaco-id-0103 · plik `SKILL.md`
