---
name: pwsh
description: PowerShell 7 (wieloplatformowy, na Linuksie) — pełny język skryptowy z natywną obsługą JSON/CSV/XML, potokiem obiektowym (nie tekstowym jak bash) i bogatą biblioteką poleceń (cmdlet). Sięgaj po ten skill, gdy zadanie klienta jest opisane w PowerShellu (skrypty administracyjne Windows/Microsoft 365/Azure do PRZEJRZENIA, przepisania albo wykonania lokalnie na danych, które nie wymagają samego Windows), gdy potok obiektowy ułatwia przetwarzanie ustrukturyzowanych danych bardziej niż bash/awk, albo gdy trzeba wygenerować/zweryfikować skrypt .ps1 dla zespołu klienta pracującego na Windows. Zdalne sesje do prawdziwych maszyn Windows (WinRM) są POZA zasięgiem tej piaskownicy — patrz sekcja 4.
license: MIT (PowerShell 7 / PowerShell Core) — bez ograniczeń użycia komercyjnego.
---

# pwsh — PowerShell 7 na Linuksie

## 1. Do czego służy i kiedy sięgać

PowerShell 7 (`pwsh`, następca Windows PowerShell 5.1, w pełni wieloplatformowy i open source) to
język skryptowy, w którym potok (`|`) przekazuje między poleceniami **obiekty .NET**, nie tekst —
`Get-Process | Where-Object CPU -gt 10 | Sort-Object CPU` filtruje i sortuje po prawdziwych polach
liczbowych obiektu, bez parsowania tekstu jak w bashu. Na serwerze Nexusa ma to konkretne
zastosowanie: klienci Danaco administrujący środowiskiem Windows/Microsoft 365/Azure dostarczają albo
oczekują skryptów `.ps1` — agent musi umieć je czytać, poprawiać, testować logikę (na danych, nie na
żywej infrastrukturze Windows) i pisać nowe.

**Mocne strony:**
- Natywne `ConvertTo-Json`/`ConvertFrom-Json`, `Export-Csv`/`Import-Csv`, `ConvertTo-Xml` — bez
  bibliotek zewnętrznych, wbudowane w język.
- Potok obiektowy — `Where-Object`/`Select-Object`/`Sort-Object`/`Measure-Object`/`ForEach-Object`
  operują na właściwościach obiektów, nie na kolumnach tekstu rozdzielanych spacją.
- `Start-Job`/`Receive-Job` — proste zadania w tle bez pisania własnej logiki wątków.
- Spójna, przewidywalna obsługa błędów przez `try`/`catch`/`-ErrorAction Stop` (w przeciwieństwie do
  niejednolitych kodów wyjścia różnych narzędzi uniksowych).
- To JEDYNY sposób, żeby poprawnie zrozumieć i zmodyfikować kod klienta napisany w PowerShellu — bash
  nie jest tu zamiennikiem przy nietrywialnej logice.

**Kiedy NIE używać i czym zastąpić:**
- Proste przetwarzanie tekstu/plików na Linuksie bez potrzeby obiektowego potoku — `bash`/`awk`/`jq`
  są lżejsze i bardziej naturalne dla typowych zadań powłoki na tym serwerze.
- Realne zarządzanie żywą infrastrukturą Windows/Azure/M365 klienta (WinRM, `Invoke-Command
  -ComputerName`, moduły Az/ExchangeOnline łączące się z prawdziwym tenantem) — **niemożliwe w tej
  piaskownicy** (brak sieci poza pośrednikiem 80/443, brak WinRM, brak poświadczeń klienta) — agent
  może przygotować/zweryfikować SKŁADNIĘ takiego skryptu, nie wykonać go na prawdziwym celu.
- Zadanie czysto Pythonowe/Node — użyj natywnego środowiska tego języka, PowerShell nie jest tu
  lepszym wyborem tylko dlatego, że jest dostępny.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
pwsh --version
# PowerShell 7.6.6
```

Polecenie `pwsh` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/pwsh`. Agent Nexusa uruchamia go przez
`run_program` w piaskownicy zadania — katalog roboczy zadania jest miejscem na skrypty `.ps1` i pliki
danych. Sieć przez pośrednika `127.0.0.1:3128` na portach 80/443 ma znaczenie dla cmdletów sieciowych
(`Invoke-RestMethod`/`Invoke-WebRequest`) — ustaw zmienne `http_proxy`/`https_proxy` w środowisku
przed uruchomieniem `pwsh`, PowerShell na Linuksie honoruje te zmienne tak samo jak inne narzędzia
uniksowe. Program pracuje bez okna, na CPU, wykonanie skryptu kończy proces — bez procesów w tle poza
świadomie uruchomionymi `Start-Job` (posprzątaj `Remove-Job` po zakończeniu, przepis 6.7).

