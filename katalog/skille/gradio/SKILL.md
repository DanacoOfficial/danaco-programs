---
name: gradio
description: "gradio: uruchamia aplikację Gradio (app.py) z przeładowaniem po każdej zmianie kodu i buduje interfejs WWW do modelu albo funkcji Pythona w przeglądarce; interpreter środowiska rembg (gradio 6.15.1 razem z rembg i gradio_client). Sięgaj po ten skill przy zleceniach: szybki interfejs WWW do modelu ML dla klienta, demo usuwania tła albo innego modelu w przeglądarce, podgląd aplikacji Gradio z przeładowaniem, test aplikacji Gradio z kodu bez przeglądarki, błąd Cannot find a function with api_name. Prosty interfejs danych to zadanie dla streamlit, jednorazowy wynik to zwykły skrypt bez serwera."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program gradio: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie gradio; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0036
  program: gradio
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "6.15.1"
---

# gradio — interfejs WWW do funkcji Pythona i modeli

Polecenie `gradio` uruchamia aplikację Gradio: z pojedynczej funkcji Pythona (albo z modelu
uczenia maszynowego) powstaje interfejs WWW w przeglądarce, z polami wejściowymi, przyciskiem
i wynikiem. Polecenie `gradio app.py` wczytuje plik, startuje aplikację i przeładowuje ją po
każdej zmianie kodu. Jest to interpreter środowiska `rembg`, więc `gradio` działa razem z
`rembg`, FastAPI i klientem `gradio_client`.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `gradio`, jak go uruchamiać i testować, jak
wygląda dobre demo dla klienta, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne
i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `gradio`

- Szybki interfejs WWW do modelu uczenia maszynowego dla klienta.
- Demo usuwania tła albo innego modelu w przeglądarce.
- Podgląd aplikacji Gradio z automatycznym przeładowaniem po zmianie kodu.
- Programowy test aplikacji bez przeglądarki (`gradio_client`).
- Interfejs do funkcji Pythona, którą ktoś nietechniczny ma wypróbować bez terminala.

Mocne strony `gradio`:

- Jedna funkcja i deklaracja pól wystarczą na działający ekran.
- Wbudowane komponenty: liczby, tekst, listy wyboru, suwaki, obrazy, pliki.
- Gotowy klient programowy, więc aplikację da się testować automatycznie.
- Komunikaty błędów dla użytkownika (`gr.Error`) bez śladu stosu.

## 2. Kiedy inny program zamiast `gradio`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Prosty interfejs danych: tabele, wykresy, filtry | `streamlit` | skrypt czytany od góry do dołu, bez funkcji wywołań |
| Jednorazowy wynik, bez ekranu | zwykły skrypt Pythona | serwer nie jest potrzebny |
| Produkcyjny serwer WWW z uwierzytelnianiem | `caddy` przed aplikacją | `gradio` nasłuchuje tylko lokalnie |
| Frontend o własnym wyglądzie | aplikacja WWW z własnym interfejsem i API | Gradio ma własny wygląd |
| Samo usuwanie tła obrazu z linii poleceń | `rembg` | bez interfejsu |
| Własny serwer protokołu MCP | `mcp` | inny protokół niż interfejs WWW |

Jeśli zlecenie brzmi „zrób demo modelu w przeglądarce”, wybierz `gradio`. Jeśli brzmi „zrób
panel z danymi”, wybierz `streamlit`.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `gradio`, plik `/danaco-nexus/danaco-programs/bin/gradio` |
| Środowisko | `/danaco-nexus/danaco-programs/obraz/rembg/srodowisko` (gradio razem z rembg) |
| Interpreter środowiska | `/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python` |
| Wersja gradio | 6.15.1 |
| Dodatkowo w środowisku | FastAPI 0.128, `gradio_client` |
| Dział | ai |
| Wywołanie | `gradio app.py` |
| Sprawdzenie działania | `gradio --help` |
| Domyślny adres | `127.0.0.1:7860` |
| Serwer | tylko danaco-nexus |

Inne biblioteki Pythona trzeba mieć w tym samym środowisku `rembg`. Pakiet z innego
środowiska serwera nie jest tu widoczny. Gdy aplikacja potrzebuje własnych pakietów, utwórz
osobne środowisko w katalogu projektu.

