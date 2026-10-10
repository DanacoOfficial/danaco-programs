---
name: chrome
description: "Uruchamia Chrome for Testing 153 bez okna z wiersza poleceń: zrzut strony PNG w zadanym rozmiarze i skali, PDF strony, DOM po wykonaniu JavaScript (z czasem wirtualnym dla treści dociąganej skryptem) oraz przeglądarka z portem zdalnego debugowania dla lighthouse, pa11y, axe i puppeteer. Używaj zawsze, gdy zadanie brzmi: zrzut albo PDF strony bez pisania skryptu, sprawdź, co strona pokazuje po wykonaniu JS, podaj ścieżkę przeglądarki narzędziu (CHROME_PATH), otwórz Chrome z DevTools Protocol, także gdy użytkownik mówi tylko o przeglądarce na serwerze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1065
  program: chrome
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "153.0.8010.36"
---

# chrome — Chrome for Testing bez okna

`chrome` to dowiązanie do binarki Chrome for Testing 153.0.8010.36
(`/danaco-nexus/danaco-programs/web/chrome/program/linux-153.0.8010.36/chrome-linux64/chrome`).
To wersja przeznaczona do automatyzacji: bez automatycznych aktualizacji, ta sama, której używają
`lighthouse`, `pa11y`, `axe` i `puppeteer-node` (ścieżkę podaje się im w `CHROME_PATH`
albo `executablePath`). Na serwerze działa wyłącznie w trybie bez okna.

## Kiedy chrome, a kiedy inny program

- **chrome** — jeden zrzut, PDF albo DOM strony jednym poleceniem; przeglądarka dla innych narzędzi.
- **shot-scraper** — kadr po selektorze CSS, serie z YAML, czekanie na stan strony, wartość z JS.
- **puppeteer-node**, **playwright-mcp** — sterowanie krokami (klikanie, formularze, logowanie).
- **chrome-debug** — Chrome z portem DevTools dla agentów i narzędzi MCP.
- **lighthouse** — audyt wydajności, dostępności i SEO z wynikiem liczbowym.

## Zasady pracy

1. **Zawsze `--headless=new`, a przy ustawionym `DISPLAY` uruchamiaj przez `env -u DISPLAY`.**
   Inaczej Chrome próbuje otworzyć okno na serwerze X i kończy się błędem albo zostaje w tle.
2. **`--no-sandbox` jest konieczne pod rootem** (sudo, usługi); na zwykłym koncie piaskownica działa,
   ale w skryptach dla wielu kont podawaj opcję zawsze, żeby wynik nie zależał od użytkownika.
3. **Treść dociągana skryptem wymaga `--virtual-time-budget=MS`.** `--dump-dom` i `--screenshot`
   zapisują stan zaraz po załadowaniu; element dodany po 1,5 s pojawi się dopiero z budżetem czasu.
4. **Krótki `TMPDIR`.** Przy ścieżce katalogu tymczasowego dłuższej niż około 100 znaków Chrome pada
   (kod 134, `Socket path too long`); dla jednego wywołania ustaw `TMPDIR=/tmp`.
5. **O sukcesie świadczy plik**, nie stderr: komunikaty `dbus … NetworkManager` są nieszkodliwe,
   a poprawny zapis kończy wiersz `… bytes written to file …`.

## Przepisy

Zrzut w rozmiarze telefonu z podwójną gęstością i DOM po wykonaniu JavaScript:

```bash przepis
printf '<html lang="pl"><body><h1>Zażółć</h1><script>document.body.insertAdjacentHTML("beforeend","<p id=js>z JS</p>")</script></body></html>\n' > strona.html
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu --window-size=390,844 --force-device-scale-factor=2 --screenshot=telefon.png "file://$PWD/strona.html" 2>/dev/null
python3 -c 'import struct; print("telefon", *struct.unpack(">II", open("telefon.png", "rb").read(24)[16:24]))'
env -u DISPLAY chrome --headless=new --no-sandbox --dump-dom "file://$PWD/strona.html" 2>/dev/null | grep -o '<p id="js">z JS</p>'
# oczekiwane: telefon 780 1688
# oczekiwane: <p id="js">z JS</p>
```

