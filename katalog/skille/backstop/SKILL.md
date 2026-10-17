---
name: backstop
description: "Uczy robić regresję wizualną stron tak, żeby zatrzymać zmianę psującą wygląd (BackstopJS 6.3.25): scenariusze stron i komponentów w kilku szerokościach, zrzuty sekcji z progiem 0, stany hover i klik, zamrożenie daty i losowości, test stabilności przed wzorcem, trójpanel wzorzec-nowy-różnica do obejrzenia, zatwierdzanie i reset wzorców, raport JUnit i JSON dla CI, porównanie dwóch adresów przez referenceUrl. Rozstrzyga, kiedy backstop, a kiedy playwright z odiff. Używaj zawsze, gdy pada: czy po zmianie CSS coś się przesunęło, regresja wizualna przed wdrożeniem lub scaleniem, porównaj wygląd na telefonie i komputerze, kontrola wyglądu w CI, zatwierdź nowy wygląd — także gdy nie wymieniono BackstopJS."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie backstop; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1004
  program: backstop
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "6.3.25"
---

# backstop — regresja wizualna, która zatrzymuje zmianę psującą wygląd

BackstopJS robi zrzuty scenariuszy (adres, szerokości, opcjonalnie selektory sekcji) i porównuje je z wzorcem
zatwierdzonym wcześniej. Odpowiada na pytanie, którego nie zada test funkcjonalny: czy strona nadal wygląda tak,
jak zatwierdzono. Konfiguracja jest deklaratywna (`backstop.json`), bez pisania testów.

Model zwykle robi tu cztery rzeczy źle: zrzuca tylko całą stronę (zmiana komponentu mieści się w progu), podnosi próg
zamiast usunąć szum, zatwierdza różnice bez oglądania i nie sprawdza, czy konfiguracja jest stabilna. Ta paczka
uczy odwrotnie: komponent osobno z progiem 0, szum usuwany u źródła, każda różnica obejrzana, trzy przebiegi zielone
przed pierwszym wzorcem.

## Backstop czy playwright z odiff

| Sytuacja | Narzędzie |
|---|---|
| wiele stron i scenariuszy, raport HTML do zatwierdzania przez człowieka, kontrola w CI, porównanie dwóch adresów | **backstop** |
| jedna strona w pętli pracy agenta, zrzut w 3 szerokościach z pomiarem kontrastu i przepełnień | `playwright` (`ocena-wizualna.mjs --wzorzec`, w środku `odiff`) |
| asercja przy komponencie w teście E2E | `playwright` (`toHaveScreenshot`) |
| dwa gotowe pliki lub katalogi PNG | `odiff` |
| ramka zmiany i klasa różnicy dla pary zrzutów | `python-ocena` (`regresja-wizualna.py`) |

Pełne drzewo decyzji i zazębienie z `danaco-quality-check` (kod przed scaleniem, wygląd po kodzie, obie kontrole kodem 0):
`references/wybor-narzedzia.md`.

## Pętla pracy

1. Spis stron, komponentów i treści zmiennych; szerokości z punktów przełamania CSS.
2. `scripts/generuj-konfiguracje.py` buduje config i haki stabilizujące (zamrożona data i losowość, wyłączone animacje, odrzucone żądania zewnętrzne).
3. `scripts/stabilnosc.sh backstop.json 3`: wzorce plus 3 testy bez zmian, wszystkie zielone. Czerwony przebieg to szum do usunięcia, nie próg do podniesienia.
4. Obejrzyj wzorce (Read): pusta strona, 404 albo brak fontu to wzorzec zatwierdzający usterkę.
5. Po zmianie kodu: `scripts/kontrola-backstop.sh backstop.json`. Kod 0 kończy; kod 1 prowadzi do kroku 6.
6. `scripts/trojpanel.sh backstop.json` składa wzorzec, nowy zrzut i różnicę w jeden obraz; obejrzyj go (Read), sprawdź wymiary.
7. Usterka: napraw i wróć do 5. Zmiana zamierzona: `kontrola-backstop.sh backstop.json --zatwierdz --filtr ETYKIETA`, osobny commit wzorców.
8. Raport: `zrzuty=N zgodne=M różne=K`, zatwierdzone wzorce z uzasadnieniem, czego zestaw nie pokrywa.

