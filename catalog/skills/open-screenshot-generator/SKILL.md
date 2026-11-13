---
name: open-screenshot-generator
description: "Edytor webowy zrzutów ekranu do App Store i Google Play (ramki urządzeń, napisy, tłumaczenia, eksport PNG i MP4), który open-screenshot-generator serwuje lokalnie na wskazanym porcie dla człowieka pracującego w przeglądarce. Sięgaj po ten skill, gdy grafik albo klient przygotowuje zrzuty do sklepu z aplikacjami lub materiały promocyjne aplikacji, gdy trzeba uruchomić i sprawdzić serwer edytora, udostępnić go człowiekowi przez tunel SSH, zrobić podgląd interfejsu w Chrome bez okna albo uczciwie ocenić, ile da się zautomatyzować bez człowieka. Nie nadaje się do automatycznych kadrów bez człowieka: wtedy hyperframes albo playwright ze stroną HTML."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0943
  program: open-screenshot-generator
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "0.1.33"
---

# open-screenshot-generator

`open-screenshot-generator` to edytor webowy do przygotowywania zrzutów ekranu aplikacji pod App Store
i Google Play: osadza zrzut w ramce urządzenia, dodaje napisy, obsługuje tłumaczenia tych napisów
i eksportuje wynik do PNG oraz MP4. Polecenie nie jest narzędziem wsadowym, które przyjmuje plik i
zwraca plik. Uruchomione z numerem portu serwuje stronę pod `http://127.0.0.1:<port>/`, a pracę
wykonuje człowiek w przeglądarce, aż do przerwania serwera przez Ctrl+C.

Ta paczka mówi agentowi, co może zrobić z takim programem samodzielnie (uruchomić serwer,
potwierdzić, że działa, zrobić podgląd interfejsu, zatrzymać serwer, przygotować człowiekowi dostęp),
a czego nie może obiecać (gotowych zrzutów bez sterowania interfejsem). Każdą z tych rzeczy opisuje
jeden plik z katalogu `references/`; rdzeń znajduje się tutaj.

## Kiedy użyć open-screenshot-generator

Sięgnij po `open-screenshot-generator`, gdy zlecenie brzmi tak:

- grafik przygotowuje zrzuty do sklepu z aplikacjami (App Store, Google Play);
- potrzebne są materiały promocyjne aplikacji klienta: zrzuty w ramkach urządzeń z napisami;
- zrzuty mają mieć warianty językowe, a napisy i tłumaczenia edytuje człowiek w interfejsie;
- człowiek chce obejrzeć albo dokończyć projekt zrzutów w przeglądarce, a agent ma mu przygotować
  działający edytor i dostęp do niego;
- trzeba sprawdzić, czy edytor jest na serwerze sprawny (status wpisu rejestru: działa,
  zweryfikowano 2026-10-01).

## Kiedy nie używać i czym zastąpić

| Sytuacja | Właściwy program |
|---|---|
| Automatyczne kadry ekranów bez człowieka | `scripts/zrzut-sklepowy.sh` tej paczki (szablon HTML w Chrome), przy animacji `hyperframes` |
| Zrzut dowolnej strony WWW do pliku | `shot-scraper` albo `playwright` |
| Zrzut ekranu z urządzenia lub emulatora Android | `adb` (patrz `references/praca-z-czlowiekiem.md`) |
| Serwowanie statycznych plików na dłużej niż jedno zadanie | `caddy` |

Zasada praktyczna: jeśli zlecenie można wykonać bez człowieka przy klawiaturze i bez klikania w
interfejsie, to `open-screenshot-generator` nie jest właściwym programem. Gotowy zrzut z ramką, napisem i
tłumaczeniem powstaje w nim dopiero po pracy w interfejsie. Nie obiecuj człowiekowi „gotowej
grafiki na wyjściu” po samym uruchomieniu polecenia.

## Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie (nakładka w `PATH`) | `/danaco-nexus/danaco-programs/bin/open-screenshot-generator` |
| strona edytora | `/danaco-nexus/danaco-programs/web/open-screenshot-generator/program/strona/index.html` |
| wersja w rejestrze | 0.1.33 |
| dział rejestru | mobilne |

