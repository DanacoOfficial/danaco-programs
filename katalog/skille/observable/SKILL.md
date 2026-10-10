---
name: observable
description: "observable: Observable Framework 1.13.4, raport i pulpit danych jako statyczna strona (Markdown i JavaScript, wykresy Observable Plot i D3, ładowarki danych w DuckDB, SQL i Pythonie, DuckDB-WASM w przeglądarce); observable build zamienia src na dist bez serwera aplikacji. Uczy decyzji, które model zwykle pomija: wykres dobrany do pytania (słupki, linie, mapa cieplna), tytuł-wniosek z liczbami wyliczonymi z danych, kolor dostępny dla daltonistów (Okabe-Ito, pomiar ΔE), polskie liczby, odmiany i daty także na osiach, siatka kart i układ bez domyślnego motywu, ocena zrzutem w 375 i 1280 px. Sięgaj, gdy zlecenie brzmi: raport danych jako strona, pulpit bez backendu, nietypowa wizualizacja Plot lub D3. Raport z SQL i gotowymi komponentami szybciej zrobi evidence-nowy, pulpit z logowaniem metabase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie observable; budowa wymaga sieci do cdn.jsdelivr.net przy pierwszym pobraniu importów; zrzuty wymagają playwright (Chromium); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0156
  program: observable
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.13.4"
---

# observable: raport danych, który odpowiada na pytanie i wygląda jak decyzja

`observable` buduje z Markdown, JavaScriptu i ładowarek danych statyczną stronę (`dist/`), którą wystarczy wystawić
na serwerze plików. Model zwykle potrafi uruchomić budowę i narysować wykres. Słabo radzi sobie z tym, co robi
różnicę: wybiera formę z pamięci zamiast z pytania, wpisuje wnioski bez sprawdzenia, zostawia angielskie liczby na
osiach, bierze paletę, którą daltonista nie rozróżni, i nie ogląda wyniku. Ta paczka uczy pętli:
**pytanie → dane i suma kontrolna → forma → szkielet → budowa → zrzut → poprawka → oddanie**.

## 1. Kiedy ten program, a kiedy inny

| Potrzeba | Program |
|---|---|
| nietypowe wizualizacje, pełna kontrola w JS (Plot, D3), dane z ładowarek | `observable` |
| raport z SQL, typowe wykresy i tabele, filtr | `evidence-nowy` |
| pulpit z logowaniem, uprawnieniami, dane na żywo | `metabase` |
| aplikacja z interakcją w Pythonie | `streamlit`, `marimo` |
| jednorazowy wykres do dokumentu | `python-dane` (matplotlib) |
| dokument z kodem i tekstem | `quarto` |
| przygotowanie i agregacja danych | `duckdb` |

## 2. Jak myśleć o zadaniu

1. **Odbiorca i pytania.** 2–4 pytania, każde z jednym wykresem; wykres bez pytania wypada (`references/przeplyw-pracy.md`).
2. **Tytuł jest wnioskiem**, a liczby w zdaniu są wyliczone z danych (`${…}`), nie wpisane z głowy.
3. **Forma wynika z pytania:** ranking to słupki poziome, zmiana w czasie to linia, rytm dwóch wymiarów to mapa cieplna
   (`references/dobor-formy-wykresu.md`).
4. **Jeden akcent** i szarość; kolory kategorii z Okabe-Ito, zmierzone `paleta-cvd.py` (`references/kolor-i-dostepnosc.md`).
5. **Koncepcja przed stylem:** jedno zdanie rdzenia raportu i trzy cechy wizualne z niego (`references/uklad-i-wyglad.md`).
6. **Zrzut jest dowodem.** Build bez obejrzenia PNG nie mówi nic o czytelności.

