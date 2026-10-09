---
name: dotnet
description: "Pakiet .NET 10 do pracy z kodem C#/.NET na serwerze Nexusa: `dotnet-maui` (SDK 10 z obciążeniem MAUI Android — szkielet, budowa i pakowanie APK aplikacji mobilnych .NET na Androida), `csharp-ls` (serwer języka C# oparty na Roslyn — definicje, odwołania, hover, diagnostyka przez LSP) i `netcoredbg` (debuger .NET — pułapki, zmienne, stos przez CLI, surowy protokół MI albo DAP). Sięgaj po ten skill, gdy zadanie klienta brzmi: „zbuduj aplikację MAUI/Androida w .NET\", „zeskanuj/ zdiagnozuj projekt C#\", „znajdź definicję albo wszystkie odwołania symbolu w kodzie C#\", „debuguj program .NET, ustaw pułapkę i sprawdź wartość zmiennej\". Do zwykłych, niemobilnych projektów .NET (konsola, ASP.NET Core, biblioteki klas) używaj systemowego `dotnet` (osobne polecenie z własnym pokryciem) — `dotnet-maui` to odrębny SDK wyłącznie do obciążenia MAUI/Android."
license: dotnet-maui (.NET SDK 10 + workload MAUI) — MIT (.NET Foundation and Contributors);
  csharp-ls — MIT; netcoredbg — MIT (Samsung Electronics Co., LTD). Wszystkie trzy zweryfikowane
  bezpośrednio na serwerze (plik LICENSE.txt, nuspec, komunikat startowy) — patrz sekcja 8.
---

# dotnet — MAUI/Android, serwer języka C# i debuger .NET

## 1. Do czego służy i kiedy sięgać

Ten skill obejmuje trzy odrębne, ale powiązane narzędzia ekosystemu .NET 10 zainstalowane na serwerze
Nexusa jako dodatek do systemowego `dotnet`:

- **`dotnet-maui`** — pełny SDK .NET 10.0.401 (Microsoft) z zainstalowanym obciążeniem
  `maui-android`; ta sama instalacja obsługuje polecenie `dotnet` (`bin/dotnet` bez zmiennych Androida). Służy do tworzenia i budowania aplikacji
  **.NET MAUI** (Multi-platform App UI — następca Xamarin.Forms) kierowanych na Androida: szkielet
  projektu z szablonu, kompilacja, pakowanie do APK. Na tym serwerze (Linux, bez Maca) realnie
  dostępny jest **tylko cel `net10.0-android`** — iOS, macOS Catalyst i Windows wymagają odpowiednio
  Maca albo Windowsa i MSBuild automatycznie wycina je z `TargetFrameworks` na Linuksie (patrz sekcja
  2 i przepis 4.3).
- **`csharp-ls`** — samodzielny serwer języka C# (LSP) oparty na oficjalnym kompilatorze Roslyn.
  Ładuje projekt (`.csproj`/`.sln`) i odpowiada na standardowe zapytania LSP: `definition`,
  `references`, `hover`, `documentSymbol`, `rename`, `codeAction`, `completion`, `semanticTokens`,
  diagnostykę kompilatora przez `publishDiagnostics`. Używa SDK z `kod/dotnet-maui/program`
  (`DOTNET_ROOT` w nakładce) — do zwykłych projektów C# to jest właściwe narzędzie nawigacji.
- **`netcoredbg`** — debuger .NET z trzema interfejsami sterowania: `--interpreter=cli` (polecenia w
  stylu gdb czytelne dla człowieka), `--interpreter=mi` (surowy protokół GDB/MI, linia tekstu =
  jedno polecenie/zdarzenie — do sterowania programowego), `--interpreter=vscode` (Debug Adapter
  Protocol, ramkowanie `Content-Length` jak LSP — natywny protokół debugowania edytorów). Pozwala
  agentowi ustawić pułapkę w skompilowanej aplikacji .NET, uruchomić ją, zatrzymać na pułapce i
  odczytać wartości zmiennych bez pisania własnego kodu diagnostycznego (`Console.WriteLine`) w
  cudzym projekcie klienta.

**Mocne strony:**
- `dotnet-maui` ma **wszystkie pakiety robocze (workload packs) i szablony MAUI już rozpakowane na
  dysku** (`program/packs/`, `program/template-packs/`) — scaffolding (`new maui`) i budowa działają
  **w pełni offline**, bez pobierania czegokolwiek z NuGet, nawet przy zupełnie świeżym `$HOME`
  (zweryfikowane wprost — patrz sekcja 3).
- `csharp-ls` nie wymaga pliku `.sln` — sam znajduje `.csproj` w katalogu roboczym i ładuje projekt
  (log `csharp-ls: looking for .csproj/fsproj files...`), co pasuje do typowych zadań klienta
  (pojedynczy mały projekt, nie duże rozwiązanie wieloprojektowe).
