# przeszukiwanie-kodu-zrodlowego — REST API OpenGrok i szczegóły wdrożenia Tomcat

Materiał uzupełniający do `SKILL.md`. Wszystkie parametry oznaczone „potwierdzone testem" zostały
faktycznie odpytane przez `scripts/tomcat-demo.sh` na indeksie z przepisu 8 głównego pliku; reszta
jest wprost udokumentowanym zachowaniem tego samego endpointu, ale nie została oddzielnie
przetestowana w tej sesji — traktuj to rozróżnienie poważnie przed założeniem, że coś zadziała.

## `/api/v1/search` — parametry zapytania

| Parametr | Działanie | Status |
|---|---|---|
| `full=<fraza>` | Pełnotekstowe wyszukiwanie we wszystkich zaindeksowanych plikach. | **Potwierdzone testem** — zwraca `resultCount`, mapę ścieżka→lista trafień z `line`/`lineNumber`/`tag`. |
| `def=<symbol>` | Wyszukiwanie wśród **definicji** symboli (wymaga Universal Ctags przy indeksowaniu, `-c` w `opengrok-indexer`). | **Potwierdzone testem** — pole `tag` w wyniku pokazuje rodzaj definicji wg Ctags (`function`, `func`, `package`...). |
| `path=<fragment_sciezki>` | Ogranicza wynik do plików, których ścieżka zawiera podany fragment. | **Potwierdzone testem** — zwraca trafienie nawet bez frazy tekstowej (samo dopasowanie ścieżki). |
| `refs=<symbol>` | W starszym, formularzowym interfejsie wyszukiwania OpenGrok (`q`/`defs`/`refs`/`path`/`hist`) odpowiadał wyszukiwaniu **odwołań** do symbolu. | **Przetestowane i obalone dla tej wersji REST API:** samo `refs=oblicz_sume` zwraca `HTTP 400 Bad Request` — ten parametr **nie** jest przyjmowany samodzielnie przez `/api/v1/search` w OpenGrok 1.14.19 w tej konfiguracji. Nie zakładaj automatycznie zgodności nazw parametrów ze starszą dokumentacją/poradnikami sprzed przejścia na REST API — sprawdzaj empirycznie kodem HTTP. |
| `maxresults=<N>` | Limit liczby wyników. | Użyte we wszystkich przepisach (`&maxresults=10`), działa zgodnie z oczekiwaniem. |
| `projects=<nazwa>` | Ogranicza wyszukiwanie do konkretnego projektu (przy `-P` w indekserze, wiele projektów w jednym source roocie). | Nieprzetestowane — nasz indeks testowy to jeden, płaski katalog bez `-P`. |
| `start=<N>` | Przesunięcie stronicowania wyników. | Nieprzetestowane, ale zgodne z polami `startDocument`/`endDocument` widocznymi w każdej odpowiedzi JSON. |

**Format odpowiedzi** (potwierdzony wielokrotnie): JSON z polami `time` (ms po stronie serwera),
`resultCount`, `results` (mapa ścieżka→lista obiektów `{line, lineNumber, tag}`, `line` z
fragmentem dopasowania otoczonym `<b>...</b>`), `startDocument`, `endDocument`.

## Inne endpointy REST — status uwierzytelniania

| Endpoint | Wynik testu | Interpretacja |
|---|---|---|
| `/api/v1/search?...` | 200, dane | Otwarty domyślnie. |
| `/xref/<ścieżka>` | 200, HTML | Otwarty domyślnie (przeglądanie źródła z podświetleniem). |
| `/api/v1/projects` | **401 Unauthorized** | Endpoint administracyjny — wymaga skonfigurowanego uwierzytelnienia (poza zakresem jednorazowej demonstracji w piaskownicy). |
| `/api/v1/configuration` | **401 Unauthorized** | Jak wyżej — odczyt/zmiana globalnej konfiguracji silnika jest chroniony. |

Wzorzec jest spójny: **odczyt wyników wyszukiwania i przeglądanie kodu są otwarte, zarządzanie
instancją wymaga uwierzytelnienia** — zgodne z rozsądnym domyślnym ustawieniem bezpieczeństwa, nie
błąd konfiguracji do „naprawienia" przy jednorazowej demonstracji.

## Szczegóły wdrożenia tymczasowego Tomcata (dwie pułapki napotkane przy budowie `scripts/tomcat-demo.sh`)

**1. `override` w `<Parameter>` kontekstu Tomcat działa odwrotnie, niż intuicja podpowiada.**
`web.xml` aplikacji `source.war` deklaruje domyślną wartość parametru `CONFIGURATION`:
```xml
<context-param>
    <param-name>CONFIGURATION</param-name>
    <param-value>/var/opengrok/etc/configuration.xml</param-value>
</context-param>
```
Nadpisanie go przez plik kontekstu Tomcat (`conf/Catalina/localhost/source.xml`) wymaga
**`override="false"`**:
```xml
<Context docBase="/sciezka/do/source.war">
    <Parameter name="CONFIGURATION" value="/nasza/configuration.xml" override="false"/>
</Context>
```
Znaczenie atrybutu wg dokumentacji Tomcat: `override="true"` (wartość **domyślna**, gdy atrybut
pominięty) oznacza „**zezwól**, żeby web.xml aplikacji nadpisał tę wartość" — czyli z
`override="true"` (albo bez atrybutu) **wygrywa web.xml**, nie nasz plik kontekstu. Potwierdzone
testem: z `override="true"` webapp rzucał przy starcie `FileNotFoundException` próbując otworzyć
nieistniejący `/var/opengrok/etc/configuration.xml`, mimo poprawnie podanej naszej ścieżki w tym
samym pliku — dopiero `override="false"` naprawiło problem.

