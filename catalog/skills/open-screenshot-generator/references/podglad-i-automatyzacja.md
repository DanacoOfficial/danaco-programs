---
skill: open-screenshot-generator
danaco-id: danaco-id-0943
program: open-screenshot-generator
plik: references/podglad-i-automatyzacja.md
temat: "Podgląd interfejsu edytora w Chrome bez okna oraz realne granice automatyzacji eksportu zrzutów bez człowieka"
---

# Podgląd interfejsu i granice automatyzacji

## Kiedy czytać ten plik

Czytaj ten plik, gdy trzeba udowodnić, że interfejs `open-screenshot-generator` się renderuje, gdy
człowiek prosi o „zrzut tego, jak wygląda edytor”, albo gdy zlecenie sugeruje, że agent ma sam
wyeksportować gotowe zrzuty do sklepu. W drugim przypadku przeczytaj sekcję o granicach, zanim
cokolwiek obiecasz.

## Podgląd interfejsu w Chrome bez okna

Podgląd to zwykły zrzut strony edytora, wykonany przez Chrome bez okna. Nie jest to zrzut z pracy
człowieka ani gotowa kompozycja. Służy do jednego: pokazać, że serwer podaje stronę, a przeglądarka
potrafi ją wyrenderować.

Skrypt `$SKILL_DIR/scripts/podglad-interfejsu.sh <port> <plik.png> [szerokość] [wysokość]` wywołuje:

```
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu \
  --screenshot=<plik.png> --window-size=<szerokość>,<wysokość> http://127.0.0.1:<port>/
```

Znaczenie elementów:

| Element | Po co |
|---|---|
| `env -u DISPLAY` | usuwa zmienną ekranu; współdzielony ekran wirtualny serwera bywa zawieszony przez inne zadania, a bez zmiennej Chrome pracuje bez okna niezależnie od jego stanu |
| `--headless=new` | tryb bez okna |
| `--no-sandbox` | standard w piaskownicy bez uprawnień administratora |
| `--disable-gpu` | nie szukaj karty graficznej, której w trybie bez okna nie ma |
| `--screenshot=<plik>` | zapisz zrzut strony do pliku PNG |
| `--window-size=<s>,<w>` | rozmiar okna, a więc rozmiar zrzutu w pikselach |

Wynik praktycznie sprawdzony na serwerze (1 października 2026): zrzut 1280×800 zapisany jako PNG
o rozmiarze około 135 kB, czyli niepusty plik z wyrenderowaną stroną.

