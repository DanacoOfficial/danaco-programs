---
skill: maszyna-windows
danaco-id: danaco-id-1038
program: maszyna-windows
plik: references/diagnosis.md
temat: "Diagnoza padających programów na Windows: kody błędów, dziennik zdarzeń, Defender"
---

# Diagnoza programu na Windows

Kiedy czytać ten plik: program zbudowany w maszynie albo dostarczony przez klienta nie uruchamia się, zamyka się bez komunikatu albo wraca dziwnym kodem.

## Kody wyjścia

| Kod | Stała | Znaczenie i naprawa |
|---|---|---|
| -1073741515 (0xC0000135) | STATUS_DLL_NOT_FOUND | brak biblioteki; program z `/MD` bez VC++ Redistributable: zbuduj z `/MT` albo skopiuj DLL obok |
| -1073741701 (0xC000007B) | STATUS_INVALID_IMAGE_FORMAT | mieszanie 32 i 64 bit w programie i bibliotekach |
| -1073741819 (0xC0000005) | naruszenie dostępu | błąd w programie; zdarzenie Application, Id 1000 wskazuje moduł |
| -1073740791 (0xC0000409) | stack buffer overrun | przepełnienie stosu lub `__fastfail` |
| 0xC000027B | wyjątek aplikacji WinUI | brak `resources.pri` przy publikacji MAUI bez MSIX |
| 124 | limit czasu `ssh` | polecenie przekroczyło `--czas` |

Kod ujemny z `ssh` to kod procesu zapisany jako liczba ze znakiem; heksadecymalnie: `'{0:X}' -f -1073741515`.

## Dziennik zdarzeń

```bash
maszyna-windows ssh 'Get-WinEvent -FilterHashtable @{LogName="Application"; Id=1000,1001} -MaxEvents 5 | Format-List TimeCreated, Message'
```

Id 1000 podaje nazwę modułu i przesunięcie awarii. Dla usług: dziennik `System`, Id 7000 i 7009.

## Brakujące zależności

`dumpbin /dependents program.exe` (w środowisku `VsDevCmd.bat`) wymienia biblioteki DLL; sprawdź każdą przez `where.exe nazwa.dll`. Dla programu .NET: `dotnet --list-runtimes` i wersja docelowa w `*.runtimeconfig.json`.

## Defender i SmartScreen

```bash
maszyna-windows ssh '& "C:\Program Files\Windows Defender\MpCmdRun.exe" -Scan -ScanType 3 -File program.exe -DisableRemediation'
```

Wynik „found no threats” nie chroni przed SmartScreen, który ocenia reputację i podpis cyfrowy pliku, a nie jego treść. Opcja `-DisableRemediation` zabrania usuwania pliku, więc skan jest bezpieczny dla wyników budowy.

## Czystość środowiska

Każda sesja startuje z czystego wzorca, więc „działało wczoraj” nie ma znaczenia: sprawdź, co program zakłada o systemie (ścieżki, usługi, rejestr, zainstalowane biblioteki) i dodaj to do przepisu budowy w projekcie, a nie do wzorca.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `references/diagnosis.md`