**Potwierdzona, przydatna cecha tej instalacji: domyślna kultura systemowa to `pl-PL`** (przepis
6.6) — formatowanie dat, liczb i komunikatów błędów jest już w polskiej konwencji bez dodatkowej
konfiguracji `Get-Culture`/`[CultureInfo]`.

**Moduł Pester (testy jednostkowe PowerShell) NIE jest zainstalowany domyślnie** (przepis 6.9,
`Get-Module -ListAvailable Pester` — pusty wynik) — jeśli zadanie wymaga uruchomienia istniejących
testów Pester klienta, sprawdź to przed obietnicą wykonania, zainstalowanie modułu wymagałoby sieci
(`Install-Module`, z Galerii PowerShell — przez pośrednika 80/443, nie testowane w tej sesji).

## 3. Przegląd flag i wzorców istotnych w praktyce

| Flaga/wzorzec | Działanie |
|---|---|
| `pwsh -Command "..."` | wykonanie polecenia/wyrażenia inline, bez pliku |
| `pwsh -File skrypt.ps1 -Param wartosc` | uruchomienie pliku z parametrami (`param()` w skrypcie) |
| `-NoLogo` | bez banera powitalnego (zawsze dodawaj w skryptach/automatyzacji) |
| `-NoProfile` | bez ładowania profilu użytkownika (szybszy start, przewidywalne środowisko — zawsze dodawaj) |
| `-ErrorAction Stop` | wymusza traktowanie błędu niekrytycznego jako wyjątku łapanego przez `try`/`catch` |
| `ConvertTo-Json -Depth N` | głębokość serializacji zagnieżdżonych obiektów (domyślnie płytka — częsta pułapka, przepis 6.8) |
| `$env:NAZWA` | odczyt/zapis zmiennej środowiskowej (współdzielona z powłoką wywołującą) |
| `$?` / `$LASTEXITCODE` | powodzenie ostatniego cmdletu PowerShell / kod wyjścia ostatniego programu zewnętrznego (dwa RÓŻNE mechanizmy, nie mylić) |

## 4. Krytyczne ograniczenie piaskownicy — brak dostępu do prawdziwego Windows