## Progi w skrócie

Komponent zrzucony selektorem: 0. Cała strona ze stałą treścią: 0,05–0,1; z treścią zmienną: do 1. Powyżej 5 tylko z pisemną decyzją.
Dowód: zmiana promienia przycisku 6 na 10 px dała w sekcji `.karty` 0,07–0,11% (błąd przy progu 0), a w całej stronie
test z progiem 0,1 przeszedł. Klasy różnic i lista kontrolna: `references/kryteria-jakosci.md`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `backstop` → nakładka `/danaco-nexus/danaco-programs/bin/backstop` (node + `backstopjs`) |
| wersja | 6.3.25, silnik `puppeteer` |
| przeglądarka | nakładka ustawia `PUPPETEER_EXECUTABLE_PATH` na Chrome for Testing; w configu `engineOptions.args: ["--no-sandbox", "--disable-dev-shm-usage"]` |
| środowisko | uruchamiaj `env -u DISPLAY backstop …` (zmienna DISPLAY wskazuje wspólny ekran, który bywa zawieszony) |
| adresy | bezwzględne: `file:///…` (bez serwera) albo `http://127.0.0.1:PORT/…` |
| kody wyjścia | `test`: 0 zgodne, 1 różnice albo brak wzorców |
| czas | 4 zrzuty (2 scenariusze × 2 szerokości) 12–26 s na obciążonym serwerze |

## Polecenia i opcje (z `backstop --help`)

| Polecenie | Działanie |
|---|---|
| `reference` | tworzy wzorce; **usuwa wszystkie dotychczasowe** (z `-i` zostawia niepasujące do filtra) |
| `test` | nowe zrzuty i porównanie z wzorcami; raporty według pola `report` |
| `approve` | kopiuje zrzuty ostatniego testu do wzorców (zatwierdzenie zmiany) |
| `init` | szablon `backstop.json` i haków w katalogu bieżącym — nadpisuje istniejący config |
| `openReport` | otwiera raport HTML w przeglądarce — na serwerze bez sensu, czytaj `ci_report`/`json_report` |
| `--config=PLIK` | config inny niż `./backstop.json` |
| `--filter=REGEX` | tylko scenariusze o pasującej etykiecie (`test`, `reference`, `approve`) |

Najważniejsze pola configu: `viewports`, `scenarios[]` (`url`, `selectors`, `hideSelectors`,
`removeSelectors`, `delay`, `readySelector`, `misMatchThreshold`, `requireSameDimensions`,
`clickSelector`, `hoverSelector`), `onBeforeScript`, `onReadyScript`, `paths`, `report`
(`"CI"` → `xunit.xml`, `"json"` → `jsonReport.json`; na serwerze nie używaj `"browser"`),
`asyncCaptureLimit` (na wspólnym serwerze 2).

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada stronę ofertową (z datą, losowym licznikiem i animacją),
hak `onReady.js` i `backstop.json` z dwoma scenariuszami: cała strona (próg 0,1%) i sekcja `.karty`
(próg 0), szerokości 375 i 1280 px. `scripts/kontrola-backstop.sh` uruchamia test i streszcza
`jsonReport.json`.

### Wzorzec i test bez zmian

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1; echo "reference=$?"
ls wzorce | sort
bash "$SKILL_DIR/scripts/kontrola-backstop.sh" backstop.json
# oczekiwane: reference=0
# oczekiwane: oferta_oferta_karty_0_karty_1_desktop.png
# oczekiwane: KONTROLA BACKSTOP: zrzuty=4 zgodne=4 różne=0 (kod backstop 0)
```

Nazwa wzorca koduje identyfikator, etykietę scenariusza, selektor (`document` = cała strona)
i szerokość. Datę i licznik zamraża `onBefore.js`, animację wyłącza `onReady.js`. Samo `hideSelectors`
nie wystarcza: ukryty licznik zachowuje szerokość, więc inna liczba cyfr przesuwa wyśrodkowaną stopkę.

### Regresja promienia przycisku

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1
sed -i 's/border-radius:6px/border-radius:10px/' strona/styl.css
bash "$SKILL_DIR/scripts/kontrola-backstop.sh" backstop.json > kontrola.txt || echo "kod=$?"
cat kontrola.txt; ls wyniki/ci_report
# oczekiwane: zgodne=2 różne=2 (kod backstop 1)
# oczekiwane: oferta_karty [desktop] .karty
# oczekiwane: failed_diff_oferta_oferta_karty_0_karty_1_desktop.png
# oczekiwane: xunit.xml
# oczekiwane: kod=1
```