- `netcoredbg` daje **trzy niezależne sposoby sterowania** tym samym silnikiem debugowania — CLI do
  szybkiego ręcznego sprawdzenia, MI/DAP do sterowania programowego przez skrypt agenta bez
  interaktywnego terminala.

**Kiedy NIE używać i czym zastąpić:**
- Zwykły projekt konsolowy/biblioteka/ASP.NET Core bez MAUI → `dotnet` (`/danaco-nexus/danaco-programs/bin/dotnet`,
  ten sam SDK 10.0.401 bez zmiennych Android SDK/JDK) — osobne pokrycie w rejestrze programów
  (skill `dotnet-sdk`).
- Statyczna analiza stylu/martwego kodu C# (nie nawigacja) → w tym pakiecie jej nie ma; `csharp-ls`
  daje diagnostykę **kompilatora** (błędy/ostrzeżenia Roslyn), nie reguły stylu.
- Budowa iOS/macOS/Windows z projektu MAUI → **niemożliwe na tym serwerze** (brak Maca/Windowsa);
  `dotnet-maui build` na Linuksie automatycznie ograniczy się do `net10.0-android`.
- Debugowanie kodu natywnego (C/C++) → `netcoredbg` obsługuje wyłącznie zarządzany kod .NET; do
  natywnego kodu Rust/C na serwerze jest `rust-gdb`/`gdb` (poza zakresem tego skilla).
- Lintowanie/formatowanie C# → poza zakresem tego pakietu; `csharp-ls` ma `documentFormattingProvider`
  (przepis 4.8 w references), ale to nie zamiennik dedykowanego formatera stylu zespołu.

## 2. Uruchamianie na serwerze Nexusa

Wersje (sprawdzone ponownie 02.10.2026):

```
dotnet-maui --version    → 10.0.401
csharp-ls --version      → csharp-ls, 0.28.0 (Klebiškis)+72671fc7fa810c158864e72485db68e8b9b25c3d
netcoredbg --version     → NET Core debugger 3.2.0-1 (9744e1f, Release)
dotnet --version         → 10.0.401   (ten sam SDK co dotnet-maui; apt dotnet-sdk-10.0 usunięty 01.10.2026)
```

Ścieżki (polecenia w PATH przez `/danaco-nexus/danaco-programs/bin/`, docelowe programy w układzie
`kod/<nazwa>/program/`):

| Polecenie | Nakładka w PATH | Rzeczywisty program |
|---|---|---|
| `dotnet-maui` | `/danaco-nexus/danaco-programs/bin/dotnet-maui` | `/danaco-nexus/danaco-programs/kod/dotnet-maui/program/dotnet` |
| `csharp-ls` | `/danaco-nexus/danaco-programs/bin/csharp-ls` | `/danaco-nexus/danaco-programs/kod/csharp-ls/program/csharp-ls` |
| `netcoredbg` | `/danaco-nexus/danaco-programs/bin/netcoredbg` | `/danaco-nexus/danaco-programs/kod/netcoredbg/program/netcoredbg/netcoredbg` |

Treść nakładki `dotnet-maui` (odczytana wprost z serwera) pokazuje, jak spięty jest Android SDK i
JDK 21 wymagane przez CLAUDE.md:

```sh
#!/bin/sh
export DOTNET_ROOT=/danaco-nexus/danaco-programs/kod/dotnet-maui/program
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
export AndroidSdkDirectory=${AndroidSdkDirectory:-/danaco/programy/kod/android/sdk}
export JavaSdkDirectory=${JavaSdkDirectory:-/danaco/programy/kod/java/jdk-21}
exec /danaco-nexus/danaco-programs/kod/dotnet-maui/program/dotnet "$@"
```

Android SDK na tym serwerze leży pod `/danaco-nexus/danaco-programs/kod/android/sdk` i JDK 21 pod
`/danaco-nexus/danaco-programs/kod/java/jdk-21` (zmienne środowiskowe `ANDROID_HOME`/`ANDROID_SDK_ROOT`/
`JAVA_HOME` na powłoce admina wskazują dokładnie tam) — `dotnet-maui` ustawia to sam przez
`AndroidSdkDirectory`/`JavaSdkDirectory`, agent nie musi nic dodatkowo eksportować.

`csharp-ls` wskazuje ten sam SDK (`DOTNET_ROOT=/danaco-nexus/danaco-programs/kod/dotnet-maui/program`) co
`dotnet` i `dotnet-maui`. Analiza LSP projektów MAUI nie była testowana, tylko zwykłych projektów C#.

`dotnet-maui build App -f net10.0-android -c Release -p:AndroidPackageFormat=apk` to przykład wywołania
z rejestru programów serwera; pełny szablon projektu i przepisy krok po kroku — sekcja 5.