## 3. Środowisko

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/observable` (nakładka, bez `npm install`) |
| środowisko | `/danaco-nexus/danaco-programs/web/observable-framework/srodowisko` (1.13.4) |
| budowa | `observable build`; wzorzec z 3 stronami i 21 plikami importów: ok. 9 s przy pierwszym pobraniu |
| podgląd | `observable preview --port 2xxxx --host 127.0.0.1` w tle; zatrzymaj po PID |

Pułapki środowiska: importy (`d3`, Plot, `duckdb-wasm`) przy budowie z `cdn.jsdelivr.net`; `observable create`
jest interaktywny (`TTY initialization failed`) — użyj skryptów paczki; `deploy` i `login` wysyłają dane do chmury
Observable, nie uruchamiaj bez zgody właściciela i klienta; zapis tylko w katalogu projektu.

## 4. Przepływ w skrócie

```bash
bash $SKILL_DIR/scripts/nowy-raport.sh raport dane.csv       # szkielet: 2 strony, ładowarki DuckDB, polskie formaty
rm -r raport/src/.observablehq/cache/data 2>/dev/null         # po zmianie danych wejściowych (inaczej [using stale])
cd raport && observable build
node $SKILL_DIR/scripts/kontrola-raportu.mjs dist kontrola    # zrzuty 375/768/1280 i pomiary; obejrzyj PNG narzędziem Read
```

`dane.csv` ma kolumny `data`, `godzina`, `miasto`, `kategoria`, `kwota`; bez pliku powstaje zbiór przykładowy.
Własne dane: zmień ładowarki w `src/data/*.csv.sh`, strony w `src/*.md`; funkcje formatujące zostają w `src/lib/pl.js`.
Prostszy start z jednym wykresem: `scripts/nowy-projekt.sh KATALOG "Tytuł" dane.csv` (kolumny `miasto`, `kwota`).

Dwa obroty pętli „zrzut → poprawka” to norma. Przy pierwszym zrzucie wzorca kontrola znalazła: pismo wykresów 10 px,
brak `lang`, obcy host z czcionkami Google, cele dotyku poniżej 24 px, wykres narysowany na szerokość kolumny zamiast
karty i nachodzące etykiety przy 375 px — wszystko naprawione w wzorcu i opisane w `references/bledy-typowe-agenta.md`.

## 5. Kontrola wyniku

Progi maszynowe (pismo ≥ 12 px, brak przewijania poziomego, 0 błędów konsoli, 0 obcych hostów, `lang`, paleta ΔE ≥ 10)
oraz ocena wzrokiem i lista przed oddaniem: `references/kryteria-jakosci.md`. Dane poufne: wszystko, co strona czyta,
jest w `dist/` i do pobrania; agreguj w ładowarce.

## 6. Pliki paczki

- `references/przeplyw-pracy.md` — sięgnij na początku zlecenia: kroki, decyzje (Framework czy inny program, ładowarka czy SQL w przeglądarce).
- `references/dobor-formy-wykresu.md` — sięgnij przed pierwszym wykresem: tabela pytanie → forma → znaczniki Plot i zasady.
- `references/plot-przepisy.md` — sięgnij przy pisaniu wykresu: `resize`, linia z podpisami, słupki, mapa cieplna, pismo.
- `references/kolor-i-dostepnosc.md` — sięgnij przy wyborze koloru: zmierzone palety, progi ΔE, kontrast.
- `references/polskie-liczby-i-daty.md` — sięgnij przy liczbach i datach: `Intl` pl-PL, odmiana, strefa UTC, pułapki.
- `references/uklad-i-wyglad.md` — sięgnij przy układzie i stylu: siatka, KPI, motyw, czcionki, `lang`, koncepcja.
- `references/ladowacze-danych.md` — sięgnij przy danych: DuckDB w ładowarce, Python, `sql`, cache, co trafia do `dist/`.
- `references/kryteria-jakosci.md` — sięgnij po pierwszej budowie i przed oddaniem: progi i lista kontrolna.
- `references/bledy-typowe-agenta.md` — sięgnij przed pracą i przy poprawkach: 20 błędów, złe i dobre.
- `references/diagnoza.md` — sięgnij przy objawie: objaw, przyczyna, naprawa.
- `references/integracje.md` — sięgnij, gdy w potoku są `duckdb`, `python-ocena`, `playwright`, `evidence-nowy`.
- `references/konfiguracja-i-hostowanie.md` — sięgnij przy konfiguracji, `base`, hostingu, sieci i poleceniach chmurowych.
- `assets/wzorzec-raportu/observablehq.config.js` — sięgnij przy konfiguracji raportu: nawigacja we własnym nagłówku, `globalStylesheets: []`, `lang`, stopka ze źródłem.
- `assets/wzorzec-raportu/src/index.md` — sięgnij przy stronie z kartami KPI, linią i słupkami: tytuł-wniosek, liczby z danych, `resize`.
- `assets/wzorzec-raportu/src/rytm.md` — sięgnij przy mapie cieplnej: kompletna siatka, skala viridis, etykiety zależne od szerokości.
- `assets/wzorzec-raportu/src/style.css` — sięgnij przy stylu: import motywu, karty KPI, nawigacja, pismo wykresów, cele dotyku.
- `assets/wzorzec-raportu/src/lib/pl.js` — sięgnij przy formatach: liczby, złotówki, procenty, odmiana, daty UTC, paleta Okabe-Ito.
- `assets/wzorzec-raportu/src/data/miesiace.csv.sh` — sięgnij przy ładowarce szeregu czasowego w DuckDB.
- `assets/wzorzec-raportu/src/data/miasta.csv.sh` — sięgnij przy ładowarce rankingu kategorii w DuckDB.
- `assets/wzorzec-raportu/src/data/rytm.csv.sh` — sięgnij przy ładowarce kompletnej siatki dwóch wymiarów (LEFT JOIN z `range`).
- `assets/miasta.csv.py` — ładowarka Pythona z walidacją; kopiuje ją `nowy-projekt.sh`.
- `scripts/nowy-raport.sh` — zakłada raport ze wzorca; `scripts/nowy-projekt.sh` — minimalny projekt z jednym wykresem.
- `scripts/kontrola-raportu.mjs` — zrzuty i pomiary `dist/`; `scripts/dane-przykladowe.py` — zbiór do prób; `scripts/format-pl.py` — kontrola liczb po polsku.

## 7. Przepisy

**Przepis 1. Wersja programu**

```bash przepis
observable --version
# opcja-spoza-pomocy: --version — test działania z rejestru programu
# oczekiwane: 1.13.4
```

**Przepis 2. Raport ze wzorca na danych przykładowych**

```bash przepis
bash $SKILL_DIR/scripts/nowy-raport.sh raport
test -s raport/src/index.md && test -s raport/src/rytm.md && test -s raport/src/lib/pl.js && test -s raport/src/data/zamowienia.csv && echo struktura-ok
head -1 raport/src/data/zamowienia.csv
# oczekiwane: raport-gotowy
# oczekiwane: struktura-ok
# oczekiwane: data,godzina,miasto,kategoria,kwota
```

**Przepis 3. Ładowarka DuckDB: miesięczny przychód**

```bash przepis
bash $SKILL_DIR/scripts/nowy-raport.sh raport
bash raport/src/data/miesiace.csv.sh | head -3
bash raport/src/data/miasta.csv.sh | wc -l
# oczekiwane: miesiac,rok,nr_miesiaca,przychod,zamowien
# oczekiwane: 2025-01-01,2025,1,
# oczekiwane: 9
```

Osiem miast plus wiersz nagłówka daje 9 wierszy.

**Przepis 4. Siatka dzień tygodnia × godzina jest kompletna**

```bash przepis
bash $SKILL_DIR/scripts/nowy-raport.sh raport
bash raport/src/data/rytm.csv.sh | wc -l
# oczekiwane: 169
```

Siatka 7 × 24 = 168 pól plus nagłówek; brakujące pary dałyby dziury w mapie cieplnej.

**Przepis 5. Polskie formaty z modułu wzorca**

```bash przepis
bash $SKILL_DIR/scripts/nowy-raport.sh raport
cp raport/src/lib/pl.js pl.mjs
node -e 'import("./pl.mjs").then(m => console.log(m.liczba(1234), "|", m.zl(223.4), "|", m.zmiana(0.178), "|", m.zlKrotko(2466000), "|", [1, 2, 5, 12, 22].map(n => n + " " + m.odmiana(n, "zamówienie", "zamówienia", "zamówień")).join(", ")))' | sed 's/\xc2\xa0/ /g'
# oczekiwane: 1 234 | 223 zł | +17,8% | 2,5 mln zł | 1 zamówienie, 2 zamówienia, 5 zamówień, 12 zamówień, 22 zamówienia
```

`Intl` pl-PL nie grupuje liczb czterocyfrowych, dlatego moduł wymusza `useGrouping: "always"`; spacja grupy to U+00A0.

**Przepis 6. Zbiór przykładowy jest deterministyczny**

```bash przepis
python3 $SKILL_DIR/scripts/dane-przykladowe.py | md5sum | cut -c1-8 > a.txt
python3 $SKILL_DIR/scripts/dane-przykladowe.py | md5sum | cut -c1-8 > b.txt
cmp a.txt b.txt && echo identyczne
python3 $SKILL_DIR/scripts/dane-przykladowe.py | wc -l
# oczekiwane: identyczne
# oczekiwane: 24811
```

**Przepis 7. Kontrola raportu odrzuca brak dist**

```bash przepis
node $SKILL_DIR/scripts/kontrola-raportu.mjs nie-ma 2>&1 || echo "kod=$?"
# oczekiwane: podaj katalog dist z index.html
# oczekiwane: kod=2
```

**Przepis 8. Projekt minimalny bez kreatora**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' 'Łódź,250.5' 'Opole,50' 'Łódź,100' 'Kraków,75' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Sprzedaż Danaco" zamowienia.csv
test -s raport/src/index.md && test -s raport/observablehq.config.js && test -s raport/src/data/miasta.csv.py && echo struktura-ok
cat raport/observablehq.config.js
# oczekiwane: projekt-gotowy
# oczekiwane: struktura-ok
# oczekiwane: title: "Sprzedaż Danaco"
# oczekiwane: root: "src"
```

**Przepis 9. Ładowarka Pythona: agregacja według miast**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' 'Łódź,250.5' 'Opole,50' 'Łódź,100' 'Kraków,75' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Sprzedaż" zamowienia.csv
python3 raport/src/data/miasta.csv.py
# oczekiwane: miasto,przychod
# oczekiwane: Łódź,350.50
# oczekiwane: Opole,150.00
# oczekiwane: Kraków,75.00
```

**Przepis 10. Ścieżka bazowa pod podkatalogiem**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Raport" zamowienia.csv /raporty/
grep base raport/observablehq.config.js
# oczekiwane: base: "/raporty/"
```

**Przepis 11. Istniejący katalog nie jest nadpisywany**

```bash przepis
mkdir raport
bash $SKILL_DIR/scripts/nowy-raport.sh raport 2>&1 || echo "kod=$?"
# oczekiwane: katalog juz istnieje
# oczekiwane: kod=2
```

**Przepis 12. Ładowarka odrzuca plik bez wymaganych kolumn i kwotę nie będącą liczbą**

```bash przepis
cp $SKILL_DIR/assets/miasta.csv.py .
printf '%s\n' 'a,b' '1,2' > zamowienia.csv
python3 miasta.csv.py 2>&1 || echo "kod=$?"
printf '%s\n' 'miasto,kwota' 'Opole,abc' > zamowienia.csv
python3 miasta.csv.py 2>&1 || echo "kod=$?"
# oczekiwane: brakuje kolumn: miasto, kwota
# oczekiwane: kwota nie jest liczbą: abc
# oczekiwane: kod=1
```

**Przepis 13. Tytuł z cudzysłowem i brak pliku danych są odrzucane**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport 'Raport "tajny"' zamowienia.csv 2>&1 || echo "kod=$?"
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Raport" nie-ma.csv 2>&1 || echo "kod=$?"
test ! -e raport && echo nic-nie-zalozono
# oczekiwane: tytul nie moze zawierac cudzyslowu
# oczekiwane: brak pliku danych
# oczekiwane: nic-nie-zalozono
```

**Przepis 14. Liczby po polsku ze skryptu kontrolnego**

```bash przepis
python3 $SKILL_DIR/scripts/format-pl.py 800128.33 --jednostka zł
printf '%s\n' 1234.5 0 9876543.219 | python3 $SKILL_DIR/scripts/format-pl.py --jednostka zł
# oczekiwane: 800 128,33 zł
# oczekiwane: 1 234,50 zł
# oczekiwane: 9 876 543,22 zł
```

**Przepis 15. Budowa raportu i kontrola zrzutami**

```bash przepis-bez-uruchomienia
# powód: build pobiera importy (Plot, D3) z cdn.jsdelivr.net, a kontrola uruchamia Chromium i serwer HTTP
bash $SKILL_DIR/scripts/nowy-raport.sh raport && cd raport && observable build
node $SKILL_DIR/scripts/kontrola-raportu.mjs dist kontrola
```

Na serwerze (10.10.2026) wzorzec: budowa 9 s, kontrola 0 błędów w 375, 768 i 1280 px, zrzuty obejrzane.

**Przepis 16. Podgląd na żywo**

```bash przepis-bez-uruchomienia
# powód: uruchamia serwer HTTP i wymaga sieci przy pierwszej budowie importów
cd raport && observable preview --port 27012 --host 127.0.0.1
```

Serwer zatrzymaj po PID po pracy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `SKILL.md`
