---
name: single-file
description: "single-file zapisuje stronę WWW do jednego pliku HTML z osadzonymi obrazami, stylami i czcionkami (SingleFile 2.16 na Chrome for Testing 153): archiwum strony klienta przed zmianami, kopia strony z sesją zalogowanego użytkownika, seria adresów z pliku, archiwum ZIP całego serwisu z linkami wewnętrznymi. Paczka daje skrypt zapisu z kontrolą kodu HTTP (sam program zapisuje stronę błędu 404 z kodem 0), kontrolę samodzielności pliku, przepisy na baner cookies, ciasteczka sesji, leniwe obrazy, tryb telefonu i pułapki domyślnych ustawień (skrypty usuwane, dźwięk i wideo blokowane). Używaj zawsze, gdy trzeba zachować wygląd strony w jednym pliku, zrobić archiwum do porównania przed i po wdrożeniu albo zapisać stronę wymagającą JavaScriptu, także gdy nikt nie wymienia SingleFile. Obraz strony to shot-scraper, tekst artykułu to trafilatura."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1104
  program: single-file
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "2.16.3"
---

# single-file

`single-file` otwiera adres w Chrome bez okna, czeka na załadowanie, zapisuje stan strony po wykonaniu JavaScript i składa z niego jeden plik HTML: style, obrazy i czcionki trafiają do środka jako `data:`, odwołania do zewnętrznych zasobów znikają, a skrypty są domyślnie usuwane. Efekt otwiera się offline w dowolnej przeglądarce i wygląda jak oryginał z chwili zapisu. To zapis stanu, nie klon działającej strony: formularze i interakcje nie działają.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/single-file`, wersja 2.16.3 |
| przeglądarka | Chrome for Testing 153 z katalogu programów, dodawane `--browser-executable-path` i `--no-sandbox` |
| ekran | poprzedzaj polecenie `env -u DISPLAY` (Chrome pracuje bez okna) |
| czas | ok. 4–8 s na stronę, w tym start Chrome; seria z `--urls-file` uruchamia do 8 przeglądarek naraz |
| rozmiar | strona próbna z dwoma obrazami PNG: 1783 B; wersja samorozpakowująca ma stały narzut ok. 78 KB |
| wejście | adres `http(s)://` albo `file://`; drugi argument to nazwa pliku wynikowego |

## Przepływ pracy

1. **Zapisz z kontrolą statusu**: `bash $SKILL_DIR/scripts/zapisz-strone.sh URL strona.html`. Skrypt używa `--dump-json`, więc wie, jaki kod HTTP zwrócił serwer, i kończy się błędem przy 400 i wyżej. Sam `single-file` zapisuje stronę błędu i kończy się kodem 0.
2. **Sprawdź samodzielność**: `python3 $SKILL_DIR/scripts/sprawdz-zapis.py strona.html` wypisuje tytuł, liczbę zasobów `data:` i odwołania do zasobów zewnętrznych (kod 1, gdy jakieś zostały).
3. **Dostrój wynik**: baner cookies (`--removed-elements-selector`), leniwe obrazy (`--load-deferred-content-max-idle-time`, `--browser-wait-delay`), tryb telefonu (`--browser-mobile-emulation`), sesja (`--browser-cookies-file`). Opcje i domyślne wartości: `references/options.md`; przypadki trudne: `references/difficult-pages.md`.
4. **Wiele stron**: `--urls-file lista.txt` albo `--crawl-links` z archiwum ZIP; szczegóły w `references/series-and-archives.md`.
5. **Plik z sesją użytkownika jest poufny**: zawiera dane widoczne po zalogowaniu; zapisuj go w katalogu projektu z prawami 600, nigdy w publicznym.

## Przepisy

### Zapis strony i kontrola samodzielności

```bash przepis
cp "$SKILL_DIR"/assets/* .
python3 -m http.server 20931 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
bash "$SKILL_DIR/scripts/zapisz-strone.sh" http://127.0.0.1:20931/oferta.html oferta-zapis.html
python3 "$SKILL_DIR/scripts/sprawdz-zapis.py" oferta-zapis.html
grep -c "Treść dodana skryptem" oferta-zapis.html
# oczekiwane: status 200
# oczekiwane: osadzonych zasobów base64: 2
# oczekiwane: tytuł: Oferta pracowni
# oczekiwane: skrypty: 0
# oczekiwane: 1
```

Treść wstawiona skryptem jest w pliku, a sam skrypt został usunięty. Oba obrazy, także ten z `loading="lazy"` na końcu strony, są osadzone.

### Strona błędu zwraca kod HTTP, którego sam program nie zgłasza

```bash przepis
python3 -m http.server 20932 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
env -u DISPLAY single-file http://127.0.0.1:20932/brak.html surowy.html; echo "single-file kod=$?"
bash "$SKILL_DIR/scripts/zapisz-strone.sh" http://127.0.0.1:20932/brak.html kontrolowany.html || echo "zapisz-strone kod=$?"
# oczekiwane: single-file kod=0
# oczekiwane: statusem 404
# oczekiwane: zapisz-strone kod=1
```

### Baner cookies i blokada obrazów

```bash przepis
cp "$SKILL_DIR"/assets/* .
python3 -m http.server 20933 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
env -u DISPLAY single-file http://127.0.0.1:20933/oferta.html z-banerem.html
env -u DISPLAY single-file http://127.0.0.1:20933/oferta.html bez-banera.html --removed-elements-selector="#cookies" --block-images
echo "baner: $(grep -c 'Ta strona używa' z-banerem.html) -> $(grep -c 'Ta strona używa' bez-banera.html)"
echo "obrazy: $(grep -c 'data:image/png' z-banerem.html) -> $(grep -c 'data:image/png' bez-banera.html)"
# oczekiwane: baner: 1 -> 0
# oczekiwane: obrazy: 2 -> 0
```