**Obciążenie MAUI i szablony — sprawdzone bezpośrednio:**
```
dotnet-maui workload list
```
```
Identyfikator zainstalowanego obciążenia      Wersja manifestu      Źródło instalacji
maui-android                                  10.0.20/10.0.100      SDK 10.0.400
```
Tylko `maui-android` jest zainstalowane (nie `maui-ios`/`maui-windows`/`maui-tizen`) — zgodne z tym,
że serwer to Linux bez Maca/Windowsa. `dotnet-maui new list` pokazuje pełny zestaw szablonów MAUI
(`maui`, `maui-blazor`, `maui-blazor-web`, `maui-multiproject`, `mauilib`, `maui-page-csharp/xaml`,
`maui-view-csharp/xaml`, `maui-window-csharp/xaml` i inne) — **dostępne od razu**, bez potrzeby
`dotnet-maui new install Microsoft.Maui.Templates.net10`, bo paczki szablonów
(`microsoft.maui.templates.net10.10.0.20.nupkg`) są już rozpakowane w
`program/template-packs/` i zarejestrowane w `program/metadata/workloads/InstalledPacks/`. Zweryfikowano
wprost: `dotnet-maui new list` z całkiem świeżym, pustym `$HOME` (symulacja nowego zadania agenta,
`HOME=<katalog>/home-fresh-test`) nadal pokazuje pełną listę szablonów MAUI — scaffolding **nie
zależy od zawartości `$HOME`, więc działa od pierwszego wywołania na każdym koncie**, bez jednorazowego
kroku instalacyjnego z README programu (ten krok jest zbędny na tej instalacji, README opisuje
sytuację ogólną, nie tę konkretną, już przygotowaną paczkę).

## 3. Warunki pracy na danaco-nexus (stan 02.10.2026)

- **Offline dla MAUI:** `dotnet-maui new` i `build -f net10.0-android` korzystają z paczek obciążenia
  i szablonów rozpakowanych w `/danaco-nexus/danaco-programs/kod/dotnet-maui/program/packs/` — nic nie jest
  pobierane. Pakiety NuGet spoza nich pobiera `restore` z `api.nuget.org` bezpośrednio (sieć jest
  bezpośrednia, pośrednik nie jest potrzebny).
- **Budowa APK to ciężki proces:** `nice -n 19 ionice -c3 timeout 900 …`, jedna naraz.
  Sprawdzone 02.10.2026: szablon `maui`, Debug, APK — **32 s**, APK 16 MB (+ wariant `-Signed`),
  `obj/` 345 MB. Release trwa dłużej (trimowanie, R8).
- **Uruchomienie APK:** serwer ma `/dev/kvm` i skille `android-emulator`/`android-sdk` — instalacja
  przez `adb install` na emulatorze jest możliwa (poza tym skillem).
- `csharp-ls` i `netcoredbg` są lekkie; wystarczy `timeout`.
- Wszystko bez okna; `xvfb-run` niepotrzebne.
- Pliki próbne w `$TMPDIR`; po wyciągnięciu APK usuń `obj/` i `bin/` (`rm -r`, trafiają do kosza).
- Porty (np. `netcoredbg --server`) — tylko z zakresu przydzielonego zadaniu, nasłuch na `127.0.0.1`.

## 4. Przegląd opcji istotnych w praktyce

**`dotnet-maui` / `dotnet` (współdzielone opcje MSBuild):**

| Opcja | Działanie |
|---|---|
| `new maui -o KAT -n Nazwa --force` | Szkielet aplikacji MAUI (Shell, jedna strona startowa) w katalogu `KAT`. |
| `new list` | Lista wszystkich szablonów dostępnych w tym SDK (nie tylko MAUI). |
| `workload list` | Zainstalowane obciążenia (tu: `maui-android`). |
| `build -f TFM -c Debug\|Release` | Budowa dla konkretnego docelowego frameworka (`net10.0-android`); bez `-f` buduje wszystkie `TargetFrameworks` z `.csproj`, na tym serwerze i tak tylko Android przejdzie. |
| `-p:AndroidPackageFormat=apk` | Wymusza pakiet `.apk` (domyślnie MAUI/Android może pakować `.aab` do publikacji w sklepie — `.apk` łatwiej zweryfikować/zainstalować ręcznie). |
| `-c Debug` vs `-c Release` | Debug: szybsza budowa, większy plik, symbole debugowania; Release: wolniejsza (linkowanie/trimming), zwykle mniejszy/szybszy wynik — do publikacji klienta zawsze Release. |
| `--info` | Pełna diagnostyka środowiska SDK (wersje, obciążenia, zmienne) — pierwszy krok przy diagnozowaniu „dlaczego się nie buduje”. |

**`csharp-ls`:**

| Opcja | Działanie |
|---|---|
| `--solution PLIK.sln` | Wymusza konkretne rozwiązanie zamiast automatycznego wykrywania `.csproj`/`.sln` w katalogu. |
| `--loglevel trace\|debug\|info\|warning\|error` | Poziom szczegółowości `window/logMessage` — `trace`/`debug` przydatne przy diagnozowaniu, dlaczego projekt się nie ładuje. |
| `--features metadata-uris,razor-support` | Włącza opcjonalne rozszerzenia (metadane jako pseudo-pliki do przeglądania zdekompilowanego kodu bibliotek, wsparcie Razor). |
| `--rpclog PLIK` | Zapisuje pełny surowy dziennik komunikacji JSON-RPC (READ/WRITE) — nieoceniony dowód działania i materiał do debugowania własnego klienta LSP. |
| `-s`/`--solution` a brak `.sln` | Bez tej flagi i bez pliku `.sln` w katalogu `csharp-ls` sam znajduje `.csproj` — wystarczy otworzyć plik przez `textDocument/didOpen`, reszta dzieje się automatycznie. |

