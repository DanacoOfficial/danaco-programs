---
name: gus-regon
description: "Pobiera z bazy REGON GUS (usługa BIR 1.1) nazwę, adres, REGON, NIP, formę prawną, daty działalności i kody PKD firmy albo osoby prowadzącej działalność, wyszukując po NIP, REGON lub KRS. Bez klucza GUS_BIR_KLUCZ łączy się ze środowiskiem testowym GUS z fikcyjnymi adresami. Używaj zawsze, gdy zadanie brzmi: dane kontrahenta do faktury lub umowy po NIP, kody PKD firmy, forma prawna, czy działalność została zakończona lub zawieszona, uzupełnij formularz firmy, dane jednoosobowej działalności z REGON."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do internetu (HTTPS); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0101
  program: gus-regon
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "RegonAPI 1.1.1"
---

# gus-regon — baza REGON GUS (BIR 1.1)

Skrypt Pythona (`dokumenty/api-pl/program/gus_regon.py`) na bibliotece RegonAPI 1.1.1 (SOAP, zeep). Wyszukuje
podmiot po NIP, REGON albo KRS i pobiera pełne raporty: dane ogólne i PKD.

**Stan klucza 10.10.2026:** na danaco-nexus nie ma klucza produkcyjnego (`GUS_BIR_KLUCZ`,
`GUS_BIR_KLUCZ_PLIK`). Program łączy się wtedy ze środowiskiem testowym GUS i wypisuje na stderr
`srodowisko TESTOWE GUS (dane testowe)`. Nazwa, NIP i REGON bywają prawdziwe, ale adres jest fikcyjny
(`ul. Test-Krucza`). Takiego wyniku nie podawaj jako danych kontrahenta; w raporcie napisz, że pochodzi ze
środowiska testowego, i uzupełnij adres z `biala-lista-vat` albo `api-pl krs`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| PKD, forma prawna, daty działalności, osoby fizyczne z działalnością | `gus-regon` (z kluczem produkcyjnym) |
| adres i status VAT z danych produkcyjnych bez klucza | `biala-lista-vat nip` |
| reprezentacja, likwidacja, zaległości spółki | `api-pl krs` |
| jednoosobowa działalność z danymi kontaktowymi | `api-pl ceidg` (token CEIDG) |
| własny kod integracji (biblioteka `RegonAPI`) | `python-api-pl` |

## Wywołanie

```
gus-regon nip NIP | regon REGON | krs NUMER_KRS
gus-regon raport REGON [--typ P|F|LP|LF|BIR11…] [--pkd]
```

- Wynik zawsze jest listą JSON. Typ podmiotu (`Typ`: P, F, LP, LF) z wyszukania wybiera raport.
- `raport` przyjmuje tylko REGON: najpierw `nip` albo `krs`, potem `raport` z polem `Regon`.
- Błąd GUS (`ErrorCode`, np. 4 — nie znaleziono) przychodzi jako JSON z kodem wyjścia 0; sprawdzaj pole.
- Kod 1: brak pliku klucza, klucz odrzucony, zła nazwa raportu, błąd połączenia. Kod 3: pusta odpowiedź.

## Przepisy

Podmiot wzorcowy: Główny Urząd Statystyczny, NIP 5261040828, REGON 000331501. Przepisy działają bez klucza,
więc pokazują środowisko testowe.

### Wyszukanie po NIP i oznaczenie środowiska

```bash przepis
gus-regon nip 5261040828 2> komunikat.txt | jq -r '.[0] | "\(.Regon) \(.Typ) \(.Ulica)"'
cat komunikat.txt
# oczekiwane: 000331501 P ul. Test-Krucza
# oczekiwane: srodowisko TESTOWE GUS
```

### Kody PKD z raportu

```bash przepis
gus-regon raport 000331501 --typ P --pkd 2>/dev/null | jq -r '.[] | select(.praw_pkdPrzewazajace == "1") | .praw_pkdKod'
# oczekiwane: 8411Z
```

### Forma prawna i data powstania

```bash przepis
gus-regon raport 000331501 --typ P 2>/dev/null | jq -r '.[0] | "\(.praw_szczegolnaFormaPrawna_Nazwa) | \(.praw_dataPowstania)"'
# oczekiwane: ORGANY WŁADZY, ADMINISTRACJI RZĄDOWEJ | 1975-12-15
```

### Łańcuch NIP, REGON, raport

```bash przepis
regon=$(gus-regon nip 7342867148 2>/dev/null | jq -r '.[0].Regon')
echo "REGON $regon"
gus-regon raport "$regon" --typ P --pkd 2>/dev/null | jq -r '.[] | select(.praw_pkdPrzewazajace == "1") | .praw_pkdKod'
# oczekiwane: REGON 492707333
```

### Raport z NIP zamiast REGON

```bash przepis
gus-regon raport 5261040828 --typ P 2>/dev/null | jq -r '.[0].ErrorCode'
# oczekiwane: 4
```

### Brak podmiotu jako JSON z kodem 0

```bash przepis
gus-regon nip 1234567890 2>/dev/null | jq -e 'all(.[]; has("ErrorCode") | not)' >/dev/null || echo "nie znaleziono"
# oczekiwane: nie znaleziono
```

### Odrzucony klucz nie jest wypisywany

```bash przepis
GUS_BIR_KLUCZ=klucz-probny-niewazny gus-regon nip 5261040828 2>&1 || echo "kod=$?"
# oczekiwane: klucz odrzucony przez GUS
# oczekiwane: kod=1
```

### Dane produkcyjne z kluczem

```bash przepis-bez-uruchomienia
# powód: wymaga klucza produkcyjnego GUS BIR (brak na serwerze, dostarcza właściciel)
GUS_BIR_KLUCZ_PLIK=/ścieżka/klucz-gus gus-regon nip 5261040828
```

## Pułapki

1. **Środowisko testowe bez klucza.** Adres fikcyjny, a komunikat o tym jest tylko na stderr; przy `2>/dev/null`
   znika. Zawsze odnotuj środowisko w wyniku.
2. **`raport` z NIP** daje `ErrorCode 4`, nie błąd składni.
3. **Błędy GUS z kodem 0.** Sprawdzaj `ErrorCode` w JSON, nie sam kod wyjścia.
4. **Klucz w wierszu polecenia** trafia do historii powłoki i `ps`; używaj `GUS_BIR_KLUCZ_PLIK` z plikiem 0600.
5. **Wynik po KRS ma 9-cyfrowy REGON** (`492707333`), a odpis KRS — 14 cyfr z `00000`; to ten sam podmiot.
6. **Dane GUS nie mówią o zadłużeniu ani reprezentacji.** Do oceny ryzyka służy `api-pl krs` (działy 4 i 6).

## Raport z użycia

Podaj: identyfikator wejściowy, środowisko (testowe albo produkcyjne), REGON, nazwę, formę prawną, PKD
przeważające, daty zawieszenia lub zakończenia działalności (jeśli są) i datę pobrania.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/reports-and-fields.md](references/reports-and-fields.md) | gdy wybierasz raport (P, F, LP, LF, PKD), czytasz pola wyniku, dostajesz `ErrorCode` albo konfigurujesz klucz produkcyjny |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gus-regon` · danaco-id-0101 · plik `SKILL.md`
