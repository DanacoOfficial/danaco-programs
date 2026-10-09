# node24-i-ghost — konfiguracja Ghost w szczegółach, motywy, wiele instancji

## Jak współistnieją dwie wersje Node na jednym serwerze

`node24`/`npm24`/`npx24` (SKILL.md, sekcja 2) to NIE wynik `nvm`/`fnm` (menedżera wersji
przełączającego jedno globalne polecenie `node`) — to OSOBNE, jawnie nazwane polecenia w
`/danaco-nexus/danaco-programs/bin/`, obok zwykłego `node`/`npm`/`npx` wskazującego na Node 26. Praktyczna
różnica względem `nvm`: nie trzeba nic "aktywować"/"przełączać" w bieżącej powłoce (`nvm use 24`) —
obie wersje są dostępne RÓWNOCZEŚNIE pod różnymi nazwami, bez ryzyka, że skrypt odziedziczy złą
wersję z powłoki nadrzędnej. Dla agenta oznacza to, że wybór wersji jest jawny i widoczny wprost w
poleceniu (`node24 skrypt.js` kontra `node skrypt.js`), a nie ukryty w stanie środowiska
ustawionym wcześniej — mniejsze ryzyko pomyłki przy pisaniu skryptu dla klienta, który sam nie ma
takiego mechanizmu i może pomylić wersje.

Konsekwencja dla `npm24 install` w katalogu projektu: `package.json` projektu (jak Ghost) sam nie
"wie", którym poleceniem został zainstalowany — jeśli po instalacji przez `npm24` ktoś uruchomi
projekt przez zwykły `node` (26.x) zamiast `node24`, natywne moduły skompilowane pod ABI Node 24
(jak `better-sqlite3`/`sharp` z przepisu 4.3 głównego pliku) mogą się nie załadować albo zgłosić
niezgodność wersji silnika. Zasada praktyczna: cały cykl życia jednego projektu (instalacja, budowa,
uruchomienie) trzyma się KONSEKWENTNIE jednej rodziny poleceń — albo cały czas `node24`/`npm24`,
albo cały czas domyślne `node`/`npm`, nigdy mieszanki w ramach tego samego `node_modules`.

## Architektura zawartości i motywów Ghost

Instancja Ghost (przepis 4.3 głównego pliku) po instalacji ma strukturę katalogów istotną przy
dalszej pracy:

```
ghost-test/
  content/
    themes/          # motywy - Casper (domyslny) plus wlasne
    images/          # obrazy przesylane przez panel administracyjny
    data/             # baza SQLite (ghost-local.db) w trybie lokalnym
    settings/         # ustawienia w formie plikow (redirects.json, routes.yaml)
    logs/             # logi aplikacji
  versions/           # kolejne wersje silnika Ghost (aktualizacje trzymaja historie)
  config.production.json   # albo config.development.json dla ghost install local
```

**Motywy** Ghost są pisane w silniku szablonów Handlebars (`.hbs`) z konwencją nazewnictwa plików
zbliżoną do WordPressa (`index.hbs`, `post.hbs`, `page.hbs`, `tag.hbs`, `author.hbs`) — dla klienta
chcącego WŁASNY wygląd bloga, motyw to katalog w `content/themes/nazwa/` z plikiem `package.json`
deklarującym m.in. minimalna wspierana wersja Ghost (`engines.ghost`). Instalacja nowego motywu
przez panel administracyjny (przesłanie archiwum ZIP) albo ręcznie przez skopiowanie katalogu do
`content/themes/` i `ghost restart`, by silnik go wykrył.

## Konfiguracja poczty (newsletter) — kluczowa funkcja Ghost

Ghost to nie tylko blog — wbudowana funkcja **newslettera e-mail** (wysyłka nowych wpisów do
subskrybentów) wymaga skonfigurowania dostawcy poczty transakcyjnej w `config.production.json`
(sekcja `mail`) albo przez `ghost config`:

```bash
ghost config mail.transport SMTP
ghost config mail.options.host smtp.dostawca.pl
ghost config mail.options.port 587
ghost config mail.options.auth.user uzytkownik@domena.pl
ghost config mail.options.auth.pass HASLO_Z_SEKRETU_KLIENTA
```

Bez tej konfiguracji instancja Ghost w pełni działa jako blog (panel administracyjny, publikacja
wpisów, motywy), ale funkcja newslettera/zapraszania subskrybentów zwróci błąd przy próbie wysyłki —
częsty punkt zgłoszeń klienta "wysyłka nie działa" przy świeżo postawionej instancji. Hasła/klucze
dostawcy poczty klienta to SEKRET — nigdy nie wpisuj ich na stałe w skrypcie testowym ani w treści
skilla; w prawdziwym wdrożeniu pochodzą z bezpiecznego magazynu konfiguracji klienta, nie z
piaskownicy zadania.

## Wiele instancji Ghost na jednym serwerze

`ghost ls` (przepis 4.4 głównego pliku) wypisuje WSZYSTKIE instancje zarządzane przez Ghost-CLI na
danej maszynie, niezależnie od katalogu, z którego akurat wywołano polecenie — CLI trzyma globalny
rejestr instancji (`~/.ghost/config`) z ich lokalizacją i portem. Praktyczny wzorzec dla klienta
potrzebującego kilku blogów/newsletterów (np. osobne marki) na jednym serwerze:

