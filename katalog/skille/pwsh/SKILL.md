---
name: pwsh
description: "Uruchamia, pisze i sprawdza skrypty PowerShell 7.6 na Linuksie: potok obiektowy, JSON, CSV i XML bez bibliotek, obsługa błędów z kodem wyjścia, parametry skryptu, równoległość ForEach-Object -Parallel, testy Pester, analiza składni oraz skrypty dla Windows wykonywane na maszynie testowej. Używaj zawsze, gdy klient przysłał plik .ps1 do przejrzenia, poprawienia albo przetestowania, trzeba przygotować skrypt administracyjny dla Windows, Microsoft 365 lub Azure, przetłumaczyć logikę między bash i PowerShell albo przetworzyć dane obiektowo zamiast parsować tekst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0321
  program: pwsh
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "7.6.6"
---

# pwsh

PowerShell 7 (.NET, wieloplatformowy) przekazuje w potoku obiekty, nie tekst: `Where-Object`,
`Sort-Object` i `Measure-Object` działają na polach liczbowych i datach bez `awk`. Na tym serwerze
służy do pracy nad skryptami klientów działających na Windows i do przetwarzania danych
strukturalnych; żywa infrastruktura klienta (Azure, Microsoft 365, WinRM) wymaga jego poświadczeń
i jest poza zasięgiem prób na serwerze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pwsh` → `/danaco-nexus/danaco-programs/bin/pwsh` |
| wersja | PowerShell 7.6.6 |
| kultura | `pl-PL`: `(1234.5).ToString()` daje `1234,5`, `N2` daje `1 234,50` ze spacją niełamliwą U+00A0 |
| moduły konta | `Install-PSResource -Scope CurrentUser` → `/danaco-nexus/danaco-cache/konta/<konto>/local/share/powershell/Modules` (admin ma Pester 5.7.1) |
| kolory | komunikaty błędów z kodami ANSI; w dziennikach ustaw `NO_COLOR=1` |
| Windows | maszyna testowa przez `danaco-srodowisko windows ssh` (PowerShell 5.1) — `references/windows-i-pester.md` |

Kiedy co innego: zwykłe skrypty powłoki na serwerze — `bash`; JSON w potoku — `jq`; logika
aplikacyjna — `python3`; Windows z interfejsem graficznym — strefa `windows` przez `danaco-srodowisko`.

## Wywołanie w automatyzacji

```bash
pwsh -NoLogo -NoProfile -NonInteractive -File skrypt.ps1 -Parametr wartosc
NO_COLOR=1 pwsh -NoProfile -NonInteractive -Command '…'   # czysty stderr w dzienniku
```

`-NoProfile` daje przewidywalne środowisko, `-NonInteractive` zamienia brak parametru obowiązkowego
w błąd zamiast pytania. W `-Command` w cudzysłowie basha `$` trzeba poprzedzić `\` — wygodniej
w apostrofach albo w pliku `.ps1`.

## Przepisy

### Szkielet skryptu z parametrem, JSON i kodem wyjścia

```bash przepis
cp "$SKILL_DIR/scripts/szkielet-skryptu.ps1" liczenie.ps1
echo '[{"kwota":100},{"kwota":23}]' > dane.json
pwsh -NoLogo -NoProfile -NonInteractive -File liczenie.ps1 -Wejscie dane.json
pwsh -NoProfile -NonInteractive -File liczenie.ps1 -Wejscie brak.json 2> blad.txt || echo "kod=$?"
# oczekiwane: pozycji: 2, suma: 123
# oczekiwane: kod=3
```

W `catch` nie używaj `Write-Error`, gdy `$ErrorActionPreference = 'Stop'`: sam `Write-Error` staje
się wtedy wyjątkiem i skrypt kończy się kodem 1, zanim dojdzie do `exit 3` (sprawdzone).

### Błędy niekrytyczne i kody programów zewnętrznych

```bash przepis
pwsh -NoProfile -NonInteractive -Command 'Get-Item /nie/ma 2>$null; "skrypt szedl dalej"; try { Get-Item /nie/ma -ErrorAction Stop } catch { "zlapane" }'
pwsh -NoProfile -NonInteractive -Command '& /usr/bin/false; "LASTEXITCODE=$LASTEXITCODE"'
# oczekiwane: skrypt szedl dalej
# oczekiwane: zlapane
# oczekiwane: LASTEXITCODE=1
```

Bez `-ErrorAction Stop` (albo `$ErrorActionPreference = 'Stop'`) większość cmdletów zgłasza błąd
niekrytyczny, którego `catch` nie łapie. Po programie zewnętrznym sprawdzaj `$LASTEXITCODE`,
nie `$?`.

### Kultura: liczby do plików i dla ludzi

```bash przepis
pwsh -NoProfile -NonInteractive -Command '(1234.5).ToString(); (1234.5).ToString([cultureinfo]::InvariantCulture); [int][char]((1234.5).ToString("N2")[1])'
# oczekiwane: 1234,5
# oczekiwane: 1234.5
# oczekiwane: 160
```

Do CSV, JSON i API zapisuj liczby w `InvariantCulture`; tekst dla ludzi w `pl-PL` ma separator
tysięcy U+00A0 (kod 160) — w oczekiwanych napisach testów pisz `` `u{00A0} ``.

