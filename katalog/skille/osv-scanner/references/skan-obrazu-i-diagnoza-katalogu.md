# osv-scanner — skan obrazu kontenera i dalsza diagnoza trybu katalogowego (materiał uzupełniający)

## 1. `osv-scanner scan image` — skan obrazu/archiwum kontenera

Poza `scan source` (lockfile/manifest projektu), `osv-scanner` umie też skanować obraz
kontenera lub jego zarchiwizowaną postać (plik `.tar` z `docker save`):

```
osv-scanner scan image nazwa_obrazu:tag
osv-scanner scan image --archive obraz.tar
osv-scanner scan image --serve --archive obraz.tar   # raport HTML serwowany lokalnie
```

To pokrywa się funkcjonalnie z `trivy image`, ale `osv-scanner` skupia się na pakietach
językowych **wewnątrz** warstw obrazu (np. `pip install` w warstwie Dockera), niekoniecznie na
pakietach systemowych menedżera dystrybucji (apt/apk) — dla pełnego obrazu ryzyka kontenera w
Danaco lepiej użyć `trivy image`, które ma szerszą bazę dla warstwy systemowej OS. Nie testowano
`scan image` na tym serwerze (brak obrazu Dockera przygotowanego do testu w tej sesji, a budowa
obrazu tylko do testu skanera byłaby nieproporcjonalnym kosztem czasu) — do zweryfikowania przy
pierwszym realnym użyciu z obrazem Danaco.

## 2. `experimental-mcp` — osv-scanner jako serwer MCP

```
osv-scanner experimental-mcp
```

Uruchamia `osv-scanner` jako serwer Model Context Protocol, czyli dokładnie ten sam mechanizm,
przez który agenty (w tym Nexus) mogą wołać narzędzia. Cecha eksperymentalna w wersji 2.6.0 —
nie testowana na tym serwerze, bo Nexus i tak woła programy przez `run_program`/piaskownicę, nie
przez osobny serwer MCP per program; wspominam tu wyłącznie dla kompletności, gdyby architektura
Nexusa kiedyś ewoluowała w stronę bezpośrednich serwerów MCP dla programów serwera.

## 3. Dalsza diagnoza usterki trybu katalogowego (sekcja 2.2 głównego SKILL.md)

Obserwacja z testów: log zawsze pokazuje `Starting filesystem walk for root: /` niezależnie od
podanej ścieżki (względnej `.` czy bezwzględnej pełnej ścieżki), a licznik `Extract calls`
zostaje na zerze mimo obecności pliku blokady dokładnie w skanowanym katalogu. Tryb `-L
<plik>` (skan jednego wskazanego pliku) natomiast działa bezbłędnie za każdym razem, z tym samym
plikiem, w tym samym katalogu.

Hipoteza (nie zweryfikowana, bo wymagałaby dostępu do kodu źródłowego `osv-scalibr` i/lub
uprawnień do zmiany konfiguracji piaskownicy, czego to zlecenie zabrania): mechanizm chodzenia
po katalogach w bibliotece `osv-scalibr` (używanej wewnętrznie przez `osv-scanner` do
przechodzenia drzewa plików) może zakładać dostęp do prawdziwego roota systemu plików (`/`) do
budowy względnych ścieżek wyników, a piaskownica Nexusa (namespace plikowy `bwrap`, montowanie
tylko katalogu roboczego zadania) sprawia, że biblioteka "widzi" inny root niż oczekuje. To
tłumaczyłoby, dlaczego log zawsze drukuje `/` — być może wewnętrzny algorytm liczy ścieżkę
względną do prawdziwego `/` hosta, a w bwrap ten punkt odniesienia nie pokrywa się z katalogiem
przekazanym w argumencie.

**Zalecenie praktyczne, niezależne od przyczyny:** dopóki ktoś nie zdiagnozuje i nie naprawi
tego w obrazie/konfiguracji piaskownicy (poza zakresem tego zlecenia — "nie zmieniaj niczego w
`/danaco-nexus/danaco-programs`, `/etc` ani repozytoriach"), agent Nexusa ma zawsze:

1. Znaleźć pliki blokady w katalogu roboczym zadania (`fd` po wzorcach: `package-lock.json`,
   `yarn.lock`, `pnpm-lock.yaml`, `go.sum`, `go.mod`, `requirements.txt`, `Pipfile.lock`,
   `poetry.lock`, `Cargo.lock`, `Gemfile.lock`, `composer.lock`).
2. Wywołać `osv-scanner scan source` z **jedną lub wieloma flagami `-L`** wskazującymi te pliki
   wprost — nigdy nie polegać na samym katalogu/`-r`.
3. Jeśli w przyszłości aktualizacja `osv-scanner` albo zmiana konfiguracji piaskownicy naprawi
   tryb katalogowy, ten skill wymaga aktualizacji (usunięcie zalecenia obejścia) — warto przy
   okazji kolejnej weryfikacji skilli (pole `zweryfikowano` w rejestrze) ponownie sprawdzić
   `osv-scanner scan source -r .` w prostym katalogu testowym.

## 4. Lista rozpoznawanych typów lockfile (dla kroku 1 powyżej)

Na podstawie dokumentacji narzędzia i obserwacji nazw w komunikatach (`Scanned ... file and
found N packages`), `osv-scanner` rozpoznaje typ ekosystemu po **nazwie pliku**, nie po
zawartości — dlatego `-L go.mod` zadziałało bez dodatkowego wskazywania ekosystemu. Najczęstsze
w projektach Danaco:

| Plik | Ekosystem |
|---|---|
| `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml` | npm |
| `requirements.txt`, `Pipfile.lock`, `poetry.lock`, `uv.lock` | PyPI |
| `go.mod`, `go.sum` | Go |
| `Cargo.lock` | crates.io (Rust) |
| `Gemfile.lock` | RubyGems |
| `composer.lock` | Packagist (PHP) |
| `pom.xml`, `*.gradle.lockfile` | Maven/Gradle |

Dla nietypowej nazwy pliku (np. przemianowanego lockfile) użyj składni `-L
ekosystem:ścieżka`, np. `-L npm:zaleznosci.lock` (nie testowane na tym serwerze — standardowe
pliki o kanonicznych nazwach wystarczyły do weryfikacji wszystkich przypadków w tym skillu).

## 5. Kolejność w praktyce dla agenta

Gdy użytkownik przynosi cały katalog projektu (nie pojedynczy plik), sekwencja dla agenta jest
zawsze taka sama: wylistuj katalog roboczy, dopasuj nazwy z tabeli wyżej, zbuduj listę argumentów
`-L` (po jednym na każdy znaleziony plik blokady, możliwe wiele naraz — przepis 11 w SKILL.md),
uruchom jedno wywołanie `osv-scanner scan source` z tą listą i dopiero wtedy interpretuj wynik.
Pomiń krok "spróbuj najpierw skanu katalogowego, a jak nie zadziała to przejdź na `-L`" — to
tylko marnuje czas na przewidywalnie pustym wyniku.