### Sesja zalogowanego użytkownika przez ciasteczko

```bash przepis
cp "$SKILL_DIR"/assets/* .
printf '[{"name":"sesja","value":"anna","domain":"127.0.0.1","path":"/"}]\n' > ciastka.json
chmod 600 ciastka.json
python3 -m http.server 20934 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
env -u DISPLAY single-file http://127.0.0.1:20934/ciasteczko.html bez-sesji.html
env -u DISPLAY single-file http://127.0.0.1:20934/ciasteczko.html z-sesja.html --browser-cookies-file ciastka.json
grep -o "Brak sesji\|Zalogowano jako [a-z]*" bez-sesji.html z-sesja.html
# oczekiwane: bez-sesji.html:Brak sesji
# oczekiwane: z-sesja.html:Zalogowano jako anna
```

### Seria adresów z pliku i szablon nazwy

```bash przepis
cp "$SKILL_DIR"/assets/* .
python3 -m http.server 20935 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
mkdir wynik
printf 'http://127.0.0.1:20935/oferta.html --filename-template=oferta.html\nhttp://127.0.0.1:20935/ciasteczko.html --filename-template=telefon.html --browser-mobile-emulation\n' > lista.txt
env -u DISPLAY single-file --urls-file lista.txt --output-directory wynik --max-parallel-workers 2
ls wynik
env -u DISPLAY single-file http://127.0.0.1:20935/oferta.html --filename-template "{page-title}.html" --output-directory wynik
ls wynik
# oczekiwane: oferta.html
# oczekiwane: telefon.html
# oczekiwane: Oferta pracowni.html
```

### Serwis z linkami wewnętrznymi w jednym archiwum

```bash przepis
cp "$SKILL_DIR"/assets/* .
python3 -m http.server 20936 --bind 127.0.0.1 > /dev/null 2>&1 &
trap 'kill $! 2>/dev/null || true' EXIT
sleep 1
env -u DISPLAY single-file http://127.0.0.1:20936/indeks.html archiwum.html --crawl-links --crawl-max-depth 1 --compress-content --crawl-save-archive
unzip -l archiwum.html | grep -c "pages/[0-9]*/index.html"
# oczekiwane: 2
```

Domyślnie `--crawl-inner-links-only` zostawia linki zewnętrzne poza archiwum, więc partner nie jest pobierany; archiwum ma dwie strony.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik „zapisany”, a to strona błędu 404 | program kończy się kodem 0 niezależnie od statusu HTTP | `scripts/zapisz-strone.sh` albo `--dump-json` i odczyt `.response.status` |
| baner cookies zasłania treść | zapis oddaje stan strony wraz z banerem | `--removed-elements-selector="#cookies"` albo skrypt `--browser-script` |
| brakuje obrazów z dołu długiej strony | doczytywanie leniwych zasobów kończy się po 1500 ms bezczynności | `--load-deferred-content-max-idle-time=5000`, `--browser-wait-delay=1000` |
| brak dźwięku, wideo i skryptów w pliku | domyślnie `--block-audios`, `--block-videos`, `--block-scripts` | zapis jest archiwum wyglądu; `--block-videos=false` włącza wideo (plik rośnie) |
| `--compress-content --self-extracting-archive=false` daje plik .html, którego przeglądarka nie czyta | to archiwum ZIP pod nazwą .html | zostaw domyślne `--self-extracting-archive` (plik rozpakowuje się w przeglądarce) albo nazwij plik `.zip` |
| `--filename-template` ignorowany | podana nazwa pliku jako drugi argument ma pierwszeństwo | pomiń drugi argument albo użyj szablonu w `--urls-file` |
| zapis trwa 60 s i kończy ostrzeżeniem o `networkIdle` | strona nie milknie w sieci | `--browser-wait-until=load`, `--browser-wait-until-delay=500` |
| plik zawiera dane zalogowanego | zapis z ciasteczkami sesji | prawa 600, katalog projektu, usuń po pracy |

## Pliki paczki

- `references/options.md` — opcje pogrupowane według zadania z wartościami domyślnymi z pomocy 2.16.3; sięgnij, gdy dobierasz opcje do konkretnej strony.
- `references/difficult-pages.md` — logowanie i ciasteczka, baner, leniwe obrazy, aplikacje jednostronicowe, tryb telefonu i ciemny, ramki; sięgnij, gdy zapis domyślny nie odtwarza strony.
- `references/series-and-archives.md` — lista adresów, przeszukiwanie linków, archiwum ZIP i samorozpakowujące się, porównanie przed i po; sięgnij przy zapisie wielu stron.
- `scripts/zapisz-strone.sh` — zapis z kontrolą kodu HTTP i podsumowaniem.
- `scripts/sprawdz-zapis.py` — kontrola, że plik jest samodzielny, i zestawienie zasobów.
- `assets/oferta.html` — strona próbna z banerem cookies, leniwym obrazem i treścią dodawaną skryptem.
- `assets/oferta.css` — arkusz stylów strony próbnej, ładowany jako osobny zasób.
- `assets/logo.png` — obraz widoczny na początku strony próbnej.
- `assets/dol.png` — obraz leniwie ładowany na końcu strony próbnej.
- `assets/ciasteczko.html` — strona pokazująca ciasteczko `sesja`, do prób zapisu z sesją.
- `assets/indeks.html` — strona główna z linkiem wewnętrznym i zewnętrznym do prób przeszukiwania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `single-file` · danaco-id-1104 · plik `SKILL.md`
