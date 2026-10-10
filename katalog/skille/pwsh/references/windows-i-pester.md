---
skill: pwsh
danaco-id: danaco-id-0321
program: pwsh
plik: references/windows-i-pester.md
temat: "Skrypty PowerShell na maszynie testowej Windows i testy jednostkowe Pester"
---

# Windows i Pester

## Kiedy czytać ten plik

Gdy skrypt `.ps1` ma działać na prawdziwym Windows (cmdlety CIM, rejestr, usługi, dyski) i trzeba
go sprawdzić przed oddaniem klientowi, albo gdy trzeba napisać lub uruchomić testy Pester.

## Skrypt na maszynie testowej Windows

Maszynę Windows 11 uruchamia wyłącznie `danaco-srodowisko` (sesja z czystego wzorca, znika po
`stop`; szczegóły w skillu `maszyna-windows`). Windows ma tylko PowerShell 5.1 bez podsystemu
`powershell` w OpenSSH, więc `New-PSSession -HostName …` kończy się „The SSH transport process has
abruptly terminated”. Działa wzorzec „polecenie przez SSH, wynik jako JSON z powrotem”:

```bash
danaco-srodowisko windows start
danaco-srodowisko windows ssh 'Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | Select-Object DeviceID, @{n="WolneGB";e={[math]::Round($_.FreeSpace/1GB,1)}} | ConvertTo-Json -Compress' > dyski.json
pwsh -NoProfile -Command 'Get-Content dyski.json -Raw | ConvertFrom-Json | Format-Table -AutoSize'
danaco-srodowisko windows stop
```

Dłuższy skrypt prześlij katalogiem (`danaco-srodowisko windows przeslij <katalog>`) i uruchom
`powershell -NoProfile -File C:\praca\…\skrypt.ps1`. Przy przekazywaniu skryptu w jednym poleceniu
omijaj problemy z cudzysłowami przez `-EncodedCommand` (Base64 z UTF-16LE):

```powershell
$skrypt = { Get-Service | Where-Object Status -eq Running | Select-Object -First 3 Name | ConvertTo-Json -Compress }
$enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($skrypt.ToString()))
"powershell -NoProfile -EncodedCommand $enc"
```

Windows dorzuca na stderr strumień postępu w formacie CLIXML (`#< CLIXML … Preparing modules for
first use`) — odrzuć stderr albo zacznij skrypt od `$ProgressPreference = 'SilentlyContinue'`.
Różnice 5.1 kontra 7: brak `ForEach-Object -Parallel`, operatorów `??` i `?:`, `` `u{…} ``; domyślne
kodowanie plików to UTF-16 LE z BOM (`Out-File`) — jawnie `-Encoding utf8`.

## Testy Pester

Pester instaluj tylko do pamięci konta, z przypiętą wersją (katalog programu jest tylko do odczytu):

```bash
pwsh -NoProfile -Command 'Install-PSResource -Name Pester -Version 5.7.1 -Scope CurrentUser -TrustRepository -Quiet'
```

Moduł i testy:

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

Uruchomienie z kodem wyjścia i raportem NUnit dla CI:

```bash
pwsh -NoProfile -Command 'Import-Module Pester; $c = New-PesterConfiguration; $c.Run.Path = "."; $c.Run.Exit = $true; $c.TestResult.Enabled = $true; $c.TestResult.OutputPath = "wyniki.xml"; Invoke-Pester -Configuration $c'
```

Sprawdzone 01.10.2026: `Tests Passed: 3, Failed: 0` w 1,1 s, `wyniki.xml` w formacie NUnit 2.5,
kod wyjścia równy liczbie nieudanych testów. Spacja niełamliwa w `pl-PL` (U+00A0) jest najczęstszą
przyczyną „identycznych”, a jednak różnych napisów w asercjach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwsh` · danaco-id-0321 · plik `references/windows-i-pester.md`