Zmiana promienia przekroczyła próg 0 w zrzucie sekcji, a w zrzucie całej strony zmieściła się
w progu 0,1% — komponenty, które mają być pilnowane czule, zrzucaj selektorem. Obejrzyj obraz
`failed_diff_*.png` przed decyzją.

### Zatwierdzenie zmiany i filtr scenariusza

```bash przepis
# limit: 500
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1
sed -i 's/border-radius:6px/border-radius:10px/' strona/styl.css
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t1.txt 2>&1 || echo "przed=$?"
env -u DISPLAY backstop approve --config=backstop.json --filter=karty > zatw.txt 2>&1; echo "approve=$?"
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t2.txt 2>&1; echo "po=$?"
sed 's/\x1b\[[0-9;]*m//g' t2.txt | grep -E 'Passed|Failed'
# oczekiwane: przed=1
# oczekiwane: approve=0
# oczekiwane: po=0
# oczekiwane: 2 Passed
# oczekiwane: 0 Failed
```

`approve` po przeglądzie różnic czyni nowy wygląd wzorcem; kolejny test bez zmian jest zielony.

### Raport JUnit dla CI

```bash przepis
# limit: 400
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json --filter=karty > ref.txt 2>&1
env -u DISPLAY nice -n 10 backstop test --config=backstop.json --filter=karty > t.txt 2>&1; echo "kod=$?"
python3 -c 'import xml.etree.ElementTree as E; r=E.parse("wyniki/ci_report/xunit.xml").getroot(); s=r if r.tag=="testsuite" else r[0]; print("testy", s.get("tests"), "bledy", s.get("failures"))'
# oczekiwane: kod=0
# oczekiwane: testy 2 bledy 0
```

Kod wyjścia czytaj bezpośrednio, nie przez potok (`backstop test | tail` zwraca kod `tail`).

### Generator, stabilność i stan hover

```bash przepis
# limit: 700
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
sed -i 's/^\.stopka{/.przycisk:hover{background:#e0662a}\n.stopka{/' strona/styl.css
python3 "$SKILL_DIR/scripts/generuj-konfiguracje.py" --katalog . --id oferta --szerokosci 375,1280 --ukryj '' \
  --adres "oferta|file://$PWD/strona/index.html|.karty" \
  --adres "przycisk|file://$PWD/strona/index.html|.karta:first-child||hover:.karta:first-child .przycisk"
bash "$SKILL_DIR/scripts/stabilnosc.sh" backstop.json 2
ls wzorce | grep -c hover
# oczekiwane: scenariuszy 3, szerokości 2, zrzutów 6
# oczekiwane: STABILNA: 2 z 2 przebiegów zielonych
# oczekiwane: 2
```

Data i losowy licznik nie są ukryte (`--ukryj ''`): zamraża je `onBefore.js`. Wzorzec stanu `*_hover_*` obejrzyj
(Read): przycisk ma mieć kolor pomarańczowy, inaczej hak nie wykonał najechania.

### Porównanie dwóch adresów i trójpanel

```bash przepis
# limit: 700
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
cp -r strona strona-b && sed -i 's/border-radius:6px/border-radius:10px/' strona-b/styl.css
python3 "$SKILL_DIR/scripts/generuj-konfiguracje.py" --katalog . --id oferta --szerokosci 375,1280 \
  --adres "oferta|file://$PWD/strona-b/index.html|.karty|file://$PWD/strona/index.html" > /dev/null
env -u DISPLAY nice -n 10 backstop reference --config=backstop.json > ref.txt 2>&1
bash "$SKILL_DIR/scripts/kontrola-backstop.sh" backstop.json > kontrola.txt || echo "kod=$?"
cat kontrola.txt
bash "$SKILL_DIR/scripts/trojpanel.sh" backstop.json
# oczekiwane: zgodne=2 różne=2
# oczekiwane: oferta_sekcje [telefon] .karty
# oczekiwane: trójpanele: 2
# oczekiwane: kod=1
```

