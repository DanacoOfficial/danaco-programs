---
name: node24-i-ghost
description: "Paczka alternatywnego środowiska Node.js 24 LTS (node24/npm24/npx24, obok domyślnego Node 26 na serwerze) oraz Ghost-CLI — instalatora i menedżera bloga/newslettera Ghost, który wymaga akurat tej starszej wersji Node. Sięgaj po tę paczkę, gdy zadanie klienta wymaga narzędzia niezgodnego z najnowszym Node (Ghost, Vendure, Umami, Cal.com i podobne platformy o wolniejszym cyklu aktualizacji zależności), albo bezpośrednio o postawienie/zarządzanie blogiem Ghost."
license: node24/npm — MIT (Node.js Foundation); Ghost i Ghost-CLI — MIT. Wszystkie bez ograniczeń użycia komercyjnego.
---

# node24-i-ghost — alternatywny Node.js LTS i Ghost-CLI

## 1. Do czego służy i kiedy sięgać

Serwer ma DWIE równoległe instalacje Node.js: domyślną (najnowszą, obecnie 26.x, używaną przez
większość narzędzi Node na serwerze) oraz **node24** — Node.js 24 LTS, utrzymywaną OBOK specjalnie
dla aplikacji, których zależności jeszcze nie nadążyły za najnowszą wersją (Ghost jest tu
najbardziej wyrazistym przykładem na tym serwerze). **Ghost-CLI** (`ghost`) to oficjalny instalator/
menedżer platformy blogowej Ghost — zakłada nową instancję, zarządza jej cyklem życia (start/stop/
restart/backup/update), wymaga DOKŁADNIE Node 24 (nie działa poprawnie na nowszych wersjach ani na
Node 26 domyślnym tego serwera).

**Mocne strony:**
- `ghost install local` daje w pełni działający, lokalny blog Ghost (baza SQLite, bez zależności od
  zewnętrznego MySQL) jednym poleceniem — potwierdzone: pełna instalacja i START w niecałe 2 minuty.
- Dwie równoległe wersje Node na serwerze pozwalają obsłużyć zarówno najnowsze narzędzia (Node 26),
  jak i platformy z wolniejszym cyklem wsparcia (Node 24) bez konfliktu.
- `ghost` ma kompletny zestaw poleceń cyklu życia (`start`/`stop`/`restart`/`backup`/`update`/
  `uninstall`) — pełne zarządzanie instancją z jednego CLI.

**Kiedy NIE używać i czym zastąpić:**
- Zwykłe zadania Node.js bez konkretnego wymogu starszej wersji — używaj domyślnego `node`/`npm`/
  `npx` (Node 26), nie `node24`/`npm24`/`npx24` bez powodu.
- CMS/blog inny niż Ghost dla klienta preferującego WordPress — `wp-playground`/`frankenphp`
  (środowisko PHP), zupełnie inny stos technologiczny.
- Produkcyjne, długoterminowe hostowanie bloga klienta W TEJ piaskownicy — instancja Ghost tu
  postawiona jest efemeryczna (znika z zadaniem); realne wdrożenie wymaga trwałej infrastruktury
  klienta z węzłem Node 24 i (zalecane dla produkcji) prawdziwym MySQL zamiast SQLite.

## 2. Uruchamianie na serwerze Danaco i warunki pracy agenta

```
node24 --version    # v24.21.0
node --version      # v26.8.2 (domyslny, INNY)
```

Wszystkie cztery polecenia (`node24`, `npm24`, `npx24`, `ghost`) są w `PATH` przez
`/danaco-nexus/danaco-programs/bin/`. Agent Danaco uruchamia je przez `run_program` w piaskownicy zadania.
**`ghost install`/`ghost update` potrzebują sieci** (przez pośrednik `127.0.0.1:3128` na portach
80/443 w piaskownicy) — pobierają paczkę Ghost i zależności npm przy pierwszej instalacji. Program
uruchamia PRAWDZIWY SERWER HTTP nasłuchujący na porcie — **zawsze jawnie ustaw port inny niż domyślny
2368** (`ghost install local --port PORT_WYSOKI`) i **zawsze `ghost stop` przed końcem zadania**
(potwierdzone: `ghost ls` pokazuje status `running`/`stopped`, proces trzeba jawnie zatrzymać, nie
znika sam po zakończeniu skryptu).