Zapisy wykonuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
gradio --help
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14120 &
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14120
$G $SKILL_DIR/scripts/klient-gradio.py --port 14120
```

Pierwszy wiersz sprawdza, że polecenie działa. Pozostałe uruchamiają demo kalkulatora VAT na
porcie 14120, czekają na gotowość i wywołują je klientem programowym. Na końcu zatrzymaj proces
(sekcja 8).

## 5. Dwa sposoby startu

| Sposób | Polecenie | Kiedy |
|---|---|---|
| Polecenie `gradio` | `gradio app.py` | praca nad aplikacją: przeładowanie po każdej zmianie pliku |
| Skrypt z `launch()` | interpreter `rembg` uruchamia plik z `demo.launch(...)` | testy automatyczne, port i opcje ustawione w kodzie |

Polecenie `gradio app.py` szuka w pliku obiektu `demo` (typu `gr.Interface` albo `gr.Blocks`),
startuje go na `127.0.0.1:7860` i obserwuje plik. Dlatego obiekt w pliku nazywaj `demo`.
Inny port ustawisz zmienną `GRADIO_SERVER_PORT`.

Skrypt z `demo.launch(...)` ma pełną kontrolę nad parametrami. Zawsze podawaj:

```python
demo.launch(server_name="127.0.0.1", server_port=14120, share=False, inbrowser=False)
```

Pełne omówienie startu, zmiennych środowiskowych i zatrzymania:
`references/uruchamianie-i-bezpieczenstwo.md`.

## 6. Minimalna aplikacja

Gotowy skrypt `$SKILL_DIR/scripts/demo-gradio.py` buduje kalkulator VAT. Jego rdzeń:

```python
def oblicz_brutto(netto: float, stawka: int) -> str:
    if netto is None or netto < 0:
        raise gr.Error("Kwota netto musi być liczbą nieujemną.")
    vat = round(netto * stawka / 100, 2)
    return f"VAT {vat:.2f} zł, brutto {netto + vat:.2f} zł"
```

```python
gr.Interface(
    fn=oblicz_brutto,
    inputs=[gr.Number(label="Netto [zł]", value=100),
            gr.Dropdown([23, 8, 5, 0], value=23, label="Stawka VAT [%]")],
    outputs=gr.Textbox(label="Wynik"),
    title="Kalkulator VAT",
    examples=[[100, 23], [250, 8]],
    flagging_mode="never",
)
```

Kolejność komponentów w `inputs` odpowiada kolejności argumentów funkcji. Opcje skryptu:

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--port` | `14120` | port nasłuchu na `127.0.0.1` |
| `--nazwa-api` | brak | stała nazwa endpointu zamiast nazwy funkcji |

Komponenty, układ w `gr.Blocks`, przykłady i komunikaty: `references/interfejs-i-komponenty.md`.

## 7. Dobre demo dla klienta

1. Etykiety z jednostkami: `Netto [zł]`, `Stawka VAT [%]`.
2. Wartości domyślne pokazują typowy przypadek, więc ekran od razu daje wynik po kliknięciu.
3. Wybory ograniczone listą (`Dropdown`) zamiast wolnego tekstu.
4. Przykłady do kliknięcia: `examples=[...]`.
5. Błąd użytkownika to `raise gr.Error("...")` z poradą, a nie ślad stosu.
6. `flagging_mode="never"`, bo klient nie potrzebuje zgłaszania i zapisu na dysk.
7. Tytuł opisuje funkcję w języku klienta.

Zasada ogólna: ekran ma być zrozumiały bez wyjaśnień. Teksty w interfejsie są po polsku,
poprawne i bez nazw technicznych.

## 8. Test programowy i zatrzymanie

Aplikację testuj klientem `gradio_client`, nie `curl`. Skrypt `klient-gradio.py` wypisuje
endpointy i wywołuje wybrany:

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--port` | `14120` | port aplikacji |
| `--endpoint` | `/oblicz_brutto` | nazwa endpointu (nazwa funkcji z ukośnikiem) |
| `--netto` | `250` | pierwszy argument funkcji |
| `--stawka` | `8` | drugi argument funkcji |

Wynik dla domyślnych argumentów: `wynik: VAT 20.00 zł, brutto 270.00 zł`.

Zatrzymanie to część testu, nie dodatek:

```bash
kill $P; wait $P 2>/dev/null
ss -ltn | grep -c ':14120 '
```

Drugi wiersz powinien wypisać `0`. Zatrzymuj po PID zapisanym przy starcie (`P=$!`). Nie używaj
`pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń: trafiają także we własną powłokę i
przerywają bieżące polecenie (sprawdzone: kod 144).

Szczegóły klienta, nazw endpointów i protokołu 6.x: `references/klient-i-endpointy.md`.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna
`SKILL_DIR` wskazuje katalog tej paczki. Aplikacje działają na `127.0.0.1` i są zatrzymywane
w ramach przepisu.

