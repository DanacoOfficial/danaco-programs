# listmonk — API kampanii, import subskrybentów, wdrożenie produkcyjne

## Architektura danych — listy, subskrybenci, kampanie

Model danych `listmonk` (potwierdzony pośrednio przez sam fakt istnienia schematu po `--install`,
SKILL.md przepis 4.4) opiera się na trzech powiązanych bytach:

- **Listy** (`lists`) — grupy tematyczne/segmenty subskrybentów (np. "Newsletter produktowy",
  "Klienci VIP"), z typem `public`/`private` (publiczna lista ma widoczny formularz zapisu).
- **Subskrybenci** (`subscribers`) — adresy e-mail z przypisaniem do jednej lub wielu list, ze
  statusem subskrypcji per lista (`unconfirmed`/`confirmed`/`unsubscribed` — istotne przy
  wymogach RODO/zgód marketingowych klienta europejskiego).
- **Kampanie** (`campaigns`) — pojedyncza wysyłka do wybranych list, z szablonem, tematem,
  harmonogramem, statystykami po wysyłce.

Ta struktura (listy jako segmenty, subskrybenci jako centralny rejestr z przypisaniami) jest
typowa dla platform newsletterowych — zespół klienta znający Mailchimp/Brevo rozpozna analogiczne
pojęcia bez dodatkowego szkolenia.

## Import subskrybentów — typowy pierwszy krok wdrożenia u klienta

Panel `listmonk` (dostępny po zalogowaniu, poza zakresem bezpośrednio testowanym w SKILL.md, gdzie
sesja logowania nie została nawiązana) wspiera import z pliku CSV z mapowaniem kolumn na pola
(e-mail, imię, atrybuty niestandardowe w formacie JSON) i przypisaniem do wybranej listy/list od
razu przy imporcie. Dla klienta migrującego z innej platformy (eksport CSV z Mailchimp i podobnych)
to zwykle pierwszy, praktyczny krok po zakończeniu instalacji z SKILL.md.

## API transakcyjne — wysyłka z kodu aplikacji klienta

Poza kampaniami masowymi z panelu, `listmonk` udostępnia REST API do wysyłki POJEDYNCZYCH wiadomości
transakcyjnych (potwierdzenie zamówienia, reset hasła) z kodu aplikacji klienta — wymaga
wygenerowania klucza API w panelu (Ustawienia → Użytkownicy i uprawnienia → Klucze API) i wywołania
`POST /api/tx` z ciałem JSON wskazującym szablon transakcyjny i adresata. Nie testowane bezpośrednio
w tej sesji (wymaga sesji zalogowanego panelu do wygenerowania klucza, poza zakresem szybkiego testu
CLI) — udokumentowane jako realna, ważna funkcja odróżniająca `listmonk` od prostych narzędzi
"tylko do newslettera": jedna instalacja obsługuje ZARÓWNO kampanie marketingowe, JAK I e-maile
transakcyjne aplikacji.

## Wdrożenie produkcyjne — różnice względem sesji testowej

| Element | W tej sesji testowej | Na produkcji u klienta |
|---|---|---|
| Baza PostgreSQL | Prywatny, tymczasowy klaster `initdb` | Trwały serwer PostgreSQL projektu (patrz `administracja-baz-danych`) |
| Uruchomienie procesu | `nohup ... &` ręcznie | Jednostka systemd projektu (restart automatyczny przy awarii/restarcie serwera) |
| Dostęp HTTP | Bezpośrednio na porcie testowym | Za `caddy` z HTTPS |
| SMTP | Nieskonfigurowany (sama instalacja, bez testu wysyłki) | Prawdziwy dostawca SMTP klienta skonfigurowany w panelu |
| Hasło administratora | Przekazane inline w zmiennej środowiskowej testu | Z menedżera sekretów projektu klienta |
| `--idempotent` zamiast `--install` | Nie testowane osobno (SKILL.md przepis 4.10 tylko z `--help`) | Zalecane w skrypcie wdrożeniowym uruchamianym przy KAŻDYM deployu, bezpieczne nawet gdy baza już istnieje |

## Kopia zapasowa — co faktycznie trzeba zabezpieczyć

Ponieważ CAŁY stan `listmonk` żyje w PostgreSQL (SKILL.md przepis 4.8, potwierdzona persystencja
przez restart procesu), kopia zapasowa instancji dla klienta to w praktyce kopia zapasowa SAMEJ
BAZY DANYCH (`pg_dump`/`dbmate dump`, paczka `administracja-baz-danych`) — sam katalog projektu z
binarką i `config.toml` jest odtwarzalny trywialnie (ten sam plik konfiguracyjny, ta sama wersja
binarki pobrana ponownie), nie wymaga osobnej strategii kopii zapasowej ponad zwykłą kontrolę wersji
konfiguracji w repozytorium projektu (bez sekretów, oczywiście — sekcja 5 głównego pliku). Warto
mimo to trzymać harmonogram regularnych zrzutów bazy (dzienny/godzinowy, zależnie od tempa
napływu nowych subskrybentów i kampanii u konkretnego klienta), tak jak przy każdej innej bazie
produkcyjnej niosącej realne, niezastępowalne dane biznesowe.