Treść dodana po czasie: bez budżetu czasu jej nie ma, z `--virtual-time-budget` jest:

```bash przepis
printf '<html><body><script>setTimeout(() => document.body.insertAdjacentHTML("beforeend", "<p id=pozno>pozno</p>"), 1500)</script></body></html>\n' > pozno.html
env -u DISPLAY chrome --headless=new --no-sandbox --dump-dom "file://$PWD/pozno.html" 2>/dev/null > bez.html
env -u DISPLAY chrome --headless=new --no-sandbox --virtual-time-budget=3000 --dump-dom "file://$PWD/pozno.html" 2>/dev/null > z.html
echo "bez budżetu: $(grep -c 'id="pozno"' bez.html || true), z budżetem: $(grep -c 'id="pozno"' z.html)"
# oczekiwane: bez budżetu: 0, z budżetem: 1
```

PDF bez nagłówka i stopki przeglądarki oraz port zdalnego debugowania na wolnym porcie:

```bash przepis
printf '<html lang="pl"><body><h1>Oferta</h1></body></html>\n' > oferta.html
env -u DISPLAY chrome --headless=new --no-sandbox --no-pdf-header-footer --print-to-pdf=oferta.pdf "file://$PWD/oferta.html" 2>&1 | grep -o 'bytes written to file'
head -c 5 oferta.pdf; echo
env -u DISPLAY chrome --headless=new --no-sandbox --remote-debugging-port=0 --user-data-dir="$PWD/profil" about:blank > devtools.log 2>&1 & CHROME=$!
trap 'kill $CHROME' EXIT; sleep 3
grep -o 'DevTools listening on ws://127.0.0.1:[0-9]*' devtools.log
# oczekiwane: bytes written to file
# oczekiwane: %PDF-
# oczekiwane: DevTools listening on ws://127.0.0.1:
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `--headless=new`, `--no-sandbox`, `--disable-gpu` | tryb bez okna na serwerze |
| `--screenshot[=PLIK]`, `--window-size=S,W` | zrzut okna (nie całej strony) w zadanym rozmiarze |
| `--force-device-scale-factor=2` | gęstość pikseli jak na ekranach retina |
| `--print-to-pdf[=PLIK]`, `--no-pdf-header-footer` | PDF ze stylami druku, bez daty i adresu w marginesach |
| `--dump-dom` | DOM po wykonaniu skryptów na stdout |
| `--virtual-time-budget=MS` | przyspieszony czas strony przed zapisem |
| `--remote-debugging-port=N`, `--user-data-dir=KATALOG` | DevTools Protocol (0 = wolny port), osobny profil |
| `--lang=pl-PL`, `--user-agent=…` | język i nagłówek przeglądarki |

## Pułapki

- `--screenshot` zapisuje tylko okno o rozmiarze `--window-size`, nie całą stronę; całą stronę
  i element po selektorze zrobi `shot-scraper`.
- Bez `--user-data-dir` każde uruchomienie tworzy profil tymczasowy w `TMPDIR`; przy długich
  sesjach z portem debugowania podaj własny katalog i usuń go po pracy.
- Proces z `--remote-debugging-port` zostaje w tle do czasu `kill`; port słucha tylko na 127.0.0.1.
- PDF używa stylów `@media print`; tła i kolory sekcji wymagają w CSS
  `print-color-adjust: exact`.

## Weryfikacja wyniku

Plik wynikowy istnieje i ma oczekiwane wymiary (PNG) albo nagłówek `%PDF-`, DOM zawiera elementy
dodawane skryptem, a proces z portem debugowania jest zakończony po pracy.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym `SKILL.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome` · danaco-id-1065 · plik `SKILL.md`
