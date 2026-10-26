# skill: pwsh
# danaco-id: danaco-id-0321
# program: pwsh
# plik: scripts/szkielet-skryptu.ps1
# Wzorzec skryptu do automatyzacji: parametr obowiązkowy, błędy jako wyjątki, własny kod wyjścia.
param([Parameter(Mandatory=$true)][string]$Wejscie)
$ErrorActionPreference = 'Stop'
try {
    $dane = Get-Content $Wejscie -Raw | ConvertFrom-Json
    $suma = ($dane | Measure-Object -Property kwota -Sum).Sum
    "pozycji: $($dane.Count), suma: $suma"
    exit 0
} catch {
    [Console]::Error.WriteLine("Blad: $($_.Exception.Message)")
    exit 3
}
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwsh` · danaco-id-0321 · plik `scripts/szkielet-skryptu.ps1`