**`netcoredbg`:**

| Opcja | Działanie |
|---|---|
| `--interpreter=cli` | Polecenia czytelne dla człowieka (`break`, `run`, `print`, `continue`, `quit`) — najszybszy sposób ręcznej weryfikacji. |
| `--interpreter=mi` | Protokół GDB/MI — polecenia zaczynają się od `-` (`-break-insert`, `-exec-run`...), odpowiedzi od `^`/`*`/`=` — do sterowania programowego bez interaktywnego terminala. |
| `--interpreter=vscode` | Debug Adapter Protocol (DAP) — ramkowanie `Content-Length` jak LSP, komunikaty JSON z polami `command`/`event`/`body`. |
| `--command=PLIK` | Wczytuje sekwencję poleceń `cli` z pliku na starcie (jak `gdb -x`) — do automatyzacji bez pisania własnego klienta protokołu. |
| `-ex "POLECENIE"` | Wykonuje jedno polecenie `cli` od razu przy starcie (można powtórzyć wielokrotnie). |
| `--server[=PORT]` | Nasłuch TCP zamiast stdio (domyślnie port 4711) — nie testowano; na serwerze użyj portu z zakresu zadania i `127.0.0.1`, a do automatyzacji wystarcza stdio (przepisy 5.12–5.14). |
| `--attach PID` | Dołączenie do już działającego procesu .NET (zamiast `run` od zera) — przydatne przy długo działającej usłudze, poza zakresem testów tego skilla (małe programy konsolowe uruchamiane od zera). |

## 5. Przepisy krok po kroku (przetestowane 28.09.2026; MAUI ponownie 02.10.2026)

Projekt testowy: konsola `Kalkulator` (`dotnet new console`, systemowy `dotnet`), plik `Program.cs`
z metodą `Netto(brutto, stawkaVat)` liczącą kwotę netto z brutto i stawki VAT — realny, mały kawałek
logiki biznesowej, nie sztuczny przykład. Katalog prób: `dotnet/proby/`.

### 5.1 dotnet-maui — bramka wersji i środowiska
```
dotnet-maui --version
dotnet-maui --info
```
Wynik: `10.0.401`; `--info` pokazuje `Base Path: /danaco-nexus/danaco-programs/kod/dotnet-maui/program/sdk/10.0.401/`,
obciążenie `[maui-android]` z manifestem `10.0.20/10.0.100`, runtime `Microsoft.NETCore.App 10.0.12`.
Pierwszy krok przy każdym zadaniu MAUI — potwierdza, że właściwy SDK (nie systemowy `dotnet`) jest na
ścieżce i ma zainstalowane obciążenie Android.

### 5.2 dotnet-maui — lista zainstalowanych obciążeń
```
dotnet-maui workload list
```
Wynik: tabela z jednym wierszem `maui-android  10.0.20/10.0.100  SDK 10.0.400` — bramka „czy w ogóle
da się zbudować MAUI/Android tutaj" przed próbą budowy; brak wiersza `maui-ios`/`maui-windows` to
oczekiwany, prawidłowy stan (serwer Linux).

### 5.3 dotnet-maui — szkielet aplikacji ze świeżym `$HOME`
```
HOME=$PWD/home DOTNET_CLI_HOME=$PWD/home NUGET_PACKAGES=$PWD/nuget \
  dotnet-maui new maui -o App -n KasaDemo --force
```
Wynik: projekt `App/` z `KasaDemo.csproj` (`TargetFrameworks: net10.0-android` po odfiltrowaniu przez
warunek `IsOSPlatform('linux')` — iOS/macCatalyst/Windows automatycznie wycięte), `MauiProgram.cs`,
`AppShell.xaml(.cs)`, `MainPage.xaml(.cs)`, katalog `Resources/`, `Platforms/`. Zero zapytań sieciowych
— cały szablon pochodzi z lokalnych `template-packs`. Powtórzono z całkiem pustym `$HOME` (katalog
`home-fresh-test/`) — identyczny wynik, więc krok „raz na użytkownika” z README programu jest na tej
instalacji zbędny (szablony zarejestrowane globalnie w SDK, nie per-użytkownik).