`pwsh` na tym serwerze to **PowerShell Core** (wieloplatformowy, .NET), nie Windows PowerShell —
moduły zależne od Windows (`ActiveDirectory`, WMI klasyczne, rejestr Windows) nie są dostępne, bo nie
ma pod spodem systemu Windows. Co ważniejsze dla agenta: **nawet gdyby moduły takie jak `Az`/
`ExchangeOnlineManagement`/`Microsoft.Graph` były zainstalowane, łączenie się z prawdziwym
środowiskiem klienta (Azure, Microsoft 365) wymaga uwierzytelnienia i sieci wykraczającej poza
pośrednik piaskownicy** — to zawsze poza zasięgiem samodzielnego wykonania w `run_program`. Realny,
bezpieczny zakres pracy agenta z PowerShellem w tym środowisku to: **analiza i pisanie skryptów,
testowanie logiki na lokalnych/przykładowych danych, walidacja składni** — nie wykonywanie operacji
na żywej infrastrukturze klienta. **Aktualizacja 01.10.2026**: konto serwera (nie piaskownica
`run_program`) ma dostęp do maszyny testowej Windows 11 – skrypty dla Windows uruchomisz tam przez SSH
(przepis 5.13, skill `maszyna-windows`).

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/pwsh/`, PowerShell 7.6.6.

### 5.1 Wersja i wykonanie inline
```bash
pwsh --version
pwsh -NoLogo -NoProfile -Command "Write-Output 'Nexus dziala'; 2+2"
```
**Wynik próby:** `PowerShell 7.6.6`, 0,11 s; polecenie inline → `Nexus dziala` i `4`, 0,42 s.

### 5.2 Skrypt z parametrem i konwersją JSON
```powershell
param([string]$Imie = "Swiat")
Write-Output "Witaj, $Imie!"
$dane = @{nazwa="Nexus"; wersja=1; aktywny=$true} | ConvertTo-Json
Write-Output $dane
```
```bash
pwsh -NoLogo -NoProfile -File skrypt.ps1 -Imie "Nexus"
```
**Wynik próby:** 0,43 s, `Witaj, Nexus!` + poprawny JSON, potem `ConvertFrom-Json` na tym samym
stringu odtwarza obiekt (`Z powrotem: Nexus`) — pełny cykl round-trip bez błędów.

### 5.3 Eksport/import CSV
```powershell
$dane = @([pscustomobject]@{Imie="Ala"; Wiek=30}, [pscustomobject]@{Imie="Ola"; Wiek=25})
$dane | Export-Csv -Path wynik.csv -NoTypeInformation
$wczytane = Import-Csv wynik.csv
```
**Wynik próby:** 0,45 s, plik CSV z nagłówkiem `"Imie","Wiek"` i dwoma wierszami, `Import-Csv`
poprawnie odtwarza 2 wiersze jako obiekty — round-trip bez utraty danych, bez zewnętrznej biblioteki.

### 5.4 Obsługa błędów z własnym kodem wyjścia
```powershell
try {
    Get-Item "/nieistniejacy/plik/xyz" -ErrorAction Stop
} catch {
    Write-Output "Zlapano blad: $($_.Exception.Message)"
    exit 2
}
```
**Wynik próby:** 0,49 s, kod wyjścia **2** (potwierdzone przez wrapper pomiaru czasu), komunikat
`Zlapano blad: Cannot find path '/nieistniejacy/plik/xyz' because it does not exist.` —
`-ErrorAction Stop` jest KLUCZOWE: bez niego wiele cmdletów zgłasza błąd niekrytyczny (nie
przechwytywany przez zwykłe `catch`) zamiast zatrzymać wykonanie.

### 5.5 Wywołanie REST do lokalnego serwera (bez sieci zewnętrznej)
```powershell
$wynik = Invoke-RestMethod -Uri "http://127.0.0.1:18096/dane.json"
Write-Output "Status z API: $($wynik.status)"
```
**Wynik próby:** 0,56 s, `Status z API: ok` — `Invoke-RestMethod` automatycznie parsuje JSON do
obiektu PowerShell (bez ręcznego `ConvertFrom-Json`), w przeciwieństwie do `Invoke-WebRequest`, który
zwraca surową odpowiedź HTTP.

### 5.6 Kultura systemowa i zmienne środowiskowe
```powershell
Write-Output (Get-Date -Year 2026 -Month 9 -Day 28).ToString("yyyy-MM-dd")
Write-Output ([System.Globalization.CultureInfo]::CurrentCulture.Name)
$env:ZMIENNA_TEST = "wartosc-z-powloki"
```
**Wynik próby:** 0,40 s, `2026-09-28`, **`pl-PL`** (kultura systemowa serwera to polska, bez żadnej
dodatkowej konfiguracji), zmienna środowiskowa ustawiona i odczytana poprawnie w tym samym procesie.

### 5.7 Zadanie w tle (`Start-Job`)
```powershell
$job = Start-Job -ScriptBlock { Start-Sleep -Seconds 1; "gotowe" }
Wait-Job $job | Out-Null
Receive-Job $job
Remove-Job $job
```
**Wynik próby:** 0,3–1,5 s (zależnie od `Start-Sleep`), `Wynik zadania w tle: gotowe` — proste
zadania w tle bez pisania własnej logiki wątków/procesów; **zawsze `Remove-Job` po odebraniu wyniku**,
żeby nie zostawiać zakończonych zadań w tabeli zadań procesu.

### 5.8 Potwierdzona pułapka: domyślna głębokość `ConvertTo-Json`
```powershell
$dane = @{a=@{b=@{c=1}}}
$dane | ConvertTo-Json -Depth 1
$dane | ConvertTo-Json -Depth 5
```
**Wynik próby:** przy `-Depth 1` — **ostrzeżenie** `WARNING: Resulting JSON is truncated as
serialization has exceeded the set depth of 1.` i wynik `{"a": {"b": "System.Collections.Hashtable"}}`
— zagnieżdżony obiekt na głębokości 2 zamieniony na SUROWY STRING nazwy typu .NET zamiast rozwinięty!
Przy `-Depth 5` wynik jest poprawny i pełny. **Zawsze jawnie ustawiaj `-Depth`** dla zagnieżdżonych
struktur (obiekty konfiguracji, drzewa danych) — domyślna głębokość (2) po cichu obcina dane bez
błędu krytycznego, tylko ostrzeżeniem łatwym do przeoczenia w dłuższym logu.

### 5.9 Sprawdzenie dostępnych modułów przed poleganiem na nich
```powershell
Get-Module -ListAvailable | Select-Object -First 10 Name
Get-Module -ListAvailable Pester | Select-Object Name,Version
```
**Wynik próby:** pierwsza lista pokazuje moduły bazowe (`Microsoft.PowerShell.*`, `PSReadLine`,
`PackageManagement`, `PowerShellGet`); druga (Pester) zwraca **pusty wynik** — Pester nie jest
zainstalowany. Zawsze sprawdzaj tym wzorcem dostępność modułu klienta PRZED napisaniem skryptu, który
go zakłada.

### 5.10 Potok obiektowy: filtrowanie i agregacja bez parsowania tekstu
```powershell
$liczby = 1..10
$parzyste = $liczby | Where-Object { $_ % 2 -eq 0 }
$suma = ($liczby | Measure-Object -Sum).Sum
```
**Wynik próby:** 0,40 s, `Parzyste: 2,4,6,8,10`, `Suma: 55` — `Where-Object`/`Measure-Object`
operują na wartościach liczbowych bezpośrednio, bez `awk`/regex jak w bashu.

### 5.11 Wyrażenia regularne z nazwanymi grupami, `-replace` i pomiar czasu
```powershell
$re = [regex]::Match("Faktura FV/2026/09/123 kwota 1234.56 PLN", 'FV/(?<rok>\d+)/(?<mies>\d+)/(?<nr>\d+)')
"Rok: $($re.Groups['rok'].Value) Numer: $($re.Groups['nr'].Value)"
"1234.56 PLN" -replace "PLN", "zl"
$czas = Measure-Command { 1..100000 | ForEach-Object { $_ * 2 } | Out-Null }
```
**Wynik próby:** 0,55 s łącznie — `Rok: 2026 Numer: 123` (grupy nazwane `.NET` regexu dostępne przez
`.Groups["nazwa"]`, wygodniejsze niż numerowane grupy `$1`/`$2` z `sed`/`grep`); `-replace` zwrócił
`1234.56 zl`; `Measure-Command` na pętli 100 000 elementów: **334 ms** — precyzyjny, wbudowany
pomiar czasu bloku kodu bez ręcznego `Get-Date`/odejmowania znaczników czasu jak w bashu.

### 5.12 Obiekty, sortowanie i pułapka formatowania liczb w kulturze systemowej
```powershell
$dane = @(
  [PSCustomObject]@{Nazwa="Jan"; Kwota=120.50},
  [PSCustomObject]@{Nazwa="Ewa"; Kwota=340.00}
)
$dane | Sort-Object -Property Kwota -Descending | Format-Table -AutoSize
```
**Wynik próby:** tabela posortowana poprawnie malejąco (Ewa 340, Jan 120,50), ALE wartości liczbowe
wypisane z **przecinkiem jako separatorem dziesiętnym** (`340,000`, `120,500`) mimo że w kodzie
źródłowym użyto kropki — **potwierdzona pułapka kultury systemowej**: `Format-Table`/`ToString()`
domyślnie formatują liczby wg bieżącej kultury (`Get-Culture`) skonfigurowanej w systemie (tu:
polskiej, przecinek dziesiętny), nie wg zapisu w kodzie źródłowym skryptu — przy generowaniu pliku
CSV/JSON do dalszego przetwarzania maszynowego zawsze wymuszaj kulturę niezmienniczą
(`[System.Globalization.CultureInfo]::InvariantCulture`) albo jawne `.ToString("F2",
[cultureinfo]::InvariantCulture)`, inaczej odbiorca oczekujący kropki dostanie przecinek.

### 5.13 Skrypt PowerShell na prawdziwym Windows (maszyna testowa) z wynikiem jako obiekty (sprawdzone 01.10.2026)

Na serwerze działa maszyna testowa Windows 11 (skill `maszyna-windows`, SSH na `127.0.0.1:12222`). Zdalna
sesja PowerShell przez SSH (`New-PSSession -HostName …`) **nie działa** – Windows ma tylko PowerShell 5.1
bez podsystemu `powershell` w OpenSSH (`The SSH transport process has abruptly terminated`). Działa
wzorzec „skrypt jako zakodowane polecenie + JSON z powrotem”:
```powershell
$skrypt = { Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
  Select-Object DeviceID, @{n="WolneGB";e={[math]::Round($_.FreeSpace/1GB,1)}}, @{n="RazemGB";e={[math]::Round($_.Size/1GB,1)}} |
  ConvertTo-Json -Compress }
