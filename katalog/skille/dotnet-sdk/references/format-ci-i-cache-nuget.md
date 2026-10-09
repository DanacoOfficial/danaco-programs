# `dotnet format --verify-no-changes` jako bramka CI, cache NuGet i lista podatności

Uzupełnienie do `dotnet-sdk/SKILL.md`. Testy w `dotnet-sdk/proby/`.

## `dotnet format --verify-no-changes`: prawdziwy kod wyjścia jako bramka CI

```
$ dotnet format --verify-no-changes
$ echo $?
0
$ echo 'class ZleZnowu{int y=2;}' >> Program.cs
$ dotnet format --verify-no-changes
Program.cs(4,15): error WHITESPACE: Napraw formatowanie odstępów. Wstaw element \s. [Konsola.csproj]
Program.cs(4,16): error WHITESPACE: ...
$ echo $?
2
```
**Wynik potwierdzony testem:** na poprawnie sformatowanym pliku — kod wyjścia `0`, brak wyjścia na
stdout; po dopisaniu linii z niepoprawnymi odstępami — kod wyjścia **2** i lista konkretnych błędów
`WHITESPACE` z numerem linii/kolumny. W przeciwieństwie do zwykłego `dotnet format` (SKILL.md,
przepis 11, który **naprawia** plik w miejscu i zawsze kończy się `0`), `--verify-no-changes`
**niczego nie zmienia** i sygnalizuje problem kodem wyjścia — to jest właściwy tryb do bramki CI
(`dotnet format --verify-no-changes || exit 1`), nie zwykłe wywołanie bez flagi.

### Metodologiczna pułapka napotkana przy tym teście: `$?` po potoku (`| tail`)

Pierwsza próba tego samego testu użyła `dotnet format --verify-no-changes | tail -15; echo $?` i
zwróciła **błędnie** kod `0` mimo realnych błędów formatowania w wyjściu — `$?` w bashu po potoku
odzwierciedla kod wyjścia **ostatniego** polecenia w potoku (tutaj: `tail`, które kończy się `0`
niezależnie od tego, co robił `dotnet format` wcześniej w tym samym potoku), nie polecenia
właściwego. **Poprawna metoda:** przekierować wyjście do pliku (`cmd > plik.txt 2>&1; echo $?`)
albo użyć `${PIPESTATUS[0]}` w bashu zaraz po potoku. Ta sama pułapka dotyczy **każdego** przepisu w
tym i innych skillach tego rejestru, który sprawdza `$?` po `polecenie | tail`/`| grep`/`| head` —
warto zweryfikować kluczowe kody wyjścia bez pośredniczącego potoku, szczególnie gdy wynik ma
wpływać na decyzję automatyzacji (bramka CI, warunek w skrypcie).

## `dotnet list package --vulnerable`: kontrola znanych podatności zależności

```
$ cd biblioteka && dotnet list package --vulnerable
Użyto następujących źródeł:
   https://api.nuget.org/v3/index.json
Dany projekt „Biblioteka" nie ma żadnych pakietów podatnych na zagrożenia, uwzględniając bieżące źródła.
```
**Wynik potwierdzony testem:** realne zapytanie do bazy podatności NuGet (ta sama baza widoczna już
przy zwykłym `dotnet add package` w SKILL.md przepis 9 — `CACHE .../v3/vulnerabilities/...`) —
`Newtonsoft.Json 13.0.4` (dodany wcześniej) zgłoszony jako wolny od znanych podatności. Przydatne
jako dodatkowa, wbudowana w SDK bramka bezpieczeństwa **bez** instalowania osobnego narzędzia —
uzupełnienie, nie zamiennik `osv-scanner`/`trivy` (rejestr Bezpieczeństwo), bo obejmuje wyłącznie
ekosystem NuGet, nie inne języki/zależności systemowe.

## `dotnet nuget locals`: gdzie faktycznie leżą pobrane pakiety

```
$ dotnet nuget locals all --list        # sprawdzone 01.10.2026 (nakładka /danaco-nexus/danaco-programs/bin/dotnet)
http-cache: /danaco-nexus/danaco-cache/konta/admin/nuget/http-cache
global-packages: /danaco-nexus/danaco-cache/konta/admin/nuget/packages
temp: /danaco-nexus/danaco-cache/konta/admin/tmp/NuGetScratchadmin
plugins-cache: /danaco-nexus/danaco-cache/konta/admin/local/share/NuGet/plugin-cache
$ du -sh /danaco-nexus/danaco-cache/konta/admin/nuget/packages
2,3G
```
Nakładka `dotnet` ustawia `NUGET_PACKAGES`, `NUGET_HTTP_CACHE_PATH` i `DOTNET_CLI_HOME` na
`/danaco-nexus/danaco-cache/konta/<konto>/…` — katalog domowy jest zamknięty do zapisu, więc ścieżki `~/.nuget`
z dokumentacji Microsoftu tu nie obowiązują. Konto admin ma tam 2,3 GB (01.10.2026; wcześniejszy pomiar 750 MB dotyczył
pamięci w katalogu domowym).
**Wynik potwierdzony testem:** cztery niezależne lokalizacje cache — `global-packages` to katalog,
z którego każdy projekt **linkuje** (nie kopiuje) pobrane wersje pakietów, stąd jeden pakiet
pobrany raz obsługuje dowolną liczbę projektów na tym koncie bez ponownego pobierania. Rozmiar cache (głównie runtime packs dla `linux-x64` z publikacji
self-contained, SKILL.md przepis 10) pokazuje, że **runtime packs, nie same biblioteki NuGet**,
dominują rozmiar cache — `dotnet nuget locals all --clear` (nie wykonane w tym teście, by nie
zepsuć cache współdzielonego z innymi zadaniami na koncie) czyści wszystkie cztery lokalizacje
naraz, gdy trzeba odzyskać miejsce na dysku.