### 5.4 dotnet-maui — budowa APK debug dla Androida
```
cd App
dotnet-maui build -f net10.0-android -c Debug -p:AndroidPackageFormat=apk
```
Uruchomione przez `flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 ...`
w tle (`nohup ... &`), zgodnie z zasadami serwera współdzielonego. Wynik: kompilacja bez błędów,
plik wyjściowy `bin/Debug/net10.0-android/com.companyname.kasademo-Signed.apk`, **16 265 645 B**
(ok. 15,5 MiB); `unzip -l` potwierdza poprawną strukturę APK (`AndroidManifest.xml`, `classes.dex` +
`classes2.dex`, zasoby `androidx`/`material`, katalog `META-INF/` z podpisem debug —
`ANDROIDD.SF`/`ANDROIDD.RSA`/`MANIFEST.MF`). Sam czas kompilacji po uzyskaniu wyłączności na blokadę
to ok. 28 s; łączny czas od wywołania do gotowego pliku wyniósł ok. 4–5 minut, bo proces czekał w
kolejce do `ciezki-proces.lock` za innymi autorami (patrz sekcja 3 i 6). Do publikacji finalnej dla
klienta użyj `-c Release` — w tej samej instalacji wcześniej zweryfikowano (dziennik instalatora)
budowę Release tego samego szablonu w 1 min 44 s dającą podpisany APK ok. 29 MB (większy niż Debug tu
zmierzony, bo Release dolicza więcej zasobów natywnych pełnego zestawu ABI, mimo wyłączonych symboli
debugowania) — nie powtarzano tej konkretnej budowy w tej sesji, żeby nie zajmować blokady drugi raz
bez potrzeby; potraktuj tę liczbę jako orientacyjną, nie świeżo zmierzoną.

### 5.5 csharp-ls — bramka wersji
```
csharp-ls --version
```
Wynik: `csharp-ls, 0.28.0 (Klebiškis)+72671fc7fa810c158864e72485db68e8b9b25c3d`, natychmiast.

### 5.6 csharp-ls — uzgodnienie LSP (`initialize`/`initialized`) i odkrycie projektu
Ręczny klient JSON-RPC po stdio (`references/protokoly-lsp-mi-dap.md` i `scripts/lsp_klient.py` —
ramkowanie `Content-Length`, jedno żądanie = jeden obiekt JSON). Żądanie `initialize` z `rootUri`
katalogu projektu, bez podawania `--solution`:
```python
c = LspClient(["csharp-ls"], cwd=ROOT)
c.request("initialize", {"processId": ..., "rootUri": "file://" + ROOT,
                          "capabilities": {...}, "workspaceFolders": [...]})
c.notify("initialized", {})
```
Wynik: serwer odpowiada listą zdolności (`hoverProvider`, `definitionProvider`,
`referencesProvider`, `documentSymbolProvider`, `renameProvider`, `codeActionProvider`,
`semanticTokensProvider`, `callHierarchyProvider`, `documentFormattingProvider` i więcej), a przez
`window/logMessage` **sam informuje o swojej licencji**: „csharp-ls is released under MIT license and
is not affiliated with Microsoft Corp.”. Kolejne logi pokazują automatyczne odkrycie projektu:
„attempting to find and load solution...” → „0 solution(s) found” → „looking for .csproj/fsproj
files...” → „loading project Kalkulator.csproj..” — **bez `--solution` i bez pliku `.sln` w
katalogu**, sam znalazł jedyny `.csproj`.

### 5.7 csharp-ls — diagnostyka kompilatora po otwarciu pliku
```python
c.notify("textDocument/didOpen", {"textDocument": {"uri": URI, "languageId": "csharp",
                                                     "version": 1, "text": tekst_pliku}})
```
Wynik: w ciągu kilku sekund przychodzi notyfikacja `textDocument/publishDiagnostics` z **dwoma
prawdziwymi ostrzeżeniami kompilatora Roslyn** wykrytymi w projekcie testowym: `CS8933` („Dyrektywa
użycia dla System pojawiła się wcześniej jako użycie globalne” — bo szablon `dotnet new console` na
.NET 10 włącza `ImplicitUsings`) i `CS8019` („Niepotrzebna dyrektywa using”) — czyli realny defekt
kodu wykryty automatycznie, nie spreparowany błąd. Dobra bramka jakości: agent otwiera plik klienta i
czyta `publishDiagnostics` zamiast uruchamiać pełne `dotnet build` tylko po to, by zobaczyć błędy.

### 5.8 csharp-ls — `textDocument/definition` (z odpytywaniem w trakcie ładowania projektu)
```python
c.request_polling("textDocument/definition",
    {"textDocument": {"uri": URI}, "position": {"line": wiersz_wywolania, "character": kolumna}},
    tries=12, interval=3)
```
Wynik: pierwsze zapytania zaraz po `didOpen` zwracają pustą odpowiedź (projekt Roslyn wciąż się
ładuje w tle) — dopiero po **ok. 5,9 s** (w tym małym projekcie; README instalatora mówi o
„kilkunastu sekundach” dla większych) odpowiedź zawiera poprawną lokalizację definicji metody
`Netto` (wiersz 6, znaki 23–28). **Wniosek praktyczny:** klient agenta MUSI odpytywać cyklicznie
(`request_polling`) zamiast jednorazowo zapytać zaraz po `didOpen` i uznać pustą odpowiedź za brak
wyniku.

