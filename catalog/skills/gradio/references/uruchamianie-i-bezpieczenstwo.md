---
skill: gradio
danaco-id: danaco-id-0036
program: gradio
plik: references/uruchamianie-i-bezpieczenstwo.md
temat: "Uruchamianie aplikacji Gradio na serwerze: adres nasłuchu, telemetria, tryb przeładowania, porty, zatrzymanie, środowisko"
---

# Uruchamianie i bezpieczeństwo aplikacji Gradio

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy uruchamiasz aplikację Gradio na danaco-nexus: ustalasz adres i port,
wyłączasz telemetrię, wybierasz między `gradio app.py` a skryptem z `launch()`, zatrzymujesz
proces albo masz wątpliwość, czy aplikację wolno udostępnić poza serwer.

## Spis treści

1. Adres nasłuchu i udostępnianie
2. Telemetria
3. Dwa sposoby startu
4. Zmienne środowiskowe
5. Środowisko Pythona
6. Porty, gotowość i zatrzymanie
7. Czego Gradio nie zastępuje

## 1. Adres nasłuchu i udostępnianie

- Domyślnie aplikacja nasłuchuje na `127.0.0.1:7860`. Nie zmieniaj adresu na `0.0.0.0`:
  aplikacja bez uwierzytelniania udostępniona w sieci pozwala każdemu wywoływać funkcję.
- W `launch()` podawaj jawnie `server_name="127.0.0.1"`, `share=False`, `inbrowser=False`.
  `share=True` tworzy publiczny adres tunelu i wychodzi poza serwer; nie używaj go.
- Aplikację uruchamiaj na czas pracy i zatrzymaj po niej. Demo dla klienta wystawia się przez
  serwer WWW (`caddy`) z uwierzytelnianiem, a nie przez zmianę adresu nasłuchu.

## 2. Telemetria

Gradio domyślnie wysyła anonimowe statystyki użycia. Wyłącz je zmienną
`GRADIO_ANALYTICS_ENABLED=False` w każdym uruchomieniu. Dodatkowo `env -u DISPLAY`
usuwa zmienną ekranu, żeby nic nie próbowało otwierać okna.

## 3. Dwa sposoby startu

| Sposób | Polecenie | Kiedy |
|---|---|---|
| skrypt z `launch()` | `python demo-gradio.py --port 14120` interpretera środowiska `rembg` | testy automatyczne i praca w tle; port i opcje ustawione w kodzie |
| polecenie `gradio` | `gradio app.py` | rozwój: przeładowanie aplikacji po każdej zmianie pliku |

Polecenie `gradio app.py` szuka w pliku obiektu o nazwie `demo` (`gr.Interface` albo
`gr.Blocks`) i uruchamia go na `127.0.0.1:7860` z automatycznym przeładowaniem po zmianie kodu.
Wywołanie `demo.launch()` wewnątrz `if __name__ == "__main__":` nie jest w tym trybie potrzebne.

Port innego niż domyślny ustawisz zmienną `GRADIO_SERVER_PORT`.

## 4. Zmienne środowiskowe

| Zmienna | Skutek |
|---|---|
| `GRADIO_ANALYTICS_ENABLED=False` | wyłącza wysyłanie anonimowych statystyk |
| `GRADIO_SERVER_PORT` | port nasłuchu, gdy `launch()` nie ustawia go jawnie |
| `GRADIO_SERVER_NAME` | adres nasłuchu; zostaw `127.0.0.1` |

Katalog domowy konta jest zamknięty do zapisu. Pliki tymczasowe Gradio trafiają do katalogu
tymczasowego procesu, więc uruchamiaj aplikacje z ustawionym `TMPDIR` (na serwerze jest
ustawiony domyślnie) i nie zapisuj wyników w `~`.

## 5. Środowisko Pythona

Polecenie `gradio` jest interpreterem środowiska `rembg` (gradio razem z rembg):

| Rzecz | Wartość |
|---|---|
| Interpreter | `/danaco-nexus/danaco-programs/images/rembg/srodowisko/bin/python` |
| gradio | 6.15.1 |
| FastAPI | 0.128 |
| Klient | `gradio_client` |

Inne biblioteki Pythona trzeba mieć w tym samym środowisku. Importy z innego środowiska
serwera nie zadziałają. Gdy aplikacja potrzebuje własnych pakietów, utwórz osobne środowisko
w katalogu projektu i zainstaluj w nim `gradio` razem z potrzebnymi bibliotekami, zamiast
dopisywać pakiety do środowiska współdzielonego.

## 6. Porty, gotowość i zatrzymanie

1. Wybierz port jawnie (zakres 14100–14199 jest używany w próbach; sprawdź, że wolny).
2. Uruchom aplikację w tle i zapisz PID: `... & P=$!`.
3. Czekaj na gotowość pętlą, nie stałym `sleep`: `bash $SKILL_DIR/scripts/czekaj-na-port.sh PORT`.
   Typowy czas do gotowości demo to około 3 sekundy.
4. Po pracy: `kill $P; wait $P 2>/dev/null`, potem `ss -ltn | grep -c ":PORT "` powinno dać 0.
5. Zatrzymanie po PID, nigdy `pkill -f` z fragmentem wiersza poleceń: wzorzec trafia także
   we własną powłokę i przerywa bieżące polecenie.

## 7. Czego Gradio nie zastępuje

| Potrzeba | Narzędzie |
|---|---|
| prosty interfejs danych z tabelami i wykresami | `streamlit` |
| jednorazowy wynik bez serwera | zwykły skrypt Pythona |
| produkcyjny serwer WWW z uwierzytelnianiem | `caddy` przed aplikacją |
| frontend o własnym wyglądzie | aplikacja WWW z własnym interfejsem i API |
| usuwanie tła obrazów jako polecenie | `rembg` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gradio` · danaco-id-0036 · plik `references/uruchamianie-i-bezpieczenstwo.md`
