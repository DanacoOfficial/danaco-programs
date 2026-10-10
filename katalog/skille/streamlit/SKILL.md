---
name: streamlit
description: "Uruchamia aplikacje danych napisane w Pythonie jako stronę WWW (Streamlit 1.65.0 na środowisku python-dane: pandas 3, polars, duckdb, plotly): suwaki, listy wyboru, formularze, tabele i wykresy przeliczane po każdej zmianie, test aplikacji bez przeglądarki (AppTest), serwer na 127.0.0.1 w tle. Używaj zawsze, gdy klient ma dostać interaktywną aplikację z filtrami nad swoimi danymi, formularz do analizy albo podgląd wyników modelu, także gdy nie pada nazwa Streamlit. Statyczny raport bez serwera to quarto, observable albo marimo export, pulpit SQL z logowaniem bez kodu metabase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0220
  program: streamlit
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.65.0"
---

# streamlit

Aplikacja Streamlit to skrypt Pythona wykonywany od góry do dołu przy każdej zmianie widżetu. Wartości
widżetów są zwykłymi zmiennymi, więc aplikację pisze się jak skrypt analizy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `streamlit` → nakładka na `/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/streamlit` |
| wersja | `streamlit version` → `Streamlit, version 1.65.0` |
| biblioteki w aplikacji | środowisko `python-dane` (pandas 3, polars, duckdb, plotly, altair); Python: `/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python` |
| nakładka ustawia | `STREAMLIT_SERVER_HEADLESS=true` (bez pytania o e-mail), `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false` |
| domyślnie | port 8501 na wszystkich interfejsach — zawsze podawaj `--server.address 127.0.0.1` i port powyżej 20000 |

Kiedy co innego: statyczny raport do wysłania — `quarto`, `observable`, `marimo export html`; notatnik
z narracją — `marimo`; pulpit na bazie SQL z logowaniem i uprawnieniami bez pisania kodu — `metabase`;
profil eksploracyjny zbioru — `python-analiza`.

## Przepisy

### Test aplikacji bez przeglądarki

```bash przepis
$SKILL_DIR/scripts/test-aplikacji.py $SKILL_DIR/assets/aplikacja.py "Próg kwoty=60" 2>/dev/null
# oczekiwane: start: tytuł=Sprzedaż wiersze=2 Suma: `140`
# oczekiwane: Próg kwoty=60: tytuł=Sprzedaż wiersze=1 Suma: `90`
```

`streamlit.testing.v1.AppTest` wykonuje skrypt w trybie „bare”, ustawia widżety i zwraca elementy strony.
Używaj go przed oddaniem: wyjątek w aplikacji daje kod 1 i jego treść.

### Wyjątek w aplikacji wychwycony testem

```bash przepis
sed 's/kwota.sum()/kwota_brak.sum()/' $SKILL_DIR/assets/aplikacja.py > zla.py
$SKILL_DIR/scripts/test-aplikacji.py zla.py 2>/dev/null || echo "kod=$?"
# oczekiwane: wyjątek:
# oczekiwane: kod=1
```

### Serwer w tle i kontrola zdrowia

```bash przepis
cp $SKILL_DIR/assets/aplikacja.py app.py
read -r PORT PID < <(sh $SKILL_DIR/scripts/uruchom-w-tle.sh app.py st.log)
curl -s "http://127.0.0.1:$PORT/_stcore/health"; echo
curl -s -o /dev/null -w 'strona=%{http_code}\n' "http://127.0.0.1:$PORT/"
kill "$PID"
grep -o 'Uvicorn server started on 127.0.0.1' st.log | head -1
# oczekiwane: ok
# oczekiwane: strona=200
# oczekiwane: Uvicorn server started on 127.0.0.1
```

Treść strony renderuje JavaScript, więc `curl` widzi tylko szkielet — zawartość sprawdzaj testem
`AppTest` albo zrzutem ekranu przeglądarką sterowaną (Playwright, WebdriverIO).

### Wersja i środowisko

```bash przepis
streamlit version
/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python -c 'import streamlit, pandas; print("pandas", pandas.__version__[0])'
# oczekiwane: Streamlit, version 1.65.0
# oczekiwane: pandas 3
```

## Zasady pisania aplikacji

1. Wczytywanie danych w funkcji z `@st.cache_data` — inaczej każde przesunięcie suwaka czyta plik od nowa.
   Połączenia i modele: `@st.cache_resource`.
2. Stan między przebiegami (koszyk, licznik) tylko w `st.session_state`; zwykłe zmienne znikają po przebiegu.
3. Formularz z wieloma polami w `with st.form(...)` — przeliczenie dopiero po przycisku wysyłki.
4. Ścieżki do danych względne wobec pliku aplikacji (`Path(__file__).parent`), nie katalogu bieżącego.
5. Klient dostaje adres przez tunel SSH albo przez `caddy` z uwierzytelnieniem — sam Streamlit nie ma logowania.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| aplikacja dostępna z internetu | domyślny adres 0.0.0.0 | `--server.address 127.0.0.1` |
| proces czeka bez końca na e-mail | wywołanie z pominięciem nakładki, bez headless | polecenie `streamlit` z `PATH` Danaco |
| `missing ScriptRunContext` w logu | skrypt uruchomiony zwykłym Pythonem albo AppTest | ostrzeżenie trybu „bare”, nieszkodliwe |
| `ModuleNotFoundError` w aplikacji | biblioteki spoza `python-dane` | dodaj pakiet do środowiska dane albo zmień kod |
| wolna reakcja na suwak | dane czytane przy każdym przebiegu | `@st.cache_data` |
| proces został po pracy | brak zatrzymania | `kill PID` z `scripts/uruchom-w-tle.sh` |

## Pliki paczki

- `assets/aplikacja.py` — wzorcowa aplikacja (tytuł, suwak, tabela, suma); punkt wyjścia i obiekt przepisów.
- `scripts/test-aplikacji.py` — wykonuje aplikację przez AppTest i ustawia suwaki; uruchom przed oddaniem aplikacji.
- `scripts/uruchom-w-tle.sh` — startuje serwer na wolnym porcie 127.0.0.1 i czeka na zdrowie; wypisuje `PORT PID`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `streamlit` · danaco-id-0220 · plik `SKILL.md`