### 5.9 csharp-ls — `textDocument/hover` i `textDocument/references`
```python
c.request("textDocument/hover", {"textDocument": {"uri": URI}, "position": {...}})
c.request("textDocument/references", {"textDocument": {"uri": URI}, "position": {...},
                                        "context": {"includeDeclaration": True}})
```
Wynik `hover`: ` ```csharp\ndecimal Program.Netto(decimal brutto, decimal stawkaVat)\n``` ` (markdown
z pełną sygnaturą metody). Wynik `references` (z `includeDeclaration: true`): dwie lokalizacje —
deklaracja (wiersz 6) i jedyne wywołanie w `Main` (wiersz 16). Serwer zamyka się czysto na żądanie
`shutdown` + notyfikację `exit` (kod wyjścia procesu 0).

### 5.10 netcoredbg — bramka wersji i licencji
```
netcoredbg --version
```
Wynik: `NET Core debugger 3.2.0-1 (9744e1f, Release)` plus `Copyright (c) 2020 Samsung Electronics
Co., LTD. Distributed under the MIT License.` — licencja podana wprost przez samo narzędzie.

### 5.11 netcoredbg — tryb `cli` z plikiem poleceń
Zbudowano projekt testowy w Debug (`dotnet build -c Debug`, plik `.pdb` obok `.dll`). Plik poleceń:
```
break Program.cs:10
run
print netto
print brutto
print stawkaVat
continue
quit
```
Wywołanie:
```
netcoredbg --interpreter=cli --command=cli_cmds.txt -- dotnet bin/Debug/net10.0/Kalkulator.dll
```
Wynik (dosłowny fragment): `stopped, reason: breakpoint 1 hit, ... frame={Kalkulator.Program.Netto()
at Program.cs:10}` → `netto = 100` → `brutto = 123.00` → `stawkaVat = 0.23` → po `continue` program
dokańcza się normalnie (`Netto: 100`, `stopped, reason: exited, exit-code: 0`). Najprostszy,
czytelny dla człowieka sposób zweryfikowania wartości zmiennej w konkretnym miejscu kodu klienta.

### 5.12 netcoredbg — surowy protokół MI: start, pułapka, zmienne
Klient napisany od zera w Pythonie (`scripts/mi_klient.py`), bo MI to zwykłe linie tekstu na
stdin/stdout, nie JSON. Sekwencja (cel debugowania to **apphost**, czyli plik wykonywalny bez
rozszerzenia obok `.dll` — **nie sam `.dll`**, patrz pułapka w sekcji 6):
```
-file-exec-and-symbols /.../bin/Debug/net10.0/Kalkulator
-break-insert Program.cs:10
-exec-run
```
Wynik: `-exec-run` **najpierw** zatrzymuje się na `*stopped,reason="entry-point-hit"` (początek
`Main`, linia 14) — to NIE jest jeszcze nasza pułapka. Dopiero po wysłaniu `-exec-continue` przychodzi
`*stopped,reason="breakpoint-hit",...,frame={...func="Kalkulator.Program.Netto()",line="10"}`.

### 5.13 netcoredbg — MI: odczyt wszystkich zmiennych ramki i stosu wywołań jednym poleceniem
```
-stack-list-variables 1
```
Wynik: `^done,variables=[{name="brutto",value="123.00"},{name="stawkaVat",value="0.23"},
{name="netto",value="100"}]` — **jedna komenda zwraca komplet** parametrów i zmiennych lokalnych
bieżącej ramki (argument `1` = dołącz wartości; `0` zwróciłby same nazwy). Uwaga: flagi `--thread
1 --frame 0` (składnia znana z dokumentacji ogólnego GDB/MI) **nie działają** tutaj — zwracają
`^error,msg="Error: 0x80070057"` (patrz pułapka w sekcji 6). Stos wywołań: `-stack-list-frames` →
`^done,stack=[frame={level="0",func="Kalkulator.Program.Netto()",line="10",...},
frame={level="1",func="Kalkulator.Program.Main()",line="17",...}]` — dwie ramki, dokładnie zgodne z
rzeczywistym wywołaniem `Main` → `Netto`. `-stack-list-arguments`/`-stack-list-locals` (osobne
polecenia znane z GDB) **nie są zaimplementowane** w netcoredbg (`^error,msg="Unknown command..."`)
— używaj wyłącznie `-stack-list-variables`.