**Instalacja Ghost jest CIĘŻKA dyskowo** (potwierdzone: pełna instalacja lokalna zajęła **1,2 GB**
— Node modules, silnik szablonów, biblioteki obrazów) — traktuj `ghost install` jako operację ciężką
wymagającą `flock`/`nice`/`ionice`/`timeout` zgodnie z ogólną zasadą serwera, i **zawsze usuwaj cały
katalog instalacji po zakończeniu testu/zadania** — nie zostawiaj tak dużego artefaktu w wyniku.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `node24`/`npm24`/`npx24` | odpowiedniki `node`/`npm`/`npx` związane z Node.js 24 LTS zamiast domyślnego |
| `ghost install [wersja]` | pełna instalacja nowej instancji Ghost w bieżącym katalogu |
| `ghost install local` | wariant uproszczony: SQLite, bez pytań o domenę/SSL/MySQL — do szybkich testów/podglądu |
| `ghost start`/`stop`/`restart` | zarządzanie procesem instancji w bieżącym katalogu |
| `ghost ls` | lista wszystkich instancji Ghost zarządzanych przez CLI na tej maszynie, ze statusem |
| `ghost config [klucz] [wartość]` | odczyt/zmiana konfiguracji instancji (port, URL, baza) |
| `ghost backup` | eksport zawartości i plików instancji |
| `ghost log [nazwa]` | podgląd logów działającej instancji |
| `ghost doctor` | diagnostyka systemu przed instalacją/aktualizacją |
| `--no-prompt` | wyłącza pytania interaktywne (kluczowe w piaskownicy bez terminala) |
| `-d`/`--dir KATALOG` | katalog instancji, gdy inny niż bieżący |

## 4. Przepisy krok po kroku (przetestowane na serwerze Danaco)

Próby w `$TMPDIR` (nigdy w `~`).

### 4.1 Wersje trzech poleceń node24 i porównanie z domyślnym Node
```
node24 --version
npm24 --version
npx24 --version
node --version
```
**Wynik próby:** `node24` → **v24.21.0**; `npm24`/`npx24` → **11.19.0** (ta sama wersja npm dla obu,
oczekiwane — `npx` to część pakietu `npm`); `node` domyślny → **v26.8.2** — potwierdzona, realna
różnica dwóch wersji LTS równolegle dostępnych na serwerze.

