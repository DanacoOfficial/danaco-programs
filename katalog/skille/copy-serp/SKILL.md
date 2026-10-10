---
name: copy-serp
description: "copy-serp mierzy title i meta description w pikselach tak jak wynik wyszukiwania Google (metryki Arial, limity 600 i 580 px dla title, 920 i 680 px dla opisu), pokazuje miejsce obcięcia na komputerze i telefonie, kontroluje frazę kluczową, długość, wezwanie do działania i duplikaty oraz zapisuje podgląd wyniku w HTML. Dane bierze z argumentów, adresu URL, pliku CSV albo listy wariantów. Używaj zawsze, gdy pada: czy title się utnie, podgląd w Google, ile znaków ma mieć meta description, audyt title i opisów serwisu, porównaj warianty tytułu, także gdy nikt nie wspomina o pikselach."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1070
  program: copy-serp
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-serp

Google obcina wynik według szerokości w pikselach, nie według liczby znaków: 60 znaków z literami `m` i `w` bywa za długie, a 65 z `i` i `l` mieści się. Program liczy szerokość metrykami Liberation Sans (zgodne z Arialem, którego używa Google): title 20 px z limitem 600 px (komputer) i 580 px (telefon, jeden wiersz), opis 14 px z limitem 920 px (komputer, dwa wiersze) i 680 px (telefon). To przybliżenia narzędzi SEO: Google nie publikuje limitów i może przepisać title albo dobrać własny fragment strony.

Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/serp.py`, nakładka `copy-serp`, Python środowiska `warsztat-copy` (fonttools, lxml). Praca na argumentach, pliku CSV i listach wariantów jest offline; `--url` wymaga dostępu do podanego adresu.

## Opcje (sprawdzone w `copy-serp --help`)

| Opcja | Działanie |
|---|---|
| `--title`, `--meta` | tekst do pomiaru; można podać tylko jedno z nich |
| `--fraza` | fraza kluczowa: pozycja w title (ostrzeżenie, gdy dalej niż 30. znak) i obecność w opisie |
| `--url-strony` | adres do podglądu (okruszki nad tytułem) |
| `--html plik.html` | podgląd wyniku wyszukiwania, komputer i telefon, z miarą w pikselach |
| `--url ADRES` | pobiera title i meta description ze strony i mierzy je |
| `--csv plik.csv` | kolumny `url,title,description` (albo `meta_desc`); wykrywa duplikaty title |
| `--warianty plik.txt` | wiele wariantów title, jeden w wierszu, z miarą każdego |
| `--json` | wynik maszynowy: obiekt `{url, analiza: {title, meta}}` (dla `--csv` i `--warianty` lista takich obiektów), w polach `px`, `znakow`, `komputer`/`telefon` z `limit_px`, `zapas_px`, `uciety`, `widoczny`, oraz `uwagi` |

## Przepływ pracy

1. Zmierz bieżący title i opis (`--url` albo `--title`/`--meta`). Zapas (`zapas_px`) ujemny oznacza obcięcie.
2. Napisz trzy warianty title różniące się obietnicą (nie samą długością) i porównaj je przez `--warianty`. Wybierz ten, który mieści się w 580 px (telefon) i ma frazę na początku.
3. Opis pisz tak, by fraza i wezwanie do działania były przed 680 px. Wszystko za granicą telefonu bywa niewidoczne dla większości odbiorców.
4. Dla całego serwisu użyj `--csv` i popraw w kolejności: duplikaty title, ucięte title stron z ruchem, brakujące opisy, opisy bez wezwania do działania, opisy bez frazy.
5. Podgląd HTML (`--html`) wyślij klientowi do akceptacji: pokazuje ucięcie tak, jak je zobaczy użytkownik.

## Przepisy

### Porównanie wariantów title

```bash przepis
printf 'Ekspres do kawy Aroma 3000 – espresso w 30 s | Kawa i Spółka\nEkspres do kawy Aroma 3000: cichy, 15 barów, młynek | Kawa i Spółka\nCichy ekspres do kawy z młynkiem – Aroma 3000\n' > tytuly.txt
copy-serp --warianty tytuly.txt --fraza "ekspres do kawy" | grep -E "^title|uwaga"
# oczekiwane: title: 60 zn., 575 px
# oczekiwane: UCIĘTY (-33 px)
# oczekiwane: title: 45 zn., 441 px
```

Wariant drugi (67 znaków, 633 px) jest ucięty na obu urządzeniach: marka na końcu spada za granicę. Wariant pierwszy mieści się z zapasem 25 px na komputerze i tylko 5 px na telefonie, więc każda zmiana na dłuższą wymaga ponownego pomiaru.

### Opis przed obcięciem i podgląd HTML

```bash przepis
copy-serp --title "Ekspres do kawy Aroma 3000 – espresso w 30 s | Kawa i Spółka" --meta "Ekspres do kawy Aroma 3000: espresso w 30 s, spienianie jednym przyciskiem. Sprawdź cenę — dostawa jutro. 15 barów, 2 lata gwarancji." --fraza "ekspres do kawy" --url-strony https://kawa.pl/ekspresy/aroma-3000 --html podglad.html
grep -c 'class="tytul"' podglad.html
# oczekiwane: meta: 133 zn., 868 px
# oczekiwane: telefon 680 px: UCIĘTY
# oczekiwane: 2
```

Opis mieści się na komputerze z zapasem 52 px. Na telefonie ucina się po „Sprawdź cenę — dostawa”, więc fraza i wezwanie do działania są widoczne wszędzie. Wersja pierwotna tego opisu (168 znaków, 1075 px, bez frazy) była ucięta już po „Sprawdź cenę i”.

### Audyt serwisu z pliku CSV

```bash przepis
printf 'url,title,description\nhttps://kawa.pl/ekspresy,Ekspres do kawy,Krótki opis\nhttps://kawa.pl/ekspresy/aroma-3000,Ekspres do kawy,Aroma 3000 parzy espresso w 30 s i spienia mleko. Sprawdź cenę i zamów z dostawą jutro.\nhttps://kawa.pl/poradnik,Jak odkamienić ekspres do kawy – 4 sposoby i kiedy je stosować | Kawa i Spółka,Odkamienianie ekspresu co 3 miesiące chroni grzałkę. Zobacz kroki z octem i środkiem do odkamieniania oraz błędy do uniknięcia.\n' > strony.csv
copy-serp --csv strony.csv --fraza "ekspres do kawy" | grep "uwaga"
copy-serp --csv strony.csv --fraza "ekspres do kawy" --json > wynik.json
python3 "$SKILL_DIR/scripts/streszczenie-json.py" wynik.json
# oczekiwane: zduplikowany title na 2 stronach
# oczekiwane: opis krótszy niż 70 znaków
# oczekiwane: title krótszy niż 30 znaków
# oczekiwane: https://kawa.pl/poradnik	721	komputer+telefon
```

Plik z `advertools crawl` zamień na CSV o kolumnach `url,title,description` (kolumnę `meta_desc` program rozpoznaje sam). Python środowiska SEO ma pandas, systemowy `python3` go nie ma.

### Pomiar strony pod adresem

```bash przepis
cp "$SKILL_DIR/assets/strona-sklepu.html" .
timeout 40 jwebserver -d "$PWD" -p 20861 -o none > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 3
copy-serp --url http://127.0.0.1:20861/strona-sklepu.html --json > wynik.json
python3 -c "import json; a = json.load(open('wynik.json'))['analiza']; print('title px', a['title']['px'], 'meta px', a['meta']['px'])"
# oczekiwane: title px 575 meta px 868
```

Ten sam wzorzec działa dla stron na serwerze produkcyjnym. Strona, której title powstaje dopiero w JavaScripcie, ma w HTML pusty title: zmierz ją przez `--title` z wartością odczytaną w przeglądarce.

## Reguły, które dają wynik

- Fraza na początku title, potem korzyść albo wyróżnik, marka na końcu po `|` lub `–`. Szczegóły i wzorce: `references/zasady-title-i-opisu.md`.
- Każdy title w serwisie inny. Duplikaty zdradzają szablon, nie treść.
- Konkret zamiast przymiotników (15 barów, 30 s), bez upychania fraz.
- Title zgodny z H1 i treścią strony. Google przepisuje title, który z nimi nie pasuje, nawet gdy mieści się w limicie.

## Granice

Program nie zna pozycji, ruchu ani liczby wyszukiwań (do tego dane własnej witryny w Search Console), nie ocenia merytorycznie tekstu (to `copy-analiza`, `copy-styl`) i nie sprawdza claimów (`copy-claimy`). Pisanie samych nagłówków H1 wspiera `copy-naglowki`.

## Pliki paczki

- `references/zasady-title-i-opisu.md`: zasady budowy title i opisu, wzorce według typu strony, przykłady przed i po; czytaj przed napisaniem wariantów.
- `references/audyt-serwisu.md`: przepływ audytu dużego serwisu (crawl, CSV, priorytety, raport dla klienta); czytaj przy więcej niż kilkunastu stronach.
- `assets/strona-sklepu.html`: strona z title i opisem do pomiaru przez `--url`.
- `scripts/streszczenie-json.py`: skrót wyniku `--json` do tabeli (adres, px, ucięcia, uwagi); używaj przy dużym CSV.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-serp` · danaco-id-1070 · plik `SKILL.md`