Przepis, który to sprawdza i potwierdza wymiary:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT" >/dev/null 2>&1' EXIT
bash "$SKILL_DIR/scripts/podglad-interfejsu.sh" "$SERWER_PORT" podglad.png 1280 800
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: 1280x800
```

### Ostrzeżenia na wyjściu błędów

Chrome bez okna w środowisku bez pełnego pulpitu wypisuje na wyjście błędów ostrzeżenia DBus
(usługi `UPower` i `NetworkManager` jako nieznane). To szum, nie błąd. Skrypt kieruje wyjście
Chrome do `/dev/null`, a o sukcesie decyduje wyłącznie to, czy plik PNG istnieje i nie jest pusty
(`test -s`). Nie uznawaj zrzutu za udany po braku ostrzeżeń ani za nieudany po ich obecności.

### Dobór rozmiaru okna

Rozmiar okna decyduje o układzie strony, bo interfejs jest responsywny jak zwykła strona.
Praktyczne wybory:

- 1280×800: typowy układ komputerowy, rozmiar użyty w sprawdzeniu na serwerze;
- 1024×768: węższe okno laptopa, przydatne, gdy człowiek zgłasza, że „coś się nie mieści”;
- większe okna, np. 1920×1080: gdy potrzebny podgląd całego układu panelu edytora bez przewijania.

Rozmiar zrzutu podglądu nie ma nic wspólnego z rozmiarem zrzutów sklepowych, które człowiek
eksportuje z edytora. Nie mieszaj tych dwóch pojęć w raporcie: podgląd dokumentuje interfejs
narzędzia, a eksport to produkt pracy grafika.

### Kiedy podgląd jest wart wykonania

- zlecenie brzmi „sprawdź, czy edytor działa”, a kod 200 to za mało, bo chodzi o to, że strona się
  poprawnie wyświetla;
- człowiek przesłał zrzut błędu z własnej przeglądarki i trzeba porównać, jak wygląda czysta strona
  na serwerze;
- w raporcie potrzebny jest załącznik pokazujący stan narzędzia po aktualizacji.

Gdy zlecenie dotyczy tylko dostępności, wystarczy kod 200 i tytuł strony; Chrome uruchamia się
kilka sekund i nie trzeba go angażować bez powodu.

## Granice automatyzacji eksportu

`open-screenshot-generator` to aplikacja do ręcznej kompozycji: człowiek dodaje zrzuty, wybiera
ramkę urządzenia, wpisuje napisy i tłumaczenia, a potem eksportuje wynik z poziomu interfejsu.
Rejestr mówi to wprost: agent nie wyeksportuje zrzutów bez sterowania interfejsem.

Co agent robi sam, bez ryzyka niedotrzymania obietnicy:

1. uruchamia serwer i potwierdza kod 200 oraz tytuł strony;
2. robi podgląd interfejsu w Chrome bez okna;
3. zatrzymuje serwer albo zostawia go człowiekowi z podanym adresem;
4. przygotowuje człowiekowi materiały wejściowe, o ile jest z czego je wykonać (patrz
   `references/praca-z-czlowiekiem.md`).

Czego agent nie powinien obiecywać:

- gotowych plików PNG lub MP4 po samym uruchomieniu polecenia;
- tłumaczeń „wygenerowanych przez edytor”: tłumaczenia wpisuje człowiek w interfejsie;
- powtarzalności eksportu między sesjami, bo stan projektu trzyma przeglądarka człowieka.

### Czy da się to zrobić skryptem

Technicznie tak: przeglądarkę można sterować programem (`playwright`), który otworzy stronę, wypełni
pola, kliknie przycisk eksportu i przechwyci pobrany plik. To wymaga jednak znajomości struktury
strony edytora w tej wersji (0.1.33): selektorów pól, kolejności kroków, miejsca przycisku
eksportu. Paczka nie podaje tych danych, a nie wolno ich zgadywać. Dlatego sterowanie edytorem
skryptem jest ścieżką możliwą, ale nieopisaną, i wymaga osobnego rozpoznania strony.

Ogólny szkielet otwarcia strony i zrobienia jej zrzutu w `playwright` wygląda tak:

```bash przepis-bez-uruchomienia
# powód: selektory elementów edytora nie są znane ze źródeł, a moduł playwright dla Pythona nie jest potwierdzony
python3 - <<'KONIEC'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    przegladarka = p.chromium.launch()
    strona = przegladarka.new_page(viewport={"width": 1280, "height": 800})
    strona.goto("http://127.0.0.1:9002/")
    strona.screenshot(path="edytor.png")
    przegladarka.close()
KONIEC
```

Zanim napiszesz pierwszy selektor, pobierz treść strony (`strona.content()` albo
`curl http://127.0.0.1:<port>/`) i przeczytaj ją, a nie zgaduj nazw elementów. Sprawdź też, czy
polecenie `playwright` ma w katalogu własny skill i jakie wymagania zgłasza, zanim oprzesz na nim
przepis.

### Kiedy zamiast tego użyć innego programu

| Potrzeba | Program | Dlaczego |
|---|---|---|
| zrzuty kadrów z rzeczywistej sesji lub stron HTML bez człowieka | `playwright` ze stroną HTML | sterowanie przeglądarką skryptem, pełna automatyzacja |
| animowane kadry i materiały wideo ze strony HTML | `hyperframes` | rejestr wskazuje go jako zamiennik dla automatycznych kadrów |
| zwykły zrzut jednej strony WWW do pliku | `shot-scraper` | prostsze niż pełna kompozycja w edytorze |
| zrzut z urządzenia Android | `adb` | źródło zrzutów, które człowiek wstawi do edytora |

W każdym z tych przypadków przed pierwszym użyciem programu w sesji przeczytaj jego opis w
katalogu: wywołanie, ograniczenia i pułapki podaje jego własny skill, nie ta paczka.

## Zrzut ekranu a eksport: ściąga

| Pojęcie | Kto robi | Czym | Wynik |
|---|---|---|---|
| podgląd interfejsu | agent | `$SKILL_DIR/scripts/podglad-interfejsu.sh` | PNG strony edytora, dowód renderowania |
| kod 200 i tytuł | agent | `curl` | potwierdzenie, że serwer żyje |
| zrzut sklepowy w ramce | człowiek | interfejs edytora | PNG po eksporcie |
| film ze zrzutów | człowiek | interfejs edytora | MP4 po eksporcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `open-screenshot-generator` · danaco-id-0943 · plik `references/podglad-i-automatyzacja.md`