Program działa wyłącznie na serwerze danaco-nexus. Na pozostałych serwerach Danaco używaj serwera MCP
`danaco-programy` i narzędzia `uruchom`. Nie zapisuj niczego w katalogu programu: `/danaco-nexus/danaco-programs` jest
szafką tylko do odczytu, a edytor niczego tam nie potrzebuje, bo projekt trzyma w przeglądarce.

Wpis rejestru zawiera próbę działania, którą wykonuje obsługa serwera, nie agent pracujący nad
zleceniem: sprawdza ona obecność pliku `index.html` strony edytora. Wynik z 2026-10-01: działa.
Praktycznie potwierdzone wywołanie: `open-screenshot-generator 20820` zwróciło kod HTTP 200 dla strony głównej, a
serwerem statycznych plików był `caddy` w trybie `file-server`.

## Wywołanie i opcje

```
open-screenshot-generator [port]
```

| Element | Zachowanie |
|---|---|
| pierwszy argument | numer portu; domyślnie 9002 |
| adres nasłuchu | tylko 127.0.0.1; z innego komputera potrzebny tunel SSH |
| zakończenie | Ctrl+C w terminalu, w którym działa serwer, albo sygnał TERM dla procesu |
| wyjście | strona edytora pod `http://127.0.0.1:<port>/`; wynik pracy powstaje w przeglądarce |

Program nie ma innych opcji udokumentowanych w rejestrze. Nie dopisuj flag z pamięci: pomoc
programu nie jest źródłem tej paczki. Szczegóły o porcie, tunelu i cyklu życia procesu:
`references/serwer-i-dostep.md`.

Wybór portu: domyślny 9002 bywa zajęty przez inne zadanie. W skryptach wybieraj port jawnie i
sprawdzaj, że jest wolny, tak jak robi to `$SKILL_DIR/scripts/uruchom-serwer.sh`. Port jest też częścią adresu
(origin) strony, a przeglądarka trzyma dane projektu osobno dla każdego adresu, więc zmiana
portu między sesjami człowieka oznacza dla niego pusty edytor (patrz Pułapki).

## Jak pracować: kolejność czynności agenta

1. Ustal, czego dotyczy zlecenie: sam podgląd i kontrola serwera, czy przekazanie edytora
   człowiekowi. Jeśli zlecenie wymaga gotowych PNG lub MP4 bez człowieka, powiedz to od razu i
   zaproponuj `hyperframes` albo `playwright` zamiast `open-screenshot-generator`.
2. Wybierz wolny port i uruchom serwer w tle (`$SKILL_DIR/scripts/uruchom-serwer.sh`). Skrypt czeka, aż
   strona odpowie, i wypisuje numer portu oraz numer procesu.
3. Potwierdź odpowiedź serwera: kod HTTP 200 i tytuł strony.
4. Jeżeli człowiek ma pracować w edytorze, przekaż mu adres i sposób połączenia (tunel SSH, jeśli
   siedzi przy innym komputerze). Serwer ma działać do końca jego pracy, nie do końca zadania
   agenta.
5. Jeżeli potrzebny jest dowód, że interfejs się renderuje, zrób podgląd w Chrome bez okna
   (`$SKILL_DIR/scripts/podglad-interfejsu.sh`).
6. Po zakończeniu pracy człowieka zatrzymaj serwer (`$SKILL_DIR/scripts/zatrzymaj-serwer.sh`) i potwierdź, że port jest
   wolny. Serwer, który człowiek jeszcze wykorzystuje, zostaw i napisz w raporcie, na jakim porcie
   działa.

## Przepisy sprawdzalne

Każdy przepis tworzy własny serwer na wolnym porcie, sprząta po sobie i nie wymaga plików
wejściowych. Skrypty z `scripts/` wywołuj przez `bash`, a nie bezpośrednio.

Serwer odpowiada kodem 200 i ma oczekiwany tytuł strony:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT" >/dev/null 2>&1' EXIT
curl -sS -o strona.html -w "%{http_code}\n" "http://127.0.0.1:$SERWER_PORT/"
grep -o '<title>[^<]*</title>' strona.html
# oczekiwane: 200
# oczekiwane: Open Screenshot Generator
```

Podgląd interfejsu w Chrome bez okna ma dokładnie zadany rozmiar:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT" >/dev/null 2>&1' EXIT
bash "$SKILL_DIR/scripts/podglad-interfejsu.sh" "$SERWER_PORT" podglad.png 1280 800
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: 1280x800
```