### Głębokość ConvertTo-Json

```bash przepis
pwsh -NoProfile -NonInteractive -Command '@{a=@{b=@{c=@{d=1}}}} | ConvertTo-Json -Compress 3>$null; @{a=@{b=@{c=@{d=1}}}} | ConvertTo-Json -Compress -Depth 10'
# oczekiwane: {"a":{"b":{"c":"System.Collections.Hashtable"}}}
# oczekiwane: {"a":{"b":{"c":{"d":1}}}}
```

Domyślna głębokość 2 zamienia głębsze obiekty w nazwę typu i daje tylko ostrzeżenie — zawsze
`-Depth 10` przy strukturach zagnieżdżonych.

### Kontrola składni skryptu klienta bez uruchamiania

```bash przepis
printf 'Write-Host "start"\n$a = \n' > od-klienta.ps1
pwsh -NoProfile -NonInteractive -Command '$b = $null; [System.Management.Automation.Language.Parser]::ParseFile("$PWD/od-klienta.ps1", [ref]$null, [ref]$b) | Out-Null; "bledow: $($b.Count)"; $b[0].Message'
# oczekiwane: bledow: 1
# oczekiwane: You must provide a value expression following the '=' operator.
```

Parser nie wykonuje kodu — bezpieczny pierwszy krok przed uruchomieniem skryptu z zewnątrz.

### Równoległość z limitem

```bash przepis
pwsh -NoProfile -NonInteractive -Command '1..8 | ForEach-Object -Parallel { Start-Sleep -Milliseconds 200; $_ * 2 } -ThrottleLimit 4 | Measure-Object -Sum | ForEach-Object Sum'
# oczekiwane: 72
```

Każdy blok ma osobną przestrzeń zmiennych — wartości z zewnątrz przez `$using:zmienna`. Na
współdzielonym serwerze `-ThrottleLimit` najwyżej 4.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `catch` nie łapie błędu | błąd niekrytyczny | `-ErrorAction Stop` albo `$ErrorActionPreference = 'Stop'` |
| skrypt kończy się kodem 1 zamiast własnego | `Write-Error` w `catch` przy `Stop` | `[Console]::Error.WriteLine(…)`, potem `exit N` |
| sukces mimo błędu programu zewnętrznego | sprawdzanie `$?` | `if ($LASTEXITCODE -ne 0) { throw … }` |
| `System.Collections.Hashtable` w JSON | domyślne `-Depth 2` | `-Depth 10` |
| przecinek zamiast kropki w CSV | kultura `pl-PL` | `InvariantCulture` |
| kody `[31;1m` w dzienniku | kolorowanie błędów | `NO_COLOR=1` |
| `ActiveDirectory`, WMI, rejestr nie istnieją | PowerShell Core na Linuksie | test na maszynie Windows |
| `New-PSSession -HostName` do Windows zrywa się | Windows ma tylko PowerShell 5.1 bez podsystemu SSH | `-EncodedCommand` przez SSH, `references/windows-i-pester.md` |

## Pliki paczki

- `references/rownowazniki-i-bledy.md` — sięgaj przy tłumaczeniu skryptu między bash i PowerShell,
  przy przeglądzie obsługi błędów, walidacji JSON schematem i pracy z XML.
- `scripts/szkielet-skryptu.ps1` — sięgaj po niego jako punkt wyjścia każdego nowego skryptu
  `.ps1` (parametr obowiązkowy, `$ErrorActionPreference = 'Stop'`, kod wyjścia z `catch`).
- `references/windows-i-pester.md` — sięgaj, gdy skrypt trzeba uruchomić na prawdziwym Windows
  albo napisać i uruchomić testy Pester.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwsh` · danaco-id-0321 · plik `SKILL.md`
