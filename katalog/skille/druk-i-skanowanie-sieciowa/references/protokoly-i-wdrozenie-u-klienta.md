# druk-i-skanowanie-sieciowa — protokoły w szczegółach, checklisty wdrożeniowe

## eSCL (AirScan) kontra WSD — dwa konkurujące standardy skanowania sieciowego

| Cecha | eSCL (AirScan, Apple) | WSD (WS-Discovery, Microsoft) |
|---|---|---|
| Pochodzenie | Apple (AirPrint/AirScan) | Microsoft (Windows) |
| Transport | HTTP/HTTPS (prosty, czytelny) | SOAP/XML nad HTTP (bardziej złożony) |
| Discovery | mDNS/Bonjour | WS-Discovery (multicast UDP) |
| Wsparcie w SANE | backend `airscan` | backend `escl`/`wsd` (zależnie od wersji) |
| Typowe urządzenia | nowoczesne drukarki biurowe (ostatnia dekada) | starsze/korporacyjne środowiska Windows |

`airscan-discover` (SKILL.md przepis 4.1) wyszukuje URZĄDZENIA eSCL konkretnie; `scanimage -L`
(przepis 4.2) przeszukuje WSZYSTKIE skonfigurowane backendy SANE naraz (w tym USB, eSCL, WSD,
zależnie od tego, co jest włączone w konfiguracji SANE tego systemu) — szerszy, ale wolniejszy
mechanizm wykrywania. Dla nowoczesnej drukarki biurowej klienta (ostatnie ~10 lat) `airscan`/eSCL
jest zwykle pierwszym, najprostszym mechanizmem do wypróbowania.

## Pełna struktura pliku `.test` dla ipptool — więcej operacji

Poza `Get-Printer-Attributes` (SKILL.md przepis 4.3), typowe operacje IPP warte przetestowania na
realnym urządzeniu klienta:

```
{
    NAME "Wyslij dokument do druku"
    OPERATION Print-Job
    GROUP operation-attributes-tag
    ATTR charset attributes-charset utf-8
    ATTR naturalLanguage attributes-natural-language en
    ATTR uri printer-uri $uri
    ATTR name requesting-user-name $user
    ATTR mimeMediaType document-format application/pdf
    FILE dokument-testowy.pdf
    STATUS successful-ok
}

{
    NAME "Sprawdz stan zadania druku"
    OPERATION Get-Job-Attributes
    GROUP operation-attributes-tag
    ATTR charset attributes-charset utf-8
    ATTR naturalLanguage attributes-natural-language en
    ATTR uri job-uri $uri
    STATUS successful-ok
}

{
    NAME "Anuluj zadanie druku"
    OPERATION Cancel-Job
    GROUP operation-attributes-tag
    ATTR charset attributes-charset utf-8
    ATTR naturalLanguage attributes-natural-language en
    ATTR uri job-uri $uri
    STATUS successful-ok
}
```
Zmienne `$uri`/`$user` są podstawiane przez `ipptool` automatycznie z kontekstu wywołania (adres z
wiersza poleceń, bieżący użytkownik systemowy) — nie trzeba ich ręcznie definiować w większości
przypadków, chyba że test wymaga wartości niestandardowej (wtedy `-d nazwa=wartość` w wierszu poleceń
`ipptool`).

## Checklist diagnostyczna przy zgłoszeniu klienta "drukarka/skaner nie działa"

Kolejność kroków diagnostycznych, od najbardziej podstawowego:
1. **Czy urządzenie w ogóle odpowiada w sieci?** `ping ADRES_IP_DRUKARKI` (poza zakresem tej paczki,
   ale pierwszy, oczywisty krok przed czymkolwiek innym).
2. **Czy protokół discovery je widzi?** `airscan-discover`/`scanimage -L` z maszyny w TEJ SAMEJ
   sieci co drukarka (nie z serwera Danaco — przypomnienie z sekcji 1: ta piaskownica nie ma dostępu
   do sieci klienta).
3. **Czy IPP odpowiada bezpośrednio?** `ipptool -tv ipp://ADRES/ipp/print test-get-attrs.test`
   (przepis 4.3/4.4 głównego pliku) — jeśli to działa, ale skanowanie/druk z aplikacji klienta nie,
   problem jest po stronie KONFIGURACJI aplikacji/sterownika, nie samego urządzenia/sieci.
4. **Czy lokalny CUPS klienta widzi drukarkę jako skonfigurowaną?** `lpstat -p` NA MASZYNIE KLIENTA
   (nie na serwerze Danaco, gdzie scheduler i tak nie działa, przepis 4.5 głównego pliku).
5. **Test wysłania rzeczywistego zadania** `lp -d NAZWA plik-testowy.pdf` na maszynie klienta z
   działającym CUPS.

## Ograniczenia SANE dla skanerów bez wsparcia sieciowego