$enc  = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($skrypt.ToString()))
$json = ssh -i /danaco-nexus/danaco-user/admin/.ssh/serwery_ed25519 -p 12222 -o LogLevel=ERROR danaco@127.0.0.1 "powershell -NoProfile -EncodedCommand $enc" 2>$null
$dyski = $json | ConvertFrom-Json
$dyski | Format-Table -AutoSize           # C:  36,600  62,900
"Wolne łącznie: {0} GB" -f ($dyski | Measure-Object WolneGB -Sum).Sum     # Wolne łącznie: 36,6 GB
```
`-EncodedCommand` (Base64 z UTF-16LE) omija wszystkie problemy z cudzysłowami między bash, ssh i
PowerShell. Na stderr Windows dorzuca strumień postępu w formacie CLIXML (`#< CLIXML … Preparing modules
for first use`) – przekieruj `2>$null` albo zacznij skrypt od `$ProgressPreference='SilentlyContinue'`.
Liczby po stronie Linuksa formatowane są w kulturze `pl-PL` (36,6).

### 5.14 Testy jednostkowe Pester – moduł doinstalowany do pamięci konta

```bash
pwsh -NoProfile -c 'Install-PSResource -Name Pester -Version 5.7.1 -Scope CurrentUser -TrustRepository -Quiet'   # 1,5 s
# ModuleBase: /danaco-nexus/danaco-cache/konta/admin/local/share/powershell/Modules/Pester/5.7.1   (~/.local → pamięć konta)
```
```powershell
# Kwoty.psm1
function Get-Brutto { param([decimal]$Netto, [decimal]$Stawka = 0.23) [math]::Round($Netto * (1 + $Stawka), 2) }
function Format-Zloty { param([decimal]$Kwota) $Kwota.ToString('N2', [Globalization.CultureInfo]'pl-PL') + ' zł' }
Export-ModuleMember -Function Get-Brutto, Format-Zloty
# Kwoty.Tests.ps1
BeforeAll { Import-Module "$PSScriptRoot/Kwoty.psm1" -Force }
Describe 'Kwoty' {
    It 'brutto 23%' { Get-Brutto -Netto 100 | Should -Be 123 }
    It 'brutto 8%'  { Get-Brutto -Netto 10 -Stawka 0.08 | Should -Be 10.8 }
    It 'format zł'  { Format-Zloty 1234.5 | Should -Be "1`u{00A0}234,50 zł" }
}
```
```bash
pwsh -NoProfile -c 'Import-Module Pester; $c = New-PesterConfiguration; $c.Run.Path = "."; $c.Run.Exit = $true;
  $c.TestResult.Enabled = $true; $c.TestResult.OutputPath = "wyniki.xml"; Invoke-Pester -Configuration $c'