**2. `catalina.sh stop -force` potrzebuje `CATALINA_PID` ustawionego z góry.** Bez tej zmiennej
polecenie `stop` przy nieudanym eleganckim zamknięciu (np. webapp nadal się inicjalizuje) kończy
się komunikatem `Kill failed: $CATALINA_PID not set` zamiast wymusić zamknięcie procesu. Zawsze
ustawiaj `export CATALINA_PID="$CATALINA_BASE/catalina.pid"` przed `catalina.sh start`, żeby
`stop -force` miał z czego odczytać PID do ubicia w ostateczności.

**3. Wiązanie tylko na `127.0.0.1`.** `<Connector port="..." address="127.0.0.1" .../>` w
`server.xml` — bez jawnego `address`, Tomcat domyślnie nasłuchuje na wszystkich interfejsach
(`0.0.0.0`), co na współdzielonym serwerze produkcyjnym jest niepotrzebnym ryzykiem nawet dla
demonstracji trwającej kilkanaście sekund. Zawsze wiąż jawnie do loopbacku, gdy cel to tylko
lokalne zapytanie z tego samego hosta.

## Pełna etykieta `native-pygments` w `gtags.conf` (fragment potwierdzony na serwerze)

```
native-pygments:\
	:tc=builtin-parser:tc=pygments-parser:tc=htags:
```
Reguła scalania (komentarz w tym samym pliku, `/etc/gtags/gtags.conf`): „jeśli wbudowany parser
istnieje dla danego typu pliku, jest używany; w przeciwnym razie, jeśli istnieje parser Pygments,
jest używany" — czyli C/C++/Java/PHP zawsze idą szybką ścieżką wbudowaną, a każdy inny język
rozpoznawany przez Pygments (setki lekserów — Python, Go, Rust, TypeScript, Kotlin, Ruby...) trafia
do wtyczki `pygments-parser.so` (potwierdzone zainstalowaną wtyczką: `/danaco-nexus/danaco-programs/kod/gnu-global/program/usr/lib/x86_64-linux-gnu/gtags/pygments-parser.so`,
Pygments 2.21.0). Inne gotowe etykiety w tym samym pliku: `native` (tylko wbudowany parser,
domyślna), `pygments` (tylko wtyczka, nawet dla C/C++/Java/PHP — wolniejsze niż `native-pygments`
bez korzyści), `ctags`/`new-ctags` (odpowiednio Exuberant/Universal Ctags jako silnik zamiast
wbudowanego parsera — alternatywa, gdy potrzebne dokładnie te same reguły rozpoznawania symboli co
w samodzielnym `ctags`).

## Dodatkowe flagi `opengrok-indexer` spoza przeglądu w `SKILL.md`

| Flaga | Działanie |
|---|---|
| `-e, --economical` | Nie generuje/zapisuje plików xref HTML z góry — generuje je na żądanie (oszczędność miejsca na dysku kosztem odrobiny opóźnienia przy pierwszym wyświetleniu strony). |
| `-I, --include <wzorzec>` / `-i, --ignore <wzorzec>` | Dodatkowe wzorce włączania/wykluczania plików z indeksowania. |
| `-m, --memory <liczba>` | Limit pamięci JVM indeksera (analogicznie do `GHIDRA_HEADLESS_MAXMEM` w skillu `ghidra-headless`). |
| `-N, --symlink <ścieżka>` | Zezwala na podążanie za dowiązaniem symbolicznym o wskazanej ścieżce docelowej (domyślnie indekser ich nie śledzi, dla bezpieczeństwa). |
| `-Q, --quickScan on\|off` | Szybkie skanowanie kontekstu (pierwsze 1024 KB pliku) w aplikacji webowej — dotyczy zachowania wyszukiwarki, nie samego indeksowania. |
| `--reduceSegmentCount` | Scala segmenty indeksu Lucene do jednego — nieco wolniejsze indeksowanie, potencjalnie szybsze wyszukiwanie później. |
| `--checkIndex [wersja\|dokumenty\|definicje]` | Sprawdza spójność istniejącego indeksu (wymaga `-R` ze wskazaniem zapisanej konfiguracji) — dobra bramka jakości przed oddaniem indeksu klientowi. |
| `-h ctags` | Wypisuje polecenie ctags faktycznie używane przez indekser (diagnostyka, gdy definicje/odwołania nie pojawiają się w wynikach). |
| `-h config` | Przykłady `configuration.xml` — dokumentacja formatu pliku konfiguracyjnego. |

## Zmienne używane w `scripts/tomcat-demo.sh` — szybki przegląd

`CATALINA_HOME` (instalacja Tomcat, tylko do odczytu) / `CATALINA_BASE` (nasza, zapisywalna
instancja) / `CATALINA_PID` (plik z PID do `stop -force`) / `JAVA_HOME` (JDK 21 dedykowane). Po
zakończeniu demonstracji cały `CATALINA_BASE` można bezpiecznie usunąć (`rm -rf`) — nic poza nim
nie zostaje zmienione.