### Przepis 1: polecenie i wersja

Sprawdza, że `gradio` odpowiada, i podaje wersję pakietu w środowisku `rembg`.

```bash przepis
gradio --help >/dev/null 2>&1 && echo pomoc-dostepna
/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python -c "import gradio; print(gradio.__version__)"
# oczekiwane: pomoc-dostepna
# oczekiwane: 6.15.1
```

### Przepis 2: demo i wywołanie klientem

Uruchamia kalkulator VAT, czeka na gotowość, wywołuje go dla 250 zł netto i stawki 8%.

```bash przepis
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14120 >/dev/null 2>&1 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14120 || kill $P
$G $SKILL_DIR/scripts/klient-gradio.py --port 14120
kill $P; wait $P 2>/dev/null
echo koniec-przepisu
# oczekiwane: wynik: VAT 20.00 zł, brutto 270.00 zł
# oczekiwane: koniec-przepisu
```

### Przepis 3: nazwa endpointu to nazwa funkcji

Zamiast zgadywać `/predict`, sprawdź, jakie endpointy ma aplikacja. Funkcja
`oblicz_brutto` daje endpoint `/oblicz_brutto`.

```bash przepis
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14121 >/dev/null 2>&1 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14121 || kill $P
$G $SKILL_DIR/scripts/klient-gradio.py --port 14121
kill $P; wait $P 2>/dev/null
echo koniec-przepisu
# oczekiwane: endpointy: ['/oblicz_brutto']
# oczekiwane: koniec-przepisu
```

### Przepis 4: stała nazwa endpointu

Nadanie endpointowi nazwy `oblicz` oddziela kontrakt z innym programem od nazwy funkcji.

```bash przepis
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14122 --nazwa-api oblicz >/dev/null 2>&1 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14122 || kill $P
$G $SKILL_DIR/scripts/klient-gradio.py --port 14122 --endpoint /oblicz --netto 100 --stawka 23
kill $P; wait $P 2>/dev/null
echo koniec-przepisu
# oczekiwane: endpointy: ['/oblicz']
# oczekiwane: wynik: VAT 23.00 zł, brutto 123.00 zł
```

### Przepis 5: ścieżka błędu użytkownika

Kwota ujemna wywołuje `gr.Error`; klient zgłasza wyjątek, który skrypt wypisuje w wierszu
`błąd klienta`. Test aplikacji powinien sprawdzać także tę ścieżkę.

```bash przepis
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14123 >/dev/null 2>&1 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14123 || kill $P
$G $SKILL_DIR/scripts/klient-gradio.py --port 14123 --netto -5 --stawka 23
kill $P; wait $P 2>/dev/null
echo koniec-przepisu
# oczekiwane: błąd klienta
```

### Przepis 6: port jest wolny po zatrzymaniu

Po `kill` port ma być zwolniony. Zliczenie wierszy `ss` ma dać `0`.

```bash przepis
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G $SKILL_DIR/scripts/demo-gradio.py --port 14124 >/dev/null 2>&1 &
P=$!
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14124 || kill $P
kill $P; wait $P 2>/dev/null
sleep 1
echo "wiersze-portu: $(ss -ltn | grep -c ':14124 ' || true)"
# oczekiwane: wiersze-portu: 0
```

### Przepis 7: oczekiwanie na aplikację, której nie ma

Skrypt gotowości kończy się błędem, gdy nic nie nasłuchuje. Po trzech próbach przepis
zgłasza brak aplikacji.

```bash przepis
bash $SKILL_DIR/scripts/czekaj-na-port.sh 14199 3 || echo brak-aplikacji
# oczekiwane: brak-aplikacji
```

### Przepis 8: tryb przeładowania

Polecenie `gradio` z plikiem, w którym obiekt nazywa się `demo`, startuje aplikację na
wybranym porcie i obserwuje plik.