# Tests Passed: 3, Failed: 0 … (1,1 s); wyniki.xml w formacie NUnit 2.5; kod wyjścia 0 / liczba błędów
```
`.NET` w kulturze `pl-PL` wstawia **spację niełamliwą (U+00A0, kod 160)** jako separator tysięcy –
sprawdzone: `[int[]][char[]](Format-Zloty 1234.5)` → `49 160 50 51 52 …`. W oczekiwanych tekstach pisz
`` `u{00A0} `` (PowerShell 7). Moduły instaluj tylko `-Scope CurrentUser` (pamięć konta) – katalog
programu jest tylko do odczytu, a moduły dla wszystkich to decyzja właściciela.

### 5.15 Równoległość: `ForEach-Object -Parallel`

```bash
pwsh -NoProfile -c '1..8 | ForEach-Object -Parallel { Start-Sleep -Milliseconds 500; $_ } -ThrottleLimit 8 | Measure-Object'
# Count 8 w 0,87 s (sekwencyjnie byłoby 4 s)
```
Każdy blok działa w osobnym wątku i przestrzeni zmiennych – wartości z zewnątrz przekazuj przez
`$using:zmienna`. Na wspólnym serwerze ustaw `-ThrottleLimit` (domyślnie 5), przy operacjach sieciowych i
dyskowych 4–8.

## 6. Jakość, wydajność, limity, pułapki