Podgląd w mniejszym oknie, jak na wąskim ekranie laptopa:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT" >/dev/null 2>&1' EXIT
bash "$SKILL_DIR/scripts/podglad-interfejsu.sh" "$SERWER_PORT" waski.png 1024 768
test -s waski.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Zatrzymanie serwera zwalnia port i kolejne połączenie jest odrzucane:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT"
curl -sS -m 3 -o /dev/null "http://127.0.0.1:$SERWER_PORT/" 2>/dev/null || echo polaczenie-odrzucone
# oczekiwane: port-zwolniony
# oczekiwane: polaczenie-odrzucone
```

Strona jest serwowana jako HTML:

```bash przepis
eval "$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")"
trap 'bash "$SKILL_DIR/scripts/zatrzymaj-serwer.sh" "$SERWER_PID" "$SERWER_PORT" >/dev/null 2>&1' EXIT
curl -sSI "http://127.0.0.1:$SERWER_PORT/" | grep -i '^content-type'
# oczekiwane: text/html
```

Połączenie człowieka z komputera zdalnego wymaga sesji SSH z jego strony, więc agent nie może tego
sprawdzić na serwerze:

```bash przepis-bez-uruchomienia
# powód: tunel SSH otwiera człowiek z własnego komputera, na serwerze nie ma co sprawdzić
ssh -N -L 9002:127.0.0.1:9002 danaco-official@danaco-nexus
# w przeglądarce człowieka: http://127.0.0.1:9002/
```

Sterowanie edytorem skryptem wymaga znajomości struktury strony tej wersji programu, której paczka
nie podaje:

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

Więcej o podglądzie, rozmiarach okna i granicach automatyzacji: `references/podglad-i-automatyzacja.md`.

## Zrzuty sklepowe bez człowieka (przepis dla agenta)

Gdy zlecenie wymaga gotowych plików PNG bez pracy w edytorze, nie uruchamiaj edytora. Złóż kadr
z szablonu HTML i wyrenderuj go w Chrome bez okna w dokładnym rozmiarze sklepu:
`$SKILL_DIR/scripts/zrzut-sklepowy.sh <zrzut.png> "<napis>" <wynik.png> [SZERxWYS] [tło] [kolor napisu]`.
Skrypt osadza zrzut aplikacji w ramce telefonu pod napisem, a szablon ma polskie znaki i krój Inter.

| Sklep i urządzenie | Rozmiar (pion) |
|---|---|
| Google Play, telefon | 1080x1920 (proporcje 9:16, boki 320–3840 px) |
| App Store, iPhone 6,9″ i 6,7″ | 1290x2796 |
| App Store, iPhone 6,5″ | 1242x2688 |
| App Store, iPad 13″ | 2064x2752 |

Wymagania sklepów zmieniają się co roku — przed wysyłką porównaj rozmiary z App Store Connect
i Konsolą Google Play. Zrzut aplikacji do środka kadru zrób z emulatora (`adb exec-out screencap -p`),
z wersji web aplikacji (`chrome --screenshot`) albo dostarcza go klient.

```bash przepis
magick -size 1080x2340 xc:'#f2b632' ekran.png
bash "$SKILL_DIR/scripts/zrzut-sklepowy.sh" ekran.png 'Zamów kawę w 10 sekund' play.png 1080x1920 >/dev/null
bash "$SKILL_DIR/scripts/zrzut-sklepowy.sh" ekran.png 'Zamów kawę w 10 sekund' iphone.png 1290x2796 >/dev/null
magick identify -format '%wx%h\n' play.png iphone.png
magick play.png -format '%[pixel:p{20,20}]\n' info:
# oczekiwane: 1080x1920
# oczekiwane: 1290x2796
# oczekiwane: srgb(18,17,42)
```

Kontrola przed oddaniem: obejrzyj każdy kadr (napis nie może zachodzić na ramkę, długie napisy
skróć do dwóch wierszy), sprawdź rozmiar `magick identify` i zachowaj ten sam układ we wszystkich
językach. Wariant językowy to osobne wywołanie z przetłumaczonym napisem.

## Najczęstsze pułapki

- Edytor to aplikacja dla człowieka. Agent nie wyeksportuje zrzutów bez sterowania interfejsem, a
  serwer nasłuchuje do przerwania. Samo uruchomienie `open-screenshot-generator` niczego nie tworzy poza
  stroną pod adresem lokalnym.
- Port podaje się pierwszym argumentem; domyślnie 9002; nasłuch wyłącznie na 127.0.0.1. Człowiek
  spoza serwera potrzebuje tunelu SSH.
- Projekt i tłumaczenia zapisują się w `localStorage` przeglądarki człowieka. Po wyczyszczeniu
  danych przeglądarki praca przepada. Dane są też przypisane do adresu strony: inny port, inna
  nazwa hosta (`localhost` zamiast `127.0.0.1`) albo inny lokalny port tunelu to inny, pusty
  edytor.
- Chrome uruchamiaj z `env -u DISPLAY` i z `--no-sandbox`. Współdzielony ekran wirtualny bywa
  zawieszony przez inne zadania; bez zmiennej DISPLAY Chrome pracuje w trybie bez okna.
- Ostrzeżenia DBus na wyjściu błędów Chrome bez okna (UPower, NetworkManager) są nieszkodliwe. O
  sukcesie świadczy niepusty plik PNG, nie brak ostrzeżeń.
- Serwer uruchomiony w tle trzeba zatrzymać. Pozostawiony proces zajmuje port i przy następnym
  zadaniu zablokuje domyślny port 9002. Po zatrzymaniu sprawdź próbą połączenia, że port jest wolny.
- Nie diagnozuj i nie przerabiaj programu: wpis rejestru ma status „działa”.

## Weryfikacja wyniku

| Co sprawdzasz | Jak |
|---|---|
| serwer żyje | `curl -sS -o /dev/null -w "%{http_code}" http://127.0.0.1:<port>/` zwraca 200 |
| to właściwa strona | tytuł zawiera „Open Screenshot Generator” (`grep -o '<title>[^<]*</title>'`) |
| interfejs się renderuje | niepusty plik PNG z podglądu Chrome, wymiary zgodne z `--window-size` |
| port po zadaniu jest wolny | `curl` po zatrzymaniu kończy się odrzuceniem połączenia (kod 7) |
| człowiek ma dostęp | adres i sposób połączenia podane w raporcie, serwer nadal działa |

