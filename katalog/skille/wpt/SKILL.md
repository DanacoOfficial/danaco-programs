---
name: wpt
description: "Web Platform Tests: ponad 160 tysięcy plików testów standardów sieci (DOM, CSS, HTML, Fetch, WebSocket, Streams, a11y) uruchamianych w Chrome 153 bez okna przez runner wptrunner, bez zmian w /etc/hosts; wynik jako log albo raport JSON zliczany po katalogach. OBOWIĄZKOWO użyj przy budowie lub zmianie przeglądarki, silnika renderującego albo implementacji standardu WHATWG i W3C, do pomiaru zgodności, regresji po poprawce i ustalenia, który podkatalog standardu pada, zamiast oceniać zgodność z pamięci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1265
  program: wpt
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "master 2026-10-10"
---

# wpt

Web Platform Tests to wspólny zestaw testów, którym mierzy się zgodność Chrome, Firefoksa i Safari ze standardami. Ten program daje go agentowi
lokalnie: repozytorium `/danaco-nexus/danaco-programs/zasoby/wpt/repozytorium`, Chrome 153 i chromedriver 153. Zgodność przeglądarki
mierzysz liczbą zaliczonych testów w katalogu, nie wrażeniem.

## Droga pracy

1. **Zakres.** Wybierz katalog standardu (`dom/nodes`, `css/css-grid`, `html/semantics`, `fetch/api`, `websockets`); całość to godziny, a zwykle wystarcza jeden dział.
2. **Przebieg.** `wpt run --log-wptreport raport.json chrome css/css-grid/grid-definition`. Przeglądarka domyślna to Chrome 153 z `web/chrome`; własną podajesz `--binary`.
3. **Zliczenie.** `python3 "$SKILL_DIR/scripts/podsumowanie-raportu.py" raport.json --glebokosc 3` pokazuje zaliczone podtesty na katalog.
4. **Porównanie.** Po poprawce zrób drugi raport i `podsumowanie-raportu.py przed.json --po po.json` wypisze REGRESJE i POPRAWY test po teście.
5. **Pojedynczy test.** `wpt run --log-tbpl - chrome dom/nodes/Node-appendChild.html` pokazuje każdy podtest z wynikiem.

Kod wyjścia jest 0 także przy niezaliczonych testach: o wyniku decyduje raport, nie kod.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wpt` = `testy/wpt/wpt-uruchom.sh`, dopisuje do `run` binarkę Chrome, chromedriver, `--yes --no-pause --headless` i manifest w katalogu roboczym |
| katalog roboczy | `$DANACO_WPT_ROBOCZY`, domyślnie `$TMPDIR/wpt-robocze` (środowisko Pythona i manifest, odtwarzane po wyczyszczeniu) |
| czas | 85 testów `css/css-grid/grid-definition` w 54 s; pierwszy przebieg dłuższy o środowisko i manifest |
| hosty | Chrome mapuje `*.web-platform.test` przez `--host-resolver-rules`, `/etc/hosts` bez zmian |
| własna przeglądarka | `--binary <katalog budowy>/chrome` i chromedriver tej samej wersji głównej (`--webdriver-binary`) |

## Przepisy

```bash przepis
export DANACO_WPT_ROBOCZY="$PWD/robocze"
wpt run --log-wptreport raport.json --log-tbpl - chrome dom/nodes/Node-appendChild.html 2>&1 | grep -E "Got [0-9]+ unexpected"
# oczekiwane: Got 0 unexpected results
# limit: 600
```

```bash przepis
export DANACO_WPT_ROBOCZY="$PWD/robocze"
wpt run --log-wptreport raport.json chrome dom/nodes/Node-appendChild.html >/dev/null 2>&1
python3 "$SKILL_DIR/scripts/podsumowanie-raportu.py" raport.json --glebokosc 2
# oczekiwane: dom/nodes
# limit: 600
```

```bash przepis
export DANACO_WPT_ROBOCZY="$PWD/robocze"
wpt run --log-wptreport przed.json chrome dom/nodes/Node-appendChild.html >/dev/null 2>&1
cp przed.json po.json
python3 "$SKILL_DIR/scripts/podsumowanie-raportu.py" przed.json --po po.json --glebokosc 1
# oczekiwane: dom
# limit: 600
```

## Pułapki

| Pułapka | Co robić |
|---|---|
| dwa przebiegi naraz kolidują na portach 8000–9000 | uruchamiaj jeden; przy zadaniach równoległych inny plik `--config` z innymi portami |
| przebieg całego korzenia trwa godziny | dziel na katalogi i zbieraj osobne raporty |
| `wpt run` bez znanego produktu | produkt to pierwszy argument pozycyjny: `chrome` |
| testy dostępności z platformą wymagają PyGObject | pomiń `accessibility/`, reszta działa bez niego |
| wyniki niestabilne | powtórz katalog i porównaj raporty; różnice w testach czasowych i animacjach są normalne |

## Pliki paczki

- `scripts/podsumowanie-raportu.py`: uruchom po przebiegu z `--log-wptreport`, żeby zobaczyć procent zaliczonych podtestów na katalog i regresje względem poprzedniego raportu.
- `references/wlasna-przegladarka.md`: sięgnij po nią, gdy testujesz zbudowaną przeglądarkę z `chromium-drzewo` albo inną wersję Chrome.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wpt` · danaco-id-1265 · plik `SKILL.md`
