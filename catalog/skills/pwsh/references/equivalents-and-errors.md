---
skill: pwsh
danaco-id: danaco-id-0321
program: pwsh
plik: references/equivalents-and-errors.md
temat: "Równoważniki bash i PowerShell, $? kontra $LASTEXITCODE, poziomy obsługi błędów, szkielet skryptu, Test-Json, XML"
---

# Równoważniki bash i PowerShell oraz obsługa błędów

## Kiedy czytać ten plik

Gdy tłumaczysz skrypt klienta z bash na PowerShell albo odwrotnie, przeglądasz obsługę błędów
w cudzym `.ps1`, walidujesz JSON od klienta schematem albo czytasz konfigurację XML.

## Tabela równoważników dla szybkiego przejścia między powłokami

Przydatne przy przeglądzie/tłumaczeniu skryptu klienta między bash a PowerShell (częste zadanie:
klient ma skrypt `.ps1` z Windows, potrzebuje odpowiednika na Linuksie, albo odwrotnie):

| Zadanie | bash | PowerShell |
|---|---|---|
| Zmienna | `NAZWA=wartosc` | `$Nazwa = "wartosc"` |
| Zmienna środowiskowa | `export NAZWA=wartosc` | `$env:NAZWA = "wartosc"` |
| Warunek | `if [ "$a" = "b" ]; then ...; fi` | `if ($a -eq "b") { ... }` |
| Pętla po liście | `for i in a b c; do ...; done` | `foreach ($i in @("a","b","c")) { ... }` |
| Filtrowanie strumienia | `grep wzorzec` | `Where-Object { $_ -match "wzorzec" }` |
| Wybór kolumny/pola | `awk '{print $2}'` | `Select-Object -ExpandProperty NazwaPola` |
| Sortowanie | `sort -n` | `Sort-Object` (po typie natywnym, bez `-n`) |
| Liczenie wierszy | `wc -l` | `Measure-Object | Select -Expand Count` |
| Odczyt JSON | `jq '.pole'` | `Get-Content plik.json | ConvertFrom-Json | Select -Expand pole` |
| Test istnienia pliku | `[ -f plik ]` | `Test-Path plik` |
| Zmienna z wyniku polecenia | `` wynik=$(polecenie) `` | `$wynik = polecenie` (przypisanie z wywołania, potok jest natywnie obiektowy) |
| Konkatenacja stringów | `"$a$b"` | `"$a$b"` (identyczna interpolacja w cudzysłowie) |
| Funkcja | `nazwa() { ...; }` | `function Nazwa { ... }` |
| Obsługa błędu krytycznego | `set -e` + `trap` | `try`/`catch`/`-ErrorAction Stop` |
| Kod wyjścia ostatniego polecenia | `$?` | `$LASTEXITCODE` (programy zewnętrzne) / `$?` (cmdlet, bool) |

**Najważniejsza różnica koncepcyjna:** bash przekazuje w potoku BAJTY TEKSTU (trzeba je parsować —
`awk`/`cut`/`grep`/regex), PowerShell przekazuje OBIEKTY .NET z właściwościami (`Select-Object
-ExpandProperty`/dostęp `.Pole` bezpośrednio) — przy tłumaczeniu logiki z jednej powłoki na drugą nie
tłumacz linia-po-linii składniowo, tylko przemyśl, czy w PowerShellu w ogóle trzeba parsować tekst
(często nie trzeba, bo źródłowe polecenie od razu daje ustrukturyzowany obiekt).

## `$?` kontra `$LASTEXITCODE` — dokładny mechanizm (źródło częstych błędów w skryptach klienta)

```powershell
# $? - dotyczy POPRZEDNIEGO POLECENIA/CMDLETU POWERSHELLA (wartość logiczna)
Get-Item "/istnieje" | Out-Null
Write-Output "Po cmdlecie: $?"        # True

# $LASTEXITCODE - dotyczy POPRZEDNIEGO PROGRAMU ZEWNETRZNEGO (liczba, kod wyjscia procesu)
git status | Out-Null
Write-Output "Po programie zewnetrznym: $LASTEXITCODE"   # 0 (albo inny kod git)

# PULAPKA: $? PO programie zewnetrznym NIE zawsze odzwierciedla jego kod wyjscia bezposrednio -
# odzwierciedla, czy POTOK POWERSHELLA zakonczyl sie bez bledu (co jest INNYM pytaniem)
```

**Zalecany, bezpieczny wzorzec sprawdzania powodzenia programu zewnętrznego wywołanego z
PowerShella:**
```powershell
& zewnetrzny-program --jakas-flaga
if ($LASTEXITCODE -ne 0) {
    throw "zewnetrzny-program zakonczyl sie kodem $LASTEXITCODE"
}
```
Przy przeglądzie skryptu klienta, który sprawdza TYLKO `$?` po wywołaniu programu zewnętrznego (nie
`$LASTEXITCODE`), warto to oznaczyć jako potencjalny błąd — częsta, subtelna usterka przenoszona z
przyzwyczajeń bashowych (`$?` w bashu ZAWSZE oznacza kod wyjścia ostatniego polecenia, w PowerShellu
to inny mechanizm dla programów zewnętrznych).