Nie raportuj „zrzuty gotowe”, dopóki człowiek nie wyeksportował ich z interfejsu: agent potwierdza
dostępność edytora, nie jakość kompozycji.

## Pliki paczki

- `references/serwer-i-dostep.md` — sięgnij, gdy trzeba wybrać port, otworzyć dostęp człowiekowi z innego komputera przez tunel SSH, zatrzymać serwer albo zdiagnozować zajęty port.
- `references/podglad-i-automatyzacja.md` — sięgnij, gdy potrzebny jest podgląd interfejsu w Chrome bez okna albo trzeba ocenić, co da się zautomatyzować bez człowieka i czym to zastąpić.
- `references/praca-z-czlowiekiem.md` — sięgnij, gdy przygotowujesz materiały wejściowe dla grafika, przekazujesz mu edytor, planujesz ochronę danych w przeglądarce albo wybierasz program pokrewny.
- `scripts/uruchom-serwer.sh` — sięgnij, gdy trzeba uruchomić serwer edytora w tle na wolnym porcie i poznać numer portu oraz procesu.
- `scripts/zatrzymaj-serwer.sh` — sięgnij, gdy trzeba zatrzymać uruchomiony serwer i potwierdzić zwolnienie portu.
- `scripts/zrzut-sklepowy.sh` — sięgnij, gdy agent ma sam przygotować zrzuty do sklepu w wymaganym rozmiarze, bez edytora i bez człowieka.
- `scripts/podglad-interfejsu.sh` — sięgnij, gdy trzeba zrobić zrzut interfejsu edytora w Chrome bez okna o zadanych wymiarach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `open-screenshot-generator` · danaco-id-0943 · plik `SKILL.md`