### 5.14 netcoredbg — tryb `vscode` (Debug Adapter Protocol) od `initialize` do odczytu zmiennych
Ten sam schemat ramkowania `Content-Length` co LSP, ale inny kształt komunikatu (`seq`/`type`/
`command`/`arguments` zamiast `jsonrpc`/`method`/`params`/`id`). Sekwencja: `initialize` →
`launch{program: ŚCIEŻKA_APPHOST, stopAtEntry: false}` → zdarzenie `initialized` → `setBreakpoints`
→ `configurationDone` → oczekiwanie na zdarzenie `stopped` → `threads` → `stackTrace` → `scopes` →
`variables`. Wynik, w jednym przebiegu bez żadnych poprawek: `stopped` z `reason: "breakpoint"` od
razu (DAP nie ma pośredniego zatrzymania na `entry-point-hit`, jeśli `stopAtEntry: false`), a
`variables` zwraca dokładnie te same trzy wartości co w MI: `brutto=123.00`, `stawkaVat=0.23`,
`netto=100`. To najwygodniejszy protokół do integracji z istniejącymi bibliotekami klienckimi DAP
(ten sam format co VS Code/inne edytory), kosztem nieco więcej „ceremonii” (kolejność
launch/initialized/setBreakpoints/configurationDone jest sztywna).

Pełne surowe transkrypcje (JSON-RPC, MI, DAP) — `references/protokoly-lsp-mi-dap.md`.

## 6. Jakość, wydajność, limity, pułapki

- **APK debug vs release**: Debug (5.4) daje szybszą iterację (32 s, sprawdzone 02.10.2026) kosztem
  większego narzutu uruchomieniowego i braku trimowania/R8; do materiału faktycznie przekazywanego
  klientowi zawsze przełącz na `-c Release`, licząc się z dłuższym czasem budowy (rząd 1–2 minut na
  mały szablon, więcej na realną aplikację z zależnościami).
- **Serwer współdzielony**: przy kilku równoległych budowach czas rośnie — `timeout 900` to górny
  limit, nie oczekiwany czas (sama budowa Debug: 32 s).
- **`obj/` MAUI potrafi urosnąć do kilkuset MB** nawet dla pustego szablonu (w tej sesji: 345 MB
  `obj/` przy 32 MB `bin/`) — po wyciągnięciu samego APK usuń `obj/` i `bin/` (`rm -r obj bin`).
- **`csharp-ls` — czas ładowania projektu jest asynchroniczny**: zapytania wysłane zaraz po
  `didOpen` mogą wrócić z pustym wynikiem, nie błędem — zawsze odpytuj cyklicznie
  (`request_polling`, przepis 5.8), nigdy nie traktuj jednej pustej odpowiedzi jako ostatecznej.
  Dla większych projektów (wiele plików, zależności NuGet) czas ładowania rośnie do kilkunastu
  sekund i więcej (informacja z README instalatora, niepowtórzona tu na dużym projekcie).
- **`csharp-ls` — klient musi odpowiadać na żądania serwer→klient** (np. `workspace/configuration`),
  inaczej sesja może się zawiesić w oczekiwaniu na odpowiedź, której nigdy nie będzie —
  `scripts/lsp_klient.py` robi to automatycznie (odsyła `null` na każde nierozpoznane żądanie
  serwera z `id`).
- **netcoredbg MI — cel to apphost, nie `.dll`**: `-file-exec-and-symbols sciezka/App.dll` kończy się
  `^error,msg="Error: 0x80070002"` (odpowiednik `ERROR_FILE_NOT_FOUND`) przy `-exec-run`. Trzeba
  wskazać plik wykonywalny bez rozszerzenia, który `dotnet build`/`dotnet publish` tworzy obok `.dll`
  (apphost, natywny launcher dla danej platformy).
- **netcoredbg MI — pierwsze zatrzymanie po `-exec-run` to `entry-point-hit`, nie pułapka
  użytkownika** — zawsze sprawdzaj pole `reason` zdarzenia `*stopped` i wysyłaj `-exec-continue` w
  pętli, aż `reason="breakpoint-hit"` (przepis 5.12), inaczej odczytasz zmienne z niewłaściwego
  miejsca w kodzie (np. z `Main` zamiast z wnętrza funkcji).
- **netcoredbg MI — `-stack-list-variables` przyjmuje goły argument liczbowy (`1`/`0`/`2`), NIE
  flagi `--thread`/`--frame`** znane z ogólnej dokumentacji GDB/MI — te flagi dają
  `^error,msg="Error: 0x80070057"` (odpowiednik `E_INVALIDARG`). `-stack-list-arguments` i
  `-stack-list-locals` w ogóle nie istnieją w netcoredbg.
- **netcoredbg `--server`**: nie testowano — do sterowania z jednego skryptu wystarcza stdio (MI/DAP);
  jeśli potrzebny nasłuch, port z zakresu zadania na `127.0.0.1`.
- **Restart demona kompilatora**: pierwsza kompilacja C# w danym katalogu roboczym uruchamia
  `VBCSCompiler` (serwer kompilacji Roslyn) w tle — kolejne `dotnet build` w tej samej sesji są
  zauważalnie szybsze (2,1 s zmierzone dla trywialnej konsoli po rozgrzaniu) dzięki reużyciu tego
  procesu; nie zabijaj go ręcznie między krokami tego samego zadania.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Bramka jakości projektu C# przed oddaniem klientowi**: `dotnet build -c Release` (kod wyjścia 0,
  zero błędów) → `csharp-ls` z `--rpclog` do zebrania `publishDiagnostics` ze wszystkich plików →
  ręczny przegląd ostrzeżeń, których `dotnet build` nie pokazuje domyślnie tak czytelnie. Odpowiednika
  osobnego narzędzia kontroli typów (jak `mypy` dla Pythona) w tym pakiecie nie ma — dla C# Roslyn
  (przez `csharp-ls` albo `dotnet build`) to jedyna i wystarczająca kontrola typów w tym zestawie.
