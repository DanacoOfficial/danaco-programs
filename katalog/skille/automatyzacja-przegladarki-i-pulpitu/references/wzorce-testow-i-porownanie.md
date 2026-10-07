# automatyzacja-przegladarki-i-pulpitu — wzorce testów, porównanie narzędzi

## Selenium + `geckodriver` — wzorzec pełnego testu end-to-end

Poza pojedynczym odczytem tytułu/elementu (SKILL.md przepis 4.5), typowy, pełny scenariusz testowy
klienta wygląda tak:

```python
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

opts = Options()
opts.add_argument("--headless")
driver = webdriver.Firefox(options=opts)
try:
    driver.get("http://127.0.0.1:PORT/formularz.html")
    pole = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.NAME, "email")))
    pole.send_keys("test@example.com")
    driver.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(driver, 10).until(EC.url_contains("potwierdzenie"))
    assert "Dziękujemy" in driver.page_source
finally:
    driver.quit()
```

`WebDriverWait`/`expected_conditions` (nie testowane osobno w tej krótkiej sesji, ale standardowy,
udokumentowany wzorzec Selenium) zamiast `time.sleep()` na sztywno — czeka DOKŁADNIE tyle, ile
potrzeba na pojawienie się elementu/zmianę URL, nie z góry ustaloną, zawsze-taką-samą liczbę sekund
— istotne przy stronach klienta o zmiennym czasie ładowania (zależnym od obciążenia serwera,
rozmiaru danych).

## `single-file` — kiedy Chromium, kiedy Firefox jako silnik

Domyślny silnik `chromium` (SKILL.md przepis 4.9b) jest właściwym wyborem w niemal każdym
przypadku — pełne wsparcie wszystkich opcji narzędzia. Silnik `firefox` (przez WebDriver BiDi) ma
udokumentowane ograniczenia (brak profilu przeglądarki, `navigator.webdriver` zawsze `true` —
wykrywalne przez stronę jako zautomatyzowana sesja) — wybierz go tylko gdy zadanie SPECYFICZNIE
wymaga zachowania Firefoksa (np. strona renderuje się różnie między silnikami i klient chce
zapisu WŁAŚNIE z perspektywy Firefoksa), nie jako domyślną alternatywę bez powodu.

## Porównanie: `single-file` kontra zwykłe "Zapisz stronę jako" przeglądarki

| Cecha | `single-file` (ten skill) | "Zapisz jako" przeglądarki (ręcznie) |
|---|---|---|
| Liczba plików wynikowych | Jeden plik HTML ze wszystkim inline | Plik HTML + osobny katalog z zasobami |
| Automatyzacja | Pełna, z wiersza poleceń (SKILL.md przepisy 4.6/4.9b/4.10) | Wymaga interakcji człowieka w GUI przeglądarki |
| Wierność wyglądu | Wysoka — pełny silnik Chromium/Firefox renderuje przed zapisem | Zależna od przeglądarki, czasem gorsza dla stron dynamicznych (JS) |
| Kontrola nad momentem zapisu | `--browser-wait-until` (przepis 4.10) — precyzyjna kontrola momentu przechwycenia | Zapis "tego, co aktualnie widać", mniej kontroli nad stanem dynamicznym |

Przewaga `single-file` dla zadań agenta jest oczywista: PEŁNA automatyzacja bez interakcji człowieka
z GUI, jeden przenośny plik zamiast katalogu z dziesiątkami zasobów do przekazania klientowi.

## `browser-use` — model REPL/demona a typowe skrypty jednorazowe

Architektura `browser-use` (SKILL.md przepis 4.8) — demon długożyjący + kod Python przez `stdin` —
różni się fundamentalnie od reszty tej paczki (procesy jednorazowe z argumentami wiersza poleceń).
Konsekwencja praktyczna: pierwsze wywołanie `browser-use` w danej sesji zadania uruchamia demona
(narzut czasowy), KOLEJNE wywołania w tej samej sesji korzystają z JUŻ działającego demona i
połączonej przeglądarki (szybsze) — dla skryptu wykonującego WIELE kolejnych akcji na tej samej
stronie, ten model jest wydajniejszy niż uruchamianie nowego procesu Selenium/`geckodriver` przy
każdej pojedynczej akcji (SKILL.md przepis 4.5, gdzie `webdriver.Firefox()` startuje pełną, nową
sesję przeglądarki za każdym wywołaniem skryptu).

## Kiedy `vncdo`/`vncdotool`, a kiedy Selenium/`geckodriver`

`vncdo`/`vncdotool` (SKILL.md przepisy 4.1/4.2/4.11) operują na poziomie PIKSELI/współrzędnych
ekranu (jak człowiek patrzący na zdalny pulpit) — nie "wiedzą" nic o strukturze DOM strony w
przeglądarce. Selenium/`geckodriver` (przepisy 4.3–4.5) operują na poziomie STRUKTURY strony
(znajdź element po nazwie/klasie/tekście, niezależnie od jego pozycji na ekranie). Dla automatyzacji
WYŁĄCZNIE przeglądarki, Selenium jest niemal zawsze lepszym wyborem (odporniejsze na zmianę
rozdzielczości/układu strony) — `vncdo`/VNC ma sens, gdy cel automatyzacji to CAŁY pulpit/aplikacja
spoza przeglądarki (np. natywna aplikacja desktopowa bez API automatyzacji), gdzie sterowanie po
współrzędnych ekranu jest jedyną dostępną opcją.

## Sprzątanie procesów — wzorzec wspólny dla całej paczki

Każde z pięciu narzędzi tej paczki (poza jednorazowym `single-file`) może zostawić żywy proces w
tle, jeśli skrypt zadania zakończy się przedwcześnie (błąd, przekroczony czas): `geckodriver`
nasłuchujący na porcie, sesja Firefoksa uruchomiona przez Selenium, demon `browser-use`. Solidny
wzorzec sprzątania w skrypcie agenta:

```bash
trap 'kill $(jobs -p) 2>/dev/null' EXIT
geckodriver --port 15902 &
# reszta zadania
```

`trap ... EXIT` gwarantuje próbę zamknięcia WSZYSTKICH procesów w tle uruchomionych przez bieżący
skrypt powłoki, NIEZALEŻNIE od tego, czy skrypt zakończy się poprawnie, błędem, czy przez sygnał
przerwania — bezpieczniejsze niż pojedyncze, ręczne `kill $PID` na samym końcu skryptu, które nigdy
się nie wykona, jeśli wcześniejszy krok zawiedzie i przerwie wykonanie skryptu przed dotarciem do
tej linii.

Ta sama zasada dotyczy zresztą każdego innego skryptu tej dokumentacji uruchamiającego proces
serwerowy w tle na współdzielonym serwerze, nie tylko narzędzi z tej konkretnej paczki — nawyk
warty przeniesienia do każdego kolejnego skryptu testowego pisanego dla innych skilli.

Koszt wdrożenia tego nawyku jest minimalny (jedna linia na początku skryptu), a oszczędza realne
sprzątanie po sobie na serwerze współdzielonym przez dziesięciu równoległych autorów.
Warto go po prostu zawsze stosować.