```bash
mkdir blog-marka-a && cd blog-marka-a && ghost install local --no-prompt --port 2368
cd .. && mkdir blog-marka-b && cd blog-marka-b && ghost install local --no-prompt --port 2369
ghost ls   # obie instancje razem, z osobnymi portami i statusem
```

Każda instancja ma WŁASNY katalog `content/` (osobna baza, osobne motywy, osobne obrazy) — pełna
izolacja danych między markami/klientami na tym samym serwerze, jedyna współdzielona część to sam
silnik Node i pakiet `ghost-cli` globalny. Polecenia cyklu życia (`start`/`stop`/`restart`/`backup`)
działają zawsze na instancji w BIEŻĄCYM katalogu roboczym — `cd` do właściwego katalogu przed
wydaniem polecenia albo `--dir KATALOG` jawnie, inaczej łatwo pomylić, którą instancję się zatrzymuje
na serwerze z wieloma blogami klienta.

## `ghost update`, `ghost backup`, cykl życia długoterminowy

Dla instancji, która ma żyć dłużej niż jedno zadanie (poza tą piaskownicą, na trwałej infrastrukturze
klienta), istotne polecenia cyklu życia poza już przetestowanymi (`install`/`start`/`stop`):

| Polecenie | Zastosowanie |
|---|---|
| `ghost update` | aktualizacja silnika Ghost do najnowszej (albo wskazanej) wersji w tej samej instancji |
| `ghost update --rollback` | powrót do POPRZEDNIEJ wersji, jeśli aktualizacja wprowadziła regresję |
| `ghost backup` | eksport zawartości (baza + obrazy + ustawienia) do archiwum — kopia zapasowa przed ryzykowną operacją |
| `ghost uninstall` | pełne usunięcie instancji (odwrotność `install`) |
| `ghost doctor` | diagnostyka środowiska PRZED `install`/`update` — wychwytuje niezgodność wersji Node, brakujące zależności systemowe |

Katalog `versions/` (widoczny w strukturze wyżej) to mechanizm Ghost trzymający poprzednie wersje
silnika obok bieżącej właśnie po to, by `--rollback` było możliwe bez ponownego pobierania z sieci —
podobnie do wzorca "blue-green" znanego z wdrożeń serwerowych, tylko na poziomie pojedynczej
instalacji CLI.

## Ghost kontra alternatywy — kiedy klient powinien wybrać co innego

| Potrzeba klienta | Rekomendacja zamiast Ghost |
|---|---|
| Blog/CMS z ekosystemem tysięcy wtyczek, WooCommerce | WordPress przez `frankenphp`/`wp-playground` (osobne skille) |
| Statyczna strona firmowa bez CMS, aktualizacje rzadkie | generator statyczny (`hugo`, osobna paczka) — zero bazy danych, zero procesu serwerowego do utrzymania |
| Sklep e-commerce zaawansowany | dedykowana platforma e-commerce (poza zakresem tej paczki) |
| Blog + newsletter jako GŁÓWNA funkcja, prosty, szybki panel | **Ghost** — jego naturalna nisza, newsletter wbudowany od podstaw, nie jako doklejona wtyczka |
| CRM/ERP z modułem treści | `odoo` (osobna paczka) zamiast doklejania CMS do systemu ERP |

Ghost wyróżnia się na tle WordPressa mniejszym, prostszym rdzeniem (brak analogicznego do
WordPressa rozrostu przez tysiące wtyczek osób trzecich o różnej jakości) kosztem mniejszej
elastyczności — dobry wybór, gdy klient chce PROSTY, szybki blog/newsletter bez rozbudowanych
wymagań e-commerce/członkostwa niestandardowego, gorszy, gdy klient oczekuje gotowej wtyczki na
każdą możliwą funkcję jak w ekosystemie WordPressa.

## Bezpieczeństwo przy wdrożeniu produkcyjnym u klienta

- **Port instancji nigdy nie powinien być wystawiony bezpośrednio do internetu** — zawsze za
  odwrotnym proxy (`caddy`, analogicznie do wzorca w skillu `frankenphp`) terminującym HTTPS; sam
  Ghost nie jest projektowany jako serwer brzegowy obsługujący ruch publiczny wprost.
- **Panel administracyjny (`/ghost/`)** to najbardziej wrażliwy punkt instancji — pełny dostęp do
  treści, ustawień poczty, kluczy integracji; przy wdrożeniu u klienta warto rozważyć dodatkowe
  ograniczenie dostępu do tej ścieżki na poziomie proxy (np. dopuszczenie tylko z adresów IP biura
  klienta), jeśli charakter treści na to pozwala.
- **`ghost config`** (przepis 4.7 głównego pliku) zapisuje wartości WPROST do pliku
  `config.production.json` w postaci czytelnego JSON, w tym poświadczenia poczty — plik ten
  wymaga takiej samej ochrony jak inne pliki z sekretami (prawa dostępu ograniczone do użytkownika
  usługi, nigdy w publicznym repozytorium razem z kodem motywu).
- **Aktualizacje (`ghost update`)** warto wykonywać regularnie — jak każda platforma z panelem
  administracyjnym dostępnym z sieci, nieaktualizowana instancja Ghost jest potencjalnym celem
  znanych podatności starszych wersji; `ghost doctor` przed aktualizacją zmniejsza ryzyko, że sama
  aktualizacja przerwie działającą instancję.
