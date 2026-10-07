# Ściągawka SPF/DMARC oraz typowe wzorce ryzyka w makrach VBA

## Odczytywanie wyniku checkdmarc: co oznaczają poszczególne pola

### SPF (Sender Policy Framework)

Rekord TXT w DNS wymieniający, które serwery mogą wysyłać pocztę w imieniu domeny:
```
v=spf1 include:_spf.google.com ~all
```
- `include:` — dołącza politykę innej domeny (np. dostawcy poczty).
- `~all` (soft fail) — poczta z niewymienionych serwerów **oznaczana jako podejrzana**, ale nie
  odrzucana automatycznie.
- `-all` (hard fail) — poczta z niewymienionych serwerów **powinna być odrzucona** — zalecane dla
  domen w pełni skonfigurowanych, niebędących „w budowie".
- Brak rekordu SPF w ogóle → `checkdmarc` zgłasza to jako istotne ostrzeżenie w sekcji `spf` wyniku
  JSON (pole `error`/`warnings`) — domena bez SPF jest łatwym celem podszywania się pod nią.

### DMARC (Domain-based Message Authentication, Reporting & Conformance)

Rekord TXT pod `_dmarc.domena.pl`:
```
v=DMARC1; p=reject; rua=mailto:raporty@domena.pl; pct=100
```
- `p=none` — tylko monitorowanie, żadnych działań przy niepowodzeniu SPF/DKIM (typowy pierwszy
  krok wdrożenia, docelowo powinien przejść w `quarantine`/`reject`).
- `p=quarantine` — poczta niepowodząca weryfikacji trafia do spamu.
- `p=reject` — poczta niepowodząca weryfikacji jest **odrzucana** na serwerze odbiorcy — najsilniejsza
  ochrona, zalecana wartość docelowa dla w pełni skonfigurowanej domeny produkcyjnej.
- `rua=mailto:...` — adres, na który wysyłane są zbiorcze raporty o nieudanych weryfikacjach —
  wartościowe źródło informacji o próbach podszywania się pod domenę klienta.

### Typowe ustalenia audytu i ich znaczenie dla klienta

| Ustalenie z `checkdmarc` | Ryzyko | Zalecenie |
|---|---|---|
| Brak rekordu SPF | Wysokie | Dodać `v=spf1 include:... -all` (albo `~all` na start) |
| SPF obecny, ale `+all` (wszystko dozwolone) | Krytyczne | Błąd konfiguracji — `+all` unieważnia cały sens SPF, zmienić natychmiast |
| Brak rekordu DMARC | Wysokie | Dodać choć `p=none` z `rua=` do monitorowania przed przejściem na `reject` |
| DMARC `p=none` na stałe (od lat) | Średnie | Domena tylko monitoruje, nie chroni — rozważyć eskalację do `quarantine`/`reject` |
| `dnssec: false` | Niskie–średnie | Zalecane wdrożenie DNSSEC u rejestratora domeny, nie zawsze krytyczne zależnie od profilu ryzyka klienta |
| MX bez wsparcia STARTTLS | Wysokie | Poczta może być przesyłana niezaszyfrowana między serwerami — do pilnej poprawy u dostawcy poczty |

## Katalog słów kluczowych olevba i ich typowe znaczenie

| Kategoria w wyniku olevba | Przykładowe słowa kluczowe | Znaczenie |
|---|---|---|
| `AutoExec` | `AutoOpen`, `Document_Open`, `Workbook_Open`, `Auto_Open`, nazwa funkcji podpiętej pod zdarzenie ActiveX (jak `Action_Click` w przepisie 5 głównego pliku) | Kod uruchamia się **bez dodatkowej akcji** ofiary poza otwarciem/interakcją z gotowym elementem — najwyższy priorytet analizy |
| `Suspicious` | `Shell`, `CreateObject`, `WScript.Shell`, `Environ`, `Kill`, `URLDownloadToFile`, `.Run` | Funkcje pozwalające na wykonanie poleceń systemowych, pobranie plików albo manipulację systemem plików |
| `IOC` (Indicator of Compromise) | adresy URL, adresy IP, nazwy plików wykonywalnych znalezione w zdekodowanym kodzie | Konkretne, możliwe do zablokowania na zaporze/w filtrze treści wskaźniki, jeśli plik faktycznie okaże się złośliwy |
| `Hex String` / `Base64 String` | ciągi zakodowane, automatycznie dekodowane przez `--decode` | Częsta technika ukrywania prawdziwej treści polecenia przed prostym przeglądem kodu makra |
| `VBA obfuscated strings` | konkatenacja fragmentów ciągu (`"po" & "wer" & "shell"`) | Kolejna technika unikania prostego wyszukiwania tekstowego (`grep`) — dlatego `olevba` analizuje **zdekodowaną** postać, nie surowy tekst pliku |

## Wzorzec: automatyczna bramka „czy plik biurowy jest bezpieczny do dalszego przetworzenia"

```bash
#!/bin/sh
# uzycie: ./sprawdz-zalacznik.sh plik.xlsm
PLIK="$1"
WYNIK=$(olevba -j "$PLIK" 2>/dev/null)
LICZBA_WYSOKIE=$(echo "$WYNIK" | python3 -c "
import json,sys
try:
    d = json.load(sys.stdin)
except Exception:
    print(0); sys.exit()
n = 0
for obj in d:
    if isinstance(obj, dict):
        for a in obj.get('analysis', []):
            if a.get('type') in ('AutoExec', 'Suspicious', 'IOC'):
                n += 1
print(n)
")
if [ "$LICZBA_WYSOKIE" -gt 0 ]; then
    echo "RYZYKO: $LICZBA_WYSOKIE wskaznikow wysokiego ryzyka w $PLIK — kwarantanna"
    exit 1
else
    echo "OK: brak wskaznikow wysokiego ryzyka w $PLIK"
    exit 0
fi
```

Ten wzorzec skryptu daje agentowi jedną, jednoznaczną bramkę (kod wyjścia 0/1) do wpięcia w
automatyczny potok przyjmowania załączników od klientów, bez ręcznego czytania pełnego raportu
tekstowego za każdym razem — pełny raport (`olevba PLIK` bez `-j`) warto zachować obok jako
dowód/dokumentację decyzji, gdy bramka zgłosi ryzyko.