Nie każdy skaner sieciowy wspiera eSCL/WSD — starsze urządzenia mogą wymagać zamkniętego sterownika
producenta (niedostępnego w standardowej instalacji SANE) albo działać WYŁĄCZNIE przez zamkniętą
aplikację producenta bez API sieciowego w ogóle. Przy braku wyniku w `airscan-discover`/`scanimage -L`
na realnym urządzeniu klienta (nie w tej piaskownicy bez dostępu do sieci), NIE zakładaj automatycznie
błędu konfiguracji — sprawdź najpierw specyfikację modelu pod kątem faktycznego wsparcia eSCL/WSD;
część tańszych/starszych urządzeń biurowych go po prostu nie ma.

## Bezpieczeństwo: IPP bez szyfrowania w sieci lokalnej

Klasyczny protokół IPP (port 631) działa domyślnie BEZ szyfrowania — w sieci biurowej otwartej dla
wielu urządzeń, zadania druku (w tym treść dokumentów) mogą być teoretycznie przechwycone przez
kogoś w tej samej sieci lokalnej (analogicznie do niezaszyfrowanego HTTP). Dla klienta z wysokimi
wymaganiami poufności dokumentów drukowanych (dokumenty prawne, medyczne, finansowe), sprawdź czy
drukarka/serwer CUPS wspiera IPPS (IPP przez TLS, zwykle port 631 z `ipps://` zamiast `ipp://` w
URI) i rekomenduj jego użycie zamiast czystego IPP — analogicznie do ogólnej zasady preferowania
szyfrowanych wariantów protokołów wszędzie, gdzie jest to dostępne.

## Dlaczego ta paczka nie zawiera własnego serwera CUPS

Rozważano, czy ta paczka powinna też uczyć STAWIANIA lokalnego serwera CUPS (`cupsd`) w piaskownicy
do pełniejszych testów — odrzucone świadomie: `cupsd` to usługa systemowa wymagająca zwykle
uprawnień administracyjnych do pełnej konfiguracji (zarządzanie kolejkami na poziomie systemu), co
wykracza poza model "zwykły użytkownik w piaskownicy zadania" tego środowiska, i nawet gdyby się
uruchomiło, nadal nie rozwiązywałoby fundamentalnego ograniczenia braku dostępu do sieci prywatnej z
prawdziwym urządzeniem. Skupienie tej paczki na KLIENCKICH narzędziach (`lp`, `ipptool`, `scanimage`)
łączących się z ZEWNĘTRZNYM, już istniejącym CUPS/urządzeniem klienta jest bardziej zgodne z
realnym zakresem pracy agenta niż próba emulacji całej infrastruktury drukowania lokalnie.

## Format nazw urządzeń zwracanych przez `scanimage -L`

Gdy urządzenie JEST wykryte (poza tą sesją, na realnej sieci klienta), `scanimage -L` zwraca linie w
formacie:
```
device 'airscan:e0:Nazwa Modelu Drukarki' is a eSCL Nazwa Modelu scanner
```
Pełny string w apostrofach (`airscan:e0:Nazwa Modelu Drukarki`) to DOKŁADNA wartość do podstawienia
w `scanimage -d '...'` — zawiera spacje i dwukropki, dlatego zawsze cytuj go w cudzysłowie/
apostrofach w skrypcie powłoki, nie próbuj go skracać ani parsować tylko część nazwy modelu.

## Typowe opcje skanowania warte znajomości

```bash
scanimage -d 'airscan:e0:Nazwa' --format=png --resolution=300 --mode=Color -o skan.png
scanimage -d 'airscan:e0:Nazwa' -l 0 -t 0 -x 210 -y 297 --resolution=600 -o skan-a4-600dpi.png
```
`--resolution` (DPI — 150 do szybkiego podglądu, 300 do standardowego dokumentu, 600+ do materiału
graficznego/OCR wysokiej jakości), `--mode` (`Color`/`Gray`/`Lineart`), `-l`/`-t`/`-x`/`-y` (obszar
skanowania w mm — lewy górny róg + szerokość/wysokość, np. pełne A4 to `-x 210 -y 297`). Pełna lista
opcji WSPIERANYCH przez KONKRETNE urządzenie (różni się między modelami) jest dostępna przez
`scanimage -d 'nazwa-urzadzenia' --help` — zawsze sprawdzaj ją dla konkretnego, realnego urządzenia
klienta zamiast zakładać uniwersalny zestaw flag identyczny dla każdego skanera.

## Skan bezpośrednio do PDF wielostronicowego

```bash
scanimage -d 'airscan:e0:Nazwa' --batch='strona-%d.png' --batch-count=3
img2pdf strona-*.png -o dokument.pdf
```
SANE/`scanimage` samo nie tworzy PDF wielostronicowego — typowy wzorzec to skanowanie kolejnych
stron do osobnych plików PNG (`--batch` z licznikiem `%d`) przez podajnik automatyczny drukarki
(ADF), potem złożenie w jeden PDF zewnętrznym narzędziem (`img2pdf`, dostępne w środowisku
`python (druk)` tego serwera). `--batch-count` ogranicza liczbę stron — bez niego `scanimage` czeka
w pętli na kolejne strony z ADF aż do wyczerpania podajnika albo przekroczenia limitu.