## Głębsza obsługa błędów — trzy poziomy

1. **`-ErrorAction`** na pojedynczym wywołaniu cmdletu (`Stop`, `Continue` — domyślny, `SilentlyContinue`,
   `Ignore`) — kontrola punktowa, patrz przepis „Błędy niekrytyczne” w `SKILL.md`.
2. **`$ErrorActionPreference`** — zmienna globalna dla CAŁEGO skryptu, gdy nie chcesz dodawać
   `-ErrorAction Stop` do każdego wywołania osobno:
   ```powershell
   $ErrorActionPreference = "Stop"
   # od tej linii kazdy blad niekrytyczny cmdletu staje sie wyjatkiem
   ```
3. **`trap`** — globalny handler błędu dla całego zakresu (rzadziej używany niż `try`/`catch`, ale
   przydatny do jednego, scentralizowanego logowania błędów w długim skrypcie bez opakowywania
   każdego fragmentu w osobny `try`).

## Wzorzec: skrypt PowerShell jako narzędzie CLI z poprawną obsługą kodu wyjścia

Kompletny, bezpieczny szkielet do generowania/przeglądu skryptów `.ps1` dla klienta:

```powershell
param(
    [Parameter(Mandatory=$true)][string]$Wejscie,
    [string]$Wyjscie = "wynik.json"
)
$ErrorActionPreference = "Stop"
try {
    if (-not (Test-Path $Wejscie)) {
        throw "Plik wejsciowy nie istnieje: $Wejscie"
    }
    $dane = Get-Content $Wejscie -Raw | ConvertFrom-Json
    $dane | ConvertTo-Json -Depth 10 | Set-Content $Wyjscie
    Write-Output "Zapisano: $Wyjscie"
    exit 0
} catch {
    [Console]::Error.WriteLine("Blad: $($_.Exception.Message)")
    exit 1
}
```

Elementy warte skopiowania do każdego nowego skryptu: `$ErrorActionPreference = "Stop"` na początku,
`Parameter(Mandatory=$true)` zamiast ręcznego sprawdzania `if ($null -eq $Param)`, jawny `exit 0`/
`exit 1` na końcu obu gałęzi (nie polegaj na domyślnym kodzie wyjścia PowerShella, który bywa 0 nawet
po złapanym wyjątku, jeśli nie wywołasz `exit` jawnie).

## Walidacja JSON względem schematu (`Test-Json`)

Wbudowany cmdlet do sprawdzenia, czy dokument JSON pasuje do schematu JSON Schema, bez zewnętrznej
biblioteki — przydatne przy odbieraniu danych konfiguracyjnych od klienta przed ich dalszym
przetworzeniem:

```powershell
$schemat = @'
{
  "type": "object",
  "required": ["nazwa", "wersja"],
  "properties": {
    "nazwa": {"type": "string"},
    "wersja": {"type": "number"}
  }
}
'@
$dokument = '{"nazwa": "Nexus", "wersja": 1}'
Test-Json -Json $dokument -Schema $schemat   # True/False, z komunikatem bledu przy -ErrorAction Stop
```

Dobry pierwszy krok przed `ConvertFrom-Json` na danych z niepewnego źródła (plik dostarczony przez
klienta) — jawna walidacja strukturalna zamiast poleganiu na tym, że `ConvertFrom-Json` po prostu nie
rzuci wyjątku (co potwierdza tylko POPRAWNOŚĆ SKŁADNI JSON, nie zgodność ze spodziewanym kształtem
danych).

## Format XML — natywna obsługa bez dodatkowej biblioteki

```powershell
[xml]$dokument = Get-Content plik.xml
$dokument.katalog.produkt | ForEach-Object { Write-Output $_.nazwa }
$nowy = [xml]"<root><a>1</a></root>"
$nowy.Save("wynik.xml")
```
Rzutowanie `[xml]` na string/zawartość pliku daje natychmiastowy dostęp do struktury dokumentu przez
zwykłą notację właściwości (`$dokument.katalog.produkt`) — bez `xmllint`/parsera zewnętrznego,
przydatne przy pracy nad starszymi konfiguracjami klienta wciąż opartymi o XML (typowe dla
środowisk Windows/.NET, z którymi PowerShell naturalnie koresponduje).

## Dlaczego `-NoLogo -NoProfile -NonInteractive` w automatyzacji

Bez `-NoProfile` PowerShell wczytuje profil użytkownika (`$PROFILE`), co wydłuża start i uzależnia
wynik od stanu konta. Bez `-NoLogo` interaktywny baner trafia do przechwyconego wyjścia. Bez
`-NonInteractive` brak parametru obowiązkowego zatrzymuje skrypt na pytaniu zamiast zakończyć go
błędem. Wszystkie trzy dodawaj w każdym wywołaniu ze skryptu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwsh` · danaco-id-0321 · plik `references/equivalents-and-errors.md`
