# listmonk — porównanie z alternatywami, bezpieczeństwo instalacji

## Porównanie z platformami newsletterowymi alternatywnymi

| Platforma | Model | Kiedy wybrać zamiast `listmonk` |
|---|---|---|
| **listmonk** | Samodzielny hosting, AGPL-3.0, PostgreSQL | Klient chce pełną kontrolę nad danymi subskrybentów i akceptuje utrzymanie własnej infrastruktury |
| Mailchimp/Brevo/SendGrid | SaaS zewnętrzny, płatny per liczba kontaktów | Klient woli zero utrzymania infrastruktury, akceptuje dane subskrybentów u dostawcy zewnętrznego |
| Newsletter wbudowany w Ghost | Wbudowany w CMS, prostszy zestaw funkcji | Klient już ma/planuje blog na Ghost, newsletter to funkcja DODATKOWA, nie główny produkt |
| Mailtrain | Samodzielny hosting, podobny model do `listmonk` | Zespół klienta już zna Mailtrain z wcześniejszego projektu — migracja niepotrzebna |

Przewaga `listmonk` nad wbudowanym newsletterem Ghost (`node24-i-ghost`, skill osobny) potwierdzona
architektonicznie: `listmonk` to DEDYKOWANA platforma z pełnym zestawem funkcji kampanii
(segmentacja, szablony, statystyki szczegółowe, API transakcyjne, SKILL.md sekcja główna) —
właściwy wybór, gdy newsletter/kampanie e-mail to GŁÓWNY produkt dla klienta, nie dodatek do bloga.

## Bezpieczeństwo instalacji — punkty wymagające uwagi

- **Panel administracyjny wystawiony bezpośrednio do internetu** (bez proxy/HTTPS) ujawnia
  formularz logowania w czystym HTTP — hasło administratora (SKILL.md przepis 4.4) przesyłane bez
  szyfrowania przy każdym logowaniu. Zawsze `caddy`/HTTPS przed jakąkolwiek instancją dostępną
  spoza localhost, nigdy bezpośrednia ekspozycja portu testowego z tej sesji na adres publiczny.
- **Klucze API transakcyjne** (references/kampanie-i-wdrozenie.md) dają PEŁNY dostęp do wysyłki
  wiadomości w imieniu instancji — traktuj je jak każdy inny sekret aplikacji klienta (zmienna
  środowiskowa aplikacji wysyłającej, nigdy zapisana w kodzie źródłowym repozytorium).
- **Baza PostgreSQL z danymi subskrybentów** zawiera adresy e-mail realnych osób — pełnoprawne dane
  osobowe w rozumieniu RODO dla klienta europejskiego; kopia zapasowa bazy (references/kampanie-i-
  wdrozenie.md) wymaga tego samego poziomu ochrony co produkcyjna baza danych klienta, nie
  traktowania jako "tylko konfiguracja".
- **Status zgody subskrypcji** (`unconfirmed`/`confirmed` w modelu danych, references/kampanie-i-
  wdrozenie.md) — dla klienta europejskiego z wymogiem podwójnej zgody (double opt-in) upewnij się,
  że lista jest skonfigurowana z wymogiem potwierdzenia e-mail przed pierwszą wysyłką kampanii, nie
  tylko dodania adresu do bazy przez import/formularz.

## Zasoby systemowe instancji testowej — czego się spodziewać u klienta

Instancja testowa w tej sesji (SKILL.md, klaster PostgreSQL + proces `listmonk`) zużyła łącznie
poniżej 50 MB przestrzeni dyskowej przy pustej bazie — dla realnej instalacji klienta z tysiącami
subskrybentów i historią kampanii, rozmiar bazy rośnie proporcjonalnie do liczby subskrybentów,
kampanii i zebranych statystyk otwarć/kliknięć (każde zdarzenie śledzone to osobny rekord) — dla
dużej bazy klienta (setki tysięcy subskrybentów, lata historii kampanii) warto od początku
zaplanować politykę retencji starych statystyk zdarzeń, żeby baza nie rosła bez ograniczeń.
Monitorowanie rozmiaru bazy w czasie (np. przez `usql`/`psql` z paczki `administracja-baz-danych`,
zapytanie o rozmiar tabel `pg_total_relation_size`) to prosty, tani sposób wczesnego wykrycia
potrzeby wdrożenia takiej polityki, zanim rozmiar bazy stanie się problemem operacyjnym.