- **Weryfikacja gotowego APK bez `adb`/emulatora**: `unzip -l plik.apk` (obecność `classes.dex`,
  `AndroidManifest.xml`, podpisu `META-INF/*.SF`/`*.RSA`) i `stat -c%s plik.apk`/`ls -la` (rozsądny
  rozmiar — nagły spadek do kilku KB zwykle znaczy przerwaną/nieudaną budowę mimo kodu wyjścia 0
  MSBuild przy niektórych błędach post-processingu). Instalacja na fizycznym urządzeniu/emulatorze to
  `adb install plik.apk` na emulatorze (skill `android-emulator`, serwer ma `/dev/kvm`) albo na
  urządzeniu klienta.
- **Debugowanie w łańcuchu CI**: zbuduj Debug (`dotnet build -c Debug`, PDB obok DLL) →
  `netcoredbg --interpreter=mi` sterowany skryptem (jak w przepisie 5.12/5.13) jako automatyczny
  test typu „czy zmienna X ma oczekiwaną wartość w punkcie Y” bez pisania jednorazowego kodu
  diagnostycznego w projekcie klienta i bez ręcznego dołączania debugera w IDE.
- **`csharp-ls` + edytor/inny klient LSP**: `--rpclog plik.log` przy pierwszym uruchomieniu na
  nowym, nieznanym projekcie klienta — surowy log pozwala zdiagnozować, czy problem leży w
  konfiguracji projektu (błąd MSBuild widoczny w `window/logMessage`) czy w zapytaniach własnego
  klienta agenta.
- **`dotnet-maui` + `magick`/`inkscape`**: ikony i splash screen aplikacji MAUI (`Resources/AppIcon`,
  `Resources/Splash`) to zwykłe SVG/PNG — przygotuj/skaluj je `magick`/`inkscape` przed `dotnet-maui
  build`, MAUI samo wygeneruje warianty gęstości dla Androida z jednego pliku źródłowego wskazanego w
  `.csproj` (`MauiIcon`/`MauiSplashScreen`).

## 8. Licencja

Wszystkie trzy programy zweryfikowano bezpośrednio na serwerze (nie z pamięci):

- **`dotnet-maui`** (.NET SDK 10 + workload MAUI): plik
  `/danaco-nexus/danaco-programs/kod/dotnet-maui/program/LICENSE.txt` zawiera dosłownie „The MIT License (MIT) —
  Copyright (c) .NET Foundation and Contributors”. Wolna licencja, użycie komercyjne bez ograniczeń.
  Same pakiety Android (Microsoft.Android.Sdk.Linux, runtime packs) dystrybuowane są przez Microsoft
  w ramach tego samego SDK na tych samych warunkach.
- **`csharp-ls`**: plik `.nuspec` w `program/.store/csharp-ls/0.28.0/.../csharp-ls.nuspec` deklaruje
  `<license type="expression">MIT</license>`; program **sam się przedstawia** przez LSP
  (`window/logMessage` przy starcie): „csharp-ls is released under MIT license and is not affiliated
  with Microsoft Corp.” — podwójne, niezależne potwierdzenie MIT.
- **`netcoredbg`**: `netcoredbg --version` wypisuje wprost „Copyright (c) 2020 Samsung Electronics
  Co., LTD. Distributed under the MIT License. See the LICENSE file in the project root for more
  information.” — MIT, autorstwa Samsunga (projekt open source, niezwiązany z .NET Foundation).

Żadna z trzech licencji nie ogranicza użycia komercyjnego ani nie wymaga publikacji kodu wynikowego
klienta — wszystkie trzy to MIT, najbardziej liberalna z powszechnych licencji open source.

## 9. Materiały uzupełniające

`references/protokoly-lsp-mi-dap.md` — pełne surowe transkrypcje trzech protokołów użytych w tym
skillu (JSON-RPC/LSP dla `csharp-ls`, GDB/MI i DAP dla `netcoredbg`), ze szczegółowym rozbiciem
ramkowania `Content-Length` i formatu linii MI, przydatne jako wzorzec przy pisaniu własnego klienta
dla innych serwerów LSP/DAP na tym serwerze (np. `zls`, `gopls`, `rust-analyzer`,
`typescript-language-server` — ten sam mechanizm transportu). `scripts/lsp_klient.py` — gotowy,
reużywalny klient LSP po stdio (klasa `LspClient`: `request`/`notify`/`request_polling`/`drain`),
`scripts/mi_klient.py` — wzorcowy sterownik protokołu MI dla `netcoredbg`, `scripts/test_dap.py` —
wzorcowy sterownik DAP.