```bash przepis-bez-uruchomienia
# powód: zachowanie trybu przeładowania i obserwacji pliku nie zostało sprawdzone na serwerze
cat > app.py <<'PYTHON'
import gradio as gr

def powitaj(imie: str) -> str:
    return f"Cześć, {imie}! Pozdrowienia z Danaco Nexus."

demo = gr.Interface(fn=powitaj, inputs="text", outputs="text", title="Powitanie")
PYTHON
GRADIO_SERVER_PORT=14125 GRADIO_ANALYTICS_ENABLED=False gradio app.py
```

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot find a function with api_name: /predict` | nazwa endpointu to nazwa funkcji | `view_api()`, potem `api_name='/nazwa_funkcji'`; stała nazwa przez `api_name=` w `Interface` |
| `curl -X POST .../api/predict` daje `{"detail":"Not Found"}` | protokół 6.x oparty na SSE pod `/gradio_api/call/<nazwa>` | użyj `gradio_client` |
| Aplikacja dostępna w sieci | `server_name="0.0.0.0"` albo `share=True` | `server_name="127.0.0.1"`, `share=False` |
| Port zajęty po poprzednim teście | proces nie został zatrzymany | `kill $P; wait $P`, potem `ss -ltn` |
| Polecenie przerwane kodem 144 | `pkill -f` trafił we własną powłokę | zatrzymuj po PID |
| `ModuleNotFoundError` | pakiet nie jest w środowisku `rembg` | osobne środowisko projektu |
| Statystyki wysyłane na zewnątrz | domyślna telemetria Gradio | `GRADIO_ANALYTICS_ENABLED=False` |
| Test startuje, zanim aplikacja jest gotowa | stałe `sleep` | `czekaj-na-port.sh` (pętla, do 15 s) |
| Ślad stosu na ekranie użytkownika | zwykły wyjątek w funkcji | `raise gr.Error("treść po polsku")` |
| `gradio app.py` nie znajduje aplikacji | obiekt nie nazywa się `demo` | nazwij obiekt `demo` |
| Zapis do katalogu domowego odrzucony | `~` zamknięty do zapisu | wyniki w projekcie albo w `$TMPDIR` |
| Gradio otwiera przeglądarkę | `inbrowser=True` lub ustawiony DISPLAY | `inbrowser=False`, `env -u DISPLAY` |

## 11. Weryfikacja wyniku

1. Aplikacja odpowiada na swoim porcie w ciągu kilku sekund od startu (`czekaj-na-port.sh`
   kończy się kodem 0).
2. `view_api()` pokazuje oczekiwane nazwy endpointów.
3. `predict` dla przykładów daje poprawny wynik (dla 250 zł i 8%: VAT 20.00 zł, brutto 270.00 zł).
4. Ścieżka błędu daje czytelny komunikat, a nie ślad stosu.
5. Aplikacja nasłuchuje wyłącznie na `127.0.0.1`.
6. Po zatrzymaniu port jest wolny (`ss -ltn | grep -c ':PORT '` wypisuje 0).
7. Interfejs obejrzany w przeglądarce (kiedy jest dostępna) ma etykiety z jednostkami,
   działający przycisk i przykłady.

## 12. Łączenie z innymi programami

| Cel | Program |
|---|---|
| Demo usuwania tła | `rembg` w tym samym środowisku |
| Prosty interfejs danych | `streamlit` |
| Wystawienie za serwerem WWW | `caddy` |
| Pomiar wydajności serwera aplikacji | `k6` |
| Test przeglądarkowy ekranu | narzędzia testów E2E z działu testy |
| Własny serwer narzędzi dla modeli | `mcp` |

## 13. Układ w Blocks

Gdy `gr.Interface` nie wystarcza (kilka kroków na jednym ekranie, pola zależne od siebie,
zakładki), użyj `gr.Blocks`. Obiekt przypisz do zmiennej `demo`, żeby `gradio app.py` go znalazło:

```python
import gradio as gr

with gr.Blocks(title="Kalkulator VAT") as demo:
    with gr.Row():
        netto = gr.Number(label="Netto [zł]", value=100)
        stawka = gr.Dropdown([23, 8, 5, 0], value=23, label="Stawka VAT [%]")
    wynik = gr.Textbox(label="Wynik")
    gr.Button("Oblicz").click(oblicz_brutto, inputs=[netto, stawka], outputs=wynik)
```

Różnice względem `Interface`:

- układ i zdarzenia deklarujesz sam (`gr.Row`, `gr.Column`, `gr.Tab`, `przycisk.click`);
- nazwa endpointu wynika z funkcji podpiętej do zdarzenia, a nadać jej stałą nazwę można
  parametrem `api_name` w `click`;
- test klientem programowym działa tak samo: `view_api()`, potem `predict`.

Więcej o komponentach i kolejce: `references/interfejs-i-komponenty.md`.

## 14. Demo usuwania tła obrazu

Środowisko `rembg` zawiera `gradio` i `rembg`, więc demo usuwania tła można zbudować w jednym
pliku. Wzór (ilustracja, nieuruchamiana w przepisach):

```python
import gradio as gr
from rembg import remove

def usun_tlo(obraz):
    if obraz is None:
        raise gr.Error("Dodaj obraz, z którego mam usunąć tło.")
    return remove(obraz)