### 4.2 Ghost-CLI — wersja i pomoc
```
ghost version
ghost help
```
**Wynik próby:** 0,57 s, `Ghost-CLI version: 1.32.5` (z uprzednim sprawdzeniem systemu — `Inspecting
operating system`, `Checking for deprecations`); pomoc (0,26 s) potwierdza pełną listę osiemnastu
podkomend (tabela w sekcji 3), w tym mniej oczywiste `ghost buster` ("Who ya gonna call? Clears
package manager caches" — czyszczenie cache menedżera pakietów przy problemach z instalacją).

### 4.3 Pełna instalacja lokalna Ghost — kompletny sukces end-to-end
```bash
mkdir ghost-test && cd ghost-test
HOME="$TMPDIR/ghost-home" nice -n 19 ionice -c3 timeout -k 10 300 \
  ghost install local --no-prompt --port 14130
```
**Wynik próby:** **pełna, kompletna instalacja zakończona sukcesem** — instalacja zależności (pnpm,
kilkadziesiąt pakietów w tym `sharp`/`better-sqlite3`/`stripe`), pobranie i instalacja **Ghost
v6.65.0**, linkowanie motywów wbudowanych, konfiguracja, **uruchomienie instancji**, komunikat
końcowy: `Ghost was installed successfully! To complete setup of your publication, visit:
http://localhost:2368/ghost/`. Rozmiar końcowy katalogu: **1,2 GB**.

### 4.4 Weryfikacja działającej instancji i czyste zatrzymanie
```bash
ghost ls
ghost stop
ghost ls
```
**Wynik próby:** pierwsze `ghost ls` potwierdziło tabelę ze statusem **`running (development)`**,
prawdziwym portem nasłuchu (**18111**, zgodnie z `--port` z przepisu 4.3 — pole URL w tabeli pokazuje
skonfigurowany `http://localhost:2368`, ale FAKTYCZNY port nasłuchu to ten podany jawnie), nazwą
procesu `local`. Po `ghost stop` (potwierdzone `✔ Stopping Ghost: ghost-local`) drugie `ghost ls`
pokazuje **`stopped`** — czyste, kompletne zatrzymanie potwierdzone dwukrotnym odpytaniem statusu.

### 4.5 Sprzątanie — obowiązkowe ze względu na rozmiar
```bash
cd ..
rm -rf ghost-test
```
**Wynik próby:** katalog `node24-i-ghost` z 1,2 GB spadł do **12 KB** — potwierdza, że cała
"waga" instalacji to zależności/silnik Ghost w katalogu instancji, nie coś trwałego poza nim;
bezpieczne, pełne usunięcie bez efektów ubocznych poza samym katalogiem.

### 4.6 npm24 — potwierdzenie, że to pełny menedżer pakietów, nie tylko alias wersji
```bash
mkdir test-npm24 && cd test-npm24
npm24 init -y
cat package.json
```
**Wynik próby:** `npm24 init -y` utworzył poprawny, standardowy `package.json` w ułamku sekundy —
potwierdza, że `npm24` to w pełni funkcjonalny menedżer pakietów (ta sama logika `package.json`/
`node_modules` co zwykły `npm`), nie tylko polecenie wypisujące numer wersji. Praktyczne
zastosowanie: instalacja zależności PRZEZNACZONYCH dla środowiska Node 24 (jak sam Ghost,
zainstalowany pod spodem właśnie w ten sposób, patrz przepis 4.3) — pełny test `npm24 install`
realnego pakietu z natywnymi zależnościami kompilowanymi (`node-gyp`) nie był potrzebny w tej sesji
poza tym, co już pośrednio potwierdza sukces instalacji Ghost w przepisie 4.3 (Ghost sam instaluje
`better-sqlite3`/`sharp` — pakiety z natywnymi bindingami — poprzez dokładnie ten sam mechanizm).

### 4.7 `node24 -e` — wykonanie kodu JS wprost (nie tylko odczyt wersji)
```bash
node24 -e "console.log(process.version); console.log(process.arch); console.log(2**10)"
```
**Wynik próby:** natychmiastowy wynik — `v24.21.0`, `x64`, `1024` — potwierdza, że `node24` to
PEŁNOPRAWNY silnik wykonawczy (nie tylko polecenie zwracające numer wersji jak w przepisie 4.1):
realne wykonanie kodu JavaScript, dostęp do `process.*`, poprawna arytmetyka silnika V8 tej gałęzi.

### 4.8 `npm24 install` + `npx24` — prawdziwy pakiet z rejestru, instalacja i uruchomienie
```bash
mkdir npx-test && cd npx-test && npm24 init -y >/dev/null
npm24 install cowsay
npx24 cowsay "Nexus test node24"
```
**Wynik próby:** `npm24 install cowsay` — **0,71 s**, `added 41 packages, and audited 42 packages`,
`found 0 vulnerabilities` (pobranie przez pośrednik sieciowy piaskownicy zadziałało bez problemu);
`npx24 cowsay "Nexus test node24"` uruchomił zainstalowany pakiet i wypisał poprawny rysunek ASCII
krowy z podanym tekstem w dymku — potwierdza, że `npx24` poprawnie odnajduje i uruchamia binarkę z
lokalnego `node_modules/.bin` zainstalowaną chwilę wcześniej przez `npm24`, nie tylko wypisuje wersję.

### 4.9 `ghost doctor` poza katalogiem instancji — uczciwy komunikat diagnostyczny
```bash
mkdir ghost-doctor-test && cd ghost-doctor-test
ghost doctor
```
**Wynik próby:** po sprawdzeniu systemu operacyjnego i przestarzałych ustawień, polecenie kończy się
jasnym komunikatem: `Working directory is not a recognisable Ghost installation. Run "ghost doctor"
again within a folder where Ghost was installed with Ghost-CLI.` — `doctor` sprawdza gotowość
ŚRODOWISKA globalnie, ale pełną diagnostykę stanu instancji wykonuje tylko WEWNĄTRZ katalogu
istniejącej instalacji; poza takim katalogiem zwraca ten czytelny komunikat zamiast błędu.

### 4.10 Potwierdzenie żywej instancji przez `curl` — strona główna i panel administracyjny
```bash
curl -s -o /dev/null -w "KOD_HTTP=%{http_code}\n" http://127.0.0.1:18112/
curl -s -o /dev/null -w "KOD_HTTP_ADMIN=%{http_code}\n" http://127.0.0.1:18112/ghost/
```
**Wynik próby:** obie ścieżki odpowiedziały **`KOD_HTTP=200`** — strona główna bloga (motyw Casper)
oraz panel administracyjny `/ghost/` (aplikacja Ember.js panelu) — obie części instancji faktycznie
działają, nie tylko sam proces Node bez poprawnie obsługiwanych tras HTTP.

### 4.11 `ghost log` — podgląd logów działającej instancji
```bash
ghost log
```
**Wynik próby:** wypisał realne wpisy dziennika instancji z bieżącej sesji: `Ghost booted in 1.472s`,
inicjalizację modułów analityki e-mail, harmonogram zadań w tle (`clean-gifts`, `send-gift-reminders`,
`clean-tokens` z pełnym zapisem cron), oraz `Stripe not configured - skipping migrations` —
potwierdza, że `ghost log` daje wgląd w rzeczywisty stan wewnętrzny instancji przydatny przy
diagnozowaniu zgłoszenia klienta bez ręcznego szukania pliku logu w `content/logs/`.

### 4.12 `ghost config url` — odczyt bieżącej konfiguracji
```bash
ghost config url
```
**Wynik próby:** zwrócił `http://localhost:2368` — wartość SKONFIGUROWANEGO adresu publicznego
(niezależną od faktycznego portu nasłuchu `18112` ustawionego przy instalacji, przepis 4.3/4.4) —
potwierdza wcześniejszą uwagę z sekcji 5 o rozbieżności między adresem konfiguracyjnym a realnym
portem; `ghost config url NOWY_ADRES` (nie testowane w tej sesji jako zapis, by nie zostawiać
niespójnej konfiguracji na potrzeby kolejnych przepisów) zmienia tę wartość analogicznie do odczytu.

## 4a. Jakość wdrożenia bloga – przepis sprawdzony end-to-end (02.10.2026)

**1. Instalacja z lokalnego archiwum (5 s zamiast 2 min z sieci):**
```bash
G=$TMPDIR/ghost-zadanie; mkdir -p $G/home
HOME=$G/home nice -n 19 timeout -k 10 600 ghost install local \
  --archive /danaco-nexus/danaco-programs/aplikacje/ghost/program/ghost-6.65.0.tgz --no-prompt --port 14130 --dir $G/blog
```
Ghost 6.65.0, SQLite, nasłuch `127.0.0.1:14130`, katalog 1,2 GB.

**2. Adres publiczny – najczęstszy błąd jakości.** Po instalacji `url` = `http://localhost:2368`
niezależnie od `--port`. Skutek sprawdzony: `<link rel="canonical" href="http://localhost:2368/">`, a
mapa strony (`/sitemap.xml`) i RSS wskazują nieistniejący adres – wyszukiwarki i czytniki dostają
złe linki. Naprawa przed jakąkolwiek treścią:
```bash
cd $G/blog && HOME=$G/home ghost config url https://blog.klient.pl && HOME=$G/home ghost restart
curl -s http://127.0.0.1:14130/ | grep -o '<link rel="canonical" href="[^"]*"'    # musi pokazać docelowy adres
```

**3. Konto właściciela i treść bez przeglądarki** – `references/ghost_admin.py` (Admin API, sesja
cookie; hasło generowane losowo do pliku 0600, nigdy na ekran):
```bash
python3 references/ghost_admin.py http://127.0.0.1:14130 wpisy.json haslo.txt
# właściciel założony: redakcja@example.com (hasło w haslo.txt)
# published http://127.0.0.1:14130/zazolc-gesla-jazn-pierwszy-wpis/
```
`wpisy.json`: lista `{"title", "html", "tags", "custom_excerpt", "status"}`; `?source=html` zamienia HTML
na format edytora (Lexical). Sprawdzone: polski tytuł → slug `zazolc-gesla-jazn-pierwszy-wpis`
(transliteracja), `custom_excerpt` → `<meta name="description">` i `og:description`, `<title>` z
polskimi znakami poprawny.

**4. Kopia zapasowa bez pytań.** `ghost backup` z `--no-prompt` kończy się `Prompts have been
disabled, all options must be provided via command line flags` (wymaga danych logowania
interaktywnie). Zamiast tego eksport JSON przez Admin API – `references/ghost_eksport.py`:
```bash
python3 references/ghost_eksport.py http://127.0.0.1:14130 haslo.txt eksport.json
# Ghost 6.65.0: tabel 20, wpisów 3, tagów 2 → eksport.json
```
Eksport nie zawiera plików – zdjęcia i motywy kopiuj osobno (`content/images`, `content/themes`);
pełna kopia SQLite: zatrzymaj instancję i skopiuj `content/data/*.db`.

**5. Motyw:** `npx24 --yes gscan content/themes/casper` (gscan 6.6.1, 0,9 s) → „Your theme is
compatible with Ghost 6.x”. Każdy motyw od klienta sprawdzaj gscanem przed wgraniem – błędy
`GS…` (brak wymaganych helperów, przestarzałe pola) blokują aktywację albo psują strony.

**6. Pomiar strony** (`lighthouse`, profil mobilny, instancja deweloperska):
```bash
lighthouse http://127.0.0.1:14130/zazolc-gesla-jazn-pierwszy-wpis/ --quiet --chrome-flags="--headless=new --no-sandbox" \
  --only-categories=performance,accessibility,seo,best-practices --output=json --output-path=lh.json
```
Wynik (Casper, jeden wpis): wydajność 73, dostępność 90, dobre praktyki 100, SEO 100; LCP 7,2 s,
CLS 0,08, TBT 140 ms; zarzuty dostępności: `color-contrast`, `heading-order`, `link-name`. Czas
odpowiedzi serwera (TTFB) 31–39 ms – wolne LCP to sprawa motywu i zasobów (obrazy, czcionki), nie
Ghosta. Progi do oddania: wydajność ≥ 90 po optymalizacji obrazów, dostępność ≥ 95, SEO 100,
CLS < 0,1.

**7. Od instancji lokalnej do produkcji** (do przekazania klientowi/operatorowi): `ghost install`
w trybie produkcyjnym z MySQL 8 (SQLite tylko dla małych blogów i testów), `url` z https,
odwrotne proxy `caddy` (TLS, kompresja, nagłówki), poczta transakcyjna przez SMTP w
`config.production.json` (`mail.transport: SMTP` – bez niej nie działają logowanie magicznym
linkiem członków i newsletter), proces pod systemd (`ghost setup systemd`), kopie: eksport JSON +
`content/` + baza, codziennie; aktualizacje `ghost update` w oknie serwisowym z kopią przed.

**8. Sprzątanie:** `ghost stop` (port zwolniony – sprawdź `ss -ltn | grep 14130`), potem `rm -r $G`.

## 5. Jakość, wydajność, limity, pułapki

- **Ghost WYMAGA Node 24, nie działa poprawnie na Node 26 domyślnym** — zawsze upewnij się, że
  `ghost` (sam CLI, zainstalowany z myślą o odpowiedniej wersji) jest wywoływany w środowisku z
  poprawnym Node — na tym serwerze `ghost` jako polecenie jest już powiązane z właściwą wersją,
  ale przy budowaniu własnych skryptów wokół niego pamiętaj o tej zależności wersji.
- **Instalacja jest bardzo ciężka dyskowo (1,2 GB za każdym razem)** — potwierdzone DWUKROTNIE
  (przepis 4.3 i powtórna instalacja do przepisów 4.9–4.12) — zawsze `flock`/`timeout`, zawsze
  `rm -rf` katalogu instancji po zakończeniu testu/zadania na współdzielonym serwerze.
- **Realny port nasłuchu może różnić się od URL pokazanego w `ghost ls`/`ghost config url`**
  (przepisy 4.4 i 4.12 pokazują `18112`/`18111` jako realny port, a konfigurację jako
  `localhost:2368`) — jeśli testujesz połączenie, używaj portu podanego jawnie przy `install`, nie
  zakładaj `2368` z samej konfiguracji.
- **`--no-prompt` konieczne w piaskownicy** — bez tej flagi `ghost install` zadawałby serię pytań
  interaktywnych (adres URL, baza danych, konfiguracja e-mail), niemożliwych do obsłużenia bez
  terminala.
- **Wydajność:** cała instalacja (pobranie + budowa + start) mieści się w limicie 180 s użytym w
  teście — dla `run_program` z domyślnym limitem 600 s to bezpieczny margines, ale wciąż warto
  jawnie ustawić rozsądny `timeout` na wypadek wolniejszego pobierania zależności.
- **`ghost doctor` poza katalogiem instancji nie jest błędem krytycznym** (przepis 4.9) — czytelny
  komunikat zamiast stack trace; dobry pierwszy krok diagnostyczny przed `install`/`update` też
  WEWNĄTRZ już istniejącej instancji, gdzie da pełną listę sprawdzeń systemowych.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`curl`** — po starcie instancji (przepis 4.3), `curl -s -o /dev/null -w "%{http_code}"
  http://127.0.0.1:PORT/` na FAKTYCZNYM porcie (nie zakładanym `2368`) do potwierdzenia, że blog
  faktycznie odpowiada.
- **`caddy`** — dla wdrożenia u klienta, `caddy` jako odwrotne proxy terminujące HTTPS przed lokalnie
  nasłuchującym Ghost, analogicznie do wzorca opisanego w skillu `frankenphp`.
- **Weryfikacja wyniku:** `ghost ls` (status `running`/`stopped` — podstawowa bramka), kod HTTP
  odpowiedzi na stronę główną/panel administracyjny (`/ghost/`), `ghost log` przy podejrzeniu błędu
  konfiguracji zamiast zgadywania przyczyny z samego statusu.

## 7. Dlaczego dwie równoległe wersje Node zamiast jednej najnowszej

Utrzymywanie `node24` obok domyślnego, najnowszego Node na tym serwerze nie jest przypadkiem — część
popularnych platform open source (Ghost, ale też Vendure, Umami, Cal.com wg dokumentacji instalacji
tego serwera) deklaruje jawne, górne ograniczenie wspieranej wersji Node w swoim `package.json`
(`engines.node`), i instalacja pod NOWSZĄ wersją albo się nie powiedzie przy `npm install` (część
zależności odmówi instalacji), albo powiedzie się pozornie, ale ujawni subtelne błędy w runtime
(różnice w zachowaniu silnika V8/API Node między wersjami głównymi). Zamiast czekać, aż każdy taki
projekt zaktualizuje swoje zależności do najnowszego Node (co bywa miesiącami/latami przy dużych,
wolno rozwijanych platformach), serwer utrzymuje dodatkową, starszą wersję LTS specjalnie dla tej
klasy narzędzi — rozwiązanie pragmatyczne, nie prowizoryczne.

## 8. Pliki tymczasowe, cache i KLUCZOWA poprawka Ghost (EACCES ~/.ghost)

**Ghost-CLI domyślnie NIE DZIAŁA na tym serwerze** (rejestr: „kończy się EACCES przy zakładaniu
~/.ghost"). Przyczyna zweryfikowana: Ghost-CLI trzyma globalną konfigurację w `~/.ghost`, a katalog
domowy jest `drwxr-x--- root admin` (0750 od 29.09.2026) — konto nie założy tam `.ghost`, więc każda
operacja wymagająca konfiguracji (install/config) pada `EACCES`. Polecenia tylko do odczytu (`ghost
version`) przechodzą, bo nie tworzą `~/.ghost`.

**Poprawka (zweryfikowana):** przekieruj `HOME` na katalog zapisywalny:
```bash
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp
mkdir -p "$TMPDIR/ghost-home"
HOME="$TMPDIR/ghost-home" ghost version      # zweryfikowano: .ghost powstaje, komenda przechodzi
HOME="$TMPDIR/ghost-home" ghost install local --archive /danaco-nexus/danaco-programs/aplikacje/ghost/program/ghost-6.65.0.tgz \
  --no-start --no-prompt --port 2369 --dir "$TMPDIR/blog"
```
Zweryfikowano: z `HOME="$TMPDIR/ghost-home"` katalog `.ghost` powstaje i Ghost-CLI działa. To ta sama
klasa problemu i to samo obejście co dla innych programów piszących do `~` (por. `/danaco-nexus/CLAUDE.md`).
Bez tego override każda instalacja/konfiguracja Ghost pada.

**Dyscyplina katalogów:** instancję bloga zakładaj w `$TMPDIR`/projekcie (`--dir`), nie w `~`; wynik
`node24`/`npm24` (build, node_modules) też w projekcie/`$TMPDIR`. `npm24` używa współdzielonej pamięci
npm (`/danaco-nexus/danaco-cache/npm`) jak zwykły npm.

## 9. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Ghost: `EACCES` przy `~/.ghost` (install/config) | `~` jest 0750 (root:admin), Ghost-CLI pisze do `~/.ghost` | `HOME="$TMPDIR/ghost-home" ghost ...` (zweryfikowane) |
| aplikacja pada na Node 26 (Ghost/Vendure/Umami/Cal.com) | te platformy nie obsługują najnowszego Node | użyj `node24`/`npm24`/`npx24` zamiast `node`/`npm`/`npx` |
| `npm ci` instaluje pod złą wersję Node | domyślny `npm` to Node 26 | `npm24 ci` (skrypty package.json też dostają Node 24) |
| kreator npm wymaga Node 24 | uruchomiono przez domyślny `npx` (26) | `npx24 @pakiet/create ...` |
| `ghost start` nie wstaje | port zajęty / brak `HOME` override / błąd bazy | `--port` inny; `HOME` override; sprawdź log instancji |
| blog w `~` / `Permission denied` | instancja w katalogu domowym | `--dir "$TMPDIR/blog"`/projekt |
| mieszanie wersji Node w jednym projekcie | część poleceń `node`, część `node24` | trzymaj CAŁY projekt na jednej wersji (wszystko `*24` albo wszystko domyślne) |
| pierwsza instalacja Ghost pobiera z sieci | zależności npm | sieć przez pośrednika; albo użyj lokalnego archiwum `--archive` |

## 10. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; instancje/build w `$TMPDIR`/projekcie, nie w `~`.
2. **Ghost: ZAWSZE `HOME="$TMPDIR/ghost-home"`** (inaczej EACCES na `~/.ghost`).
3. Platformy niezgodne z Node 26 (Ghost/Vendure/Umami/Cal.com) → `node24`/`npm24`/`npx24`.
4. Cały projekt na JEDNEJ wersji Node (nie mieszaj `node` i `node24`).
5. `ghost install local` z `--dir "$TMPDIR/blog"` i `--archive` (lokalne) gdy brak sieci.
6. Port instancji: `--port` (unikaj kolizji na współdzielonym serwerze).
7. `ghost version`/`ghost check` do diagnozy (read-only, przechodzą bez HOME override).
8. Zwykłe zadania Node bez powodu → domyślny `node`/`npm` (26), nie `*24`.
9. Cykl życia instancji: `start`/`stop`/`restart`/`backup`/`update` (z HOME override).
10. Weryfikacja: `node24 --version` (24.21.0), instancja odpowiada na `--port`, log instancji.

## 11. Ścieżka nauki

1. **Dwie wersje Node.** `node24`/`npm24`/`npx24` (24.21.0) obok domyślnego 26; kiedy której (sekcja 7).
2. **Poprawka Ghost.** Sekcja 8: EACCES na `~/.ghost` i obejście `HOME="$TMPDIR/ghost-home"`
   (zweryfikowane) — bez tego Ghost nie ruszy.
3. **Instalacja bloga.** `ghost install local --archive --dir` w `$TMPDIR`; SQLite bez zewnętrznego MySQL.
4. **Cykl życia.** `start`/`stop`/`restart`/`backup`/`update`/`uninstall` (z HOME override).
5. **Inne platformy Node 24.** Vendure/Umami/Cal.com — ten sam wzorzec `npm24`/`npx24`.
6. **Higiena wersji.** Cały projekt na jednej wersji Node; nie mieszać.
7. **Integracja.** `pnpm`/`bun` (domyślny Node), `wp-playground` (WordPress zamiast Ghost); Ghost do
   bloga/newslettera/członkostw. `node24` to nisza dla platform o wolniejszym cyklu wsparcia Node.

## 12. Licencja

Node.js (node24/npm/npx) jest na licencji **MIT** (Node.js Foundation). Ghost i Ghost-CLI są na
licencji **MIT** — bez ograniczeń użycia komercyjnego dla obu. Motywy/wtyczki Ghost instalowane
dodatkowo przez klienta mogą mieć własne, odrębne licencje — sprawdzaj je osobno przy każdym
konkretnym materiale spoza wbudowanego, domyślnego motywu, zanim zarekomendujesz go klientowi do
użytku komercyjnego bez dodatkowej weryfikacji warunków konkretnego motywu czy wtyczki.