Wzorce powstały z adresu `strona`, test z adresu `strona-b` (`referenceUrl`). Zrzut całej strony zmieścił się w progu 0,1,
sekcja z progiem 0 wykryła zmianę. Obrazy `wyniki/trojpanele/*.png` obejrzyj (Read).

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| test czerwony bez zmian w kodzie | data, licznik, animacja, fonty | `hideSelectors`, `onReady.js`, 3 zielone przebiegi przed uznaniem konfiguracji (`references/stabilizacja-i-progi.md`) |
| różnice w całym tekście | wzorzec z innego komputera lub obrazu CI | twórz wzorce tam, gdzie działa test |
| `reference` skasował wzorce innych scenariuszy | `reference` czyści katalog wzorców | `--filter` z `-i` albo `approve` po teście |
| `init` zamazał config | `init` nadpisuje pliki w katalogu bieżącym | uruchamiaj w pustym katalogu |
| zawieszenie albo próba otwarcia przeglądarki | `report: ["browser"]` z `init`, zmienna DISPLAY | `report: ["CI", "json"]`, `env -u DISPLAY` |
| zmiana komponentu niewykryta | zrzut całej strony z progiem > 0 | scenariusz z `selectors` i progiem 0 |
| test kończy się błędem braku plików | brak wzorców | najpierw `reference` |
| stan hover lub klik niewidoczny w zrzucie | własny `onReadyScript` zastępuje domyślny hak i nie obsługuje stanów | `assets/onReady-stabilizacja.js`, obejrzeć wzorzec stanu |
| zatwierdzone różnice, których nikt nie obejrzał | `approve` bez trójpanelu | `scripts/trojpanel.sh` i Read przed każdym `approve` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wybor-narzedzia.md](references/wybor-narzedzia.md) | zanim założysz kontrolę: backstop czy playwright z odiff, zazębienie z kontrolą i python-ocena |
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | od zlecenia do raportu: kolejność kroków, redesign, decyzje, które agent podejmuje źle |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | dobór progów, klasy różnic, pokrycie zestawu, lista kontrolna przed oddaniem |
| [references/konfiguracja-scenariuszy.md](references/konfiguracja-scenariuszy.md) | edycja `backstop.json` ręcznie: stany, `referenceUrl`, `expect`, mock API, tryb ciemny, pułapka haka onReady |
| [references/stabilizacja-i-progi.md](references/stabilizacja-i-progi.md) | test bywa niestabilny, haki logowania i blokady reklam, zasady wzorców |
| [references/ci-i-zatwierdzanie.md](references/ci-i-zatwierdzanie.md) | potok CI, co w repozytorium, zatwierdzanie i reset wzorców |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | przed oddaniem wyniku i gdy kusi, żeby uciszyć czerwony test |
| [references/diagnoza.md](references/diagnoza.md) | objaw, przyczyna, naprawa: zawieszenia, brak wzorców, zielone przy zmianie |
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | strona próbna z datą, licznikiem i animacją oraz wzorcowy config do nauki i prób działania |
| [scripts/generuj-konfiguracje.py](scripts/generuj-konfiguracje.py) | start konfiguracji dla prawdziwej witryny: adresy, sekcje, stany, adres referencyjny |
| [scripts/stabilnosc.sh](scripts/stabilnosc.sh) | po konfiguracji i przed pierwszym zatwierdzeniem wzorców: N testów bez zmian |
| [scripts/kontrola-backstop.sh](scripts/kontrola-backstop.sh) | test z prawdziwym kodem wyjścia i podsumowaniem różnic; `--zatwierdz` po przeglądzie |
| [scripts/trojpanel.sh](scripts/trojpanel.sh) | gdy test jest czerwony: obraz wzorzec, nowy, różnica do obejrzenia |
| [assets/onBefore-stabilizacja.js](assets/onBefore-stabilizacja.js) | hak zamrażający datę i losowość oraz odrzucający żądania zewnętrzne |
| [assets/onReady-stabilizacja.js](assets/onReady-stabilizacja.js) | hak wyłączający animacje, czekający na fonty i obrazy, obsługujący hover i klik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `SKILL.md`