demo = gr.Interface(
    fn=usun_tlo,
    inputs=gr.Image(type="pil", label="Obraz"),
    outputs=gr.Image(type="pil", label="Obraz bez tła"),
    title="Usuwanie tła",
    flagging_mode="never",
)
```

Dla klienta dodaj przykładowy obraz w `examples=[...]`. Model `rembg` pobiera pliki przy
pierwszym użyciu albo korzysta z już dostępnych w pamięci podręcznej; pierwsze wywołanie może
trwać dłużej niż kolejne. Samo polecenie `rembg` bez interfejsu opisuje osobny skill.

## 15. Gradio w aplikacji FastAPI

Środowisko ma FastAPI 0.128. Aplikację Gradio można zamontować w istniejącej aplikacji
FastAPI funkcją `gr.mount_gradio_app`, żeby jeden serwer obsługiwał zwykłe endpointy i ekran:

```python
from fastapi import FastAPI
import gradio as gr

aplikacja = FastAPI()
aplikacja = gr.mount_gradio_app(aplikacja, demo, path="/demo")
```

Taką aplikację uruchamia serwer ASGI (`uvicorn plik:aplikacja`) na `127.0.0.1` z jawnym portem.
Zasady bezpieczeństwa z `references/uruchamianie-i-bezpieczenstwo.md` obowiązują bez zmian.

## 16. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Pokaż klientowi, jak działa ten model w przeglądarce” | `gr.Interface` z komponentami modelu, etykiety po polsku, przykłady, test `gradio_client` |
| „Zrób interfejs do tej funkcji” | funkcja z adnotacjami typów, `Interface`, `gr.Error` dla błędów użytkownika |
| „Aplikacja przestała odpowiadać po zmianie” | uruchom `gradio app.py` i obserwuj przeładowanie; sprawdź nazwę obiektu `demo` |
| „Przetestuj tę aplikację Gradio automatycznie” | `view_api()` i `predict` w `gradio_client`, ścieżka błędu, zatrzymanie po PID |
| „Dodaj stały adres wywołania dla innego programu” | `api_name=` w `Interface` lub `click` |
| „Udostępnij demo w internecie” | nie przez `share=True`; wystawienie przez `caddy` z uwierzytelnianiem, po decyzji właściciela |
| „Port 7860 jest zajęty” | podaj inny port (`--port` skryptu albo `GRADIO_SERVER_PORT`) |
| „Aplikacja ma dużo użytkowników naraz” | ogranicz równoległość funkcji obciążających procesor, zmierz `k6` |

## 17. Lista kontrolna przed oddaniem demo

1. Aplikacja startuje i odpowiada w kilka sekund od uruchomienia.
2. Etykiety, tytuł i komunikaty błędów są po polsku i bez nazw technicznych.
3. Wartości domyślne i przykłady pokazują typowy przypadek.
4. `gr.Error` zastępuje ślady stosu dla błędów użytkownika.
5. `server_name="127.0.0.1"`, `share=False`, `GRADIO_ANALYTICS_ENABLED=False`.
6. Test klientem programowym przechodzi dla przykładów i dla przypadku błędu.
7. Proces zatrzymany, port wolny.
8. Zlecenie nie zostawiło plików w `~` ani w `/danaco-nexus/danaco-programs`.

## 18. Licencja programu

- gradio i gradio_client: Apache License 2.0.
- rembg w tym samym środowisku ma własną licencję; sprawdź ją przed dystrybucją wyników.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 19. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/interfejs-i-komponenty.md](references/interfejs-i-komponenty.md) | gdy piszesz własną aplikację: Interface czy Blocks, komponenty, przykłady, komunikaty błędów |
| [references/klient-i-endpointy.md](references/klient-i-endpointy.md) | gdy testujesz aplikację z kodu albo widzisz błąd `api_name` |
| [references/uruchamianie-i-bezpieczenstwo.md](references/uruchamianie-i-bezpieczenstwo.md) | gdy ustalasz adres, port, telemetrię, tryb przeładowania i zatrzymanie |
| [scripts/demo-gradio.py](scripts/demo-gradio.py) | gdy potrzebujesz gotowej aplikacji Gradio do próby albo wzorca dla własnej |
| [scripts/klient-gradio.py](scripts/klient-gradio.py) | gdy chcesz wywołać aplikację Gradio z linii poleceń i zobaczyć endpointy |
| [scripts/czekaj-na-port.sh](scripts/czekaj-na-port.sh) | gdy po starcie aplikacji w tle trzeba poczekać na jej gotowość |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gradio` · danaco-id-0036 · plik `SKILL.md`