- **`-Depth` w `ConvertTo-Json`** (przepis 5.8) — najczęstsza, cicha pułapka przy strukturach
  zagnieżdżonych głębiej niż 2 poziomy.
- **`-ErrorAction Stop` konieczne do `try`/`catch`** (przepis 5.4) — wiele cmdletów domyślnie zgłasza
  błąd "niekrytyczny", który omija zwykły `catch`.
- **`$?` a `$LASTEXITCODE`** — `$?` odzwierciedla powodzenie ostatniego cmdletu PowerShell (bool),
  `$LASTEXITCODE` kod wyjścia ostatniego URUCHOMIONEGO PROGRAMU ZEWNĘTRZNEGO (liczba) — mylenie tych
  dwóch przy sprawdzaniu powodzenia zewnętrznego polecenia (np. `git`/`docker` wywołanego z
  PowerShella) to częsty błąd w skryptach klienta wart wychwycenia przy przeglądzie kodu.
- **Brak Pester domyślnie** (przepis 5.9) — sprawdź przed obietnicą uruchomienia testów klienta.
- **Zero dostępu do prawdziwej infrastruktury Windows/Azure/M365** (sekcja 4) — zawsze jasno
  komunikuj tę granicę przy zadaniach dotyczących automatyzacji chmurowej klienta.
- **Wydajność:** start interpretera i proste skrypty to 0,1–0,6 s — narzut startu .NET jest
  zauważalny (wolniejszy niż `bash`/`python3` na trywialnych zadaniach), ale nieistotny dla
  realnych zadań administracyjnych.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Analiza skryptu klienta przed modyfikacją:** przeczytaj cały plik `.ps1`, zwróć uwagę na
  `$LASTEXITCODE`/`-ErrorAction`/głębokość JSON (pułapki wyżej) jako pierwsze podejrzane miejsca.
- **Dane wejściowe/wyjściowe współdzielone z resztą serwera:** `jq` do dalszej obróbki JSON
  wygenerowanego przez `pwsh` po stronie powłoki uniksowej, `sqlite3` jeśli skrypt PowerShell
  eksportuje dane do bazy.
- **Weryfikacja wyniku:** kod wyjścia procesu (`echo $?` w bash po `pwsh -File ...`), oraz jawne
  `exit N` w samym skrypcie `.ps1` dla precyzyjnej sygnalizacji (przepis 5.4) — nie polegaj
  wyłącznie na obecności/braku wyjątku bez jawnego kodu wyjścia w skryptach uruchamianych z zewnątrz.

## Checklista

- [ ] `pwsh -NoProfile -NonInteractive` w skryptach agenta; `-File skrypt.ps1` zamiast długich `-c`.
- [ ] `$ErrorActionPreference = 'Stop'` i `try/catch` z `exit <kod>` – bez tego błędy nie zatrzymują skryptu.
- [ ] Dane wymieniaj jako obiekty/JSON (`ConvertTo-Json -Depth 10`, `ConvertFrom-Json`), nie jako tekst tabel.
- [ ] Kultura: liczby i daty do plików w `InvariantCulture` (`.ToString([cultureinfo]::InvariantCulture)`),
      dla ludzi – `pl-PL` (pamiętaj o U+00A0 w separatorach).
- [ ] Moduły dodatkowe (`Pester`, `PSScriptAnalyzer`) tylko `-Scope CurrentUser`; wersje przypięte
      (`-Version`), lista modułów w README projektu.
- [ ] Skrypty dla Windows sprawdzone na maszynie testowej (przepis 5.13) przed oddaniem klientowi.

## Ścieżka nauki

1. Przepisy 5.1–5.4 – wykonanie, parametry, JSON, CSV, błędy i kody wyjścia.
2. Przepisy 5.5–5.10 – REST, kultura, zadania w tle, głębokość JSON, moduły, potok obiektowy.
3. Przepisy 5.11–5.12, 5.15 – wyrażenia regularne, formatowanie liczb, równoległość.
4. Przepisy 5.13–5.14 – Windows przez SSH i testy Pester.

Zasada: w PowerShellu (Linux i Windows) przekazuj między poleceniami obiekty, nie tekst – formatuj (`Format-Table`, `-f`) dopiero na samym
końcu, dla człowieka albo do raportu (CSV, HTML).

## 8. Licencja

PowerShell 7 jest na licencji **MIT** — pełna swoboda użycia komercyjnego, bez ograniczeń.
