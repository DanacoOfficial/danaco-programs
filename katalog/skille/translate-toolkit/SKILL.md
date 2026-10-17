---
name: translate-toolkit
description: "translate-toolkit (Translate Toolkit 3.20.0) to zestaw kilkudziesięciu konwerterów i kontroli plików tłumaczeń wywoływanych przez dyspozytor translate-toolkit POLECENIE: JSON, YAML, properties, HTML, Markdown, CSV i XLIFF do PO i z powrotem, aktualizacja tłumaczeń po zmianie źródła (pot2po), statystyki postępu (pocount) i kontrola jakości (pofilter: zmienne, interpunkcja, fuzzy, liczba form mnogich dla polskiego). Używaj zawsze, gdy pada: pliki i18n JSON do tłumacza i z powrotem, ile zostało do przetłumaczenia, sprawdź jakość tłumaczeń przed wydaniem, arkusz CSV dla tłumacza, XLIFF z biura tłumaczeń, nowe klucze w aplikacji. Samo tłumaczenie treści to translateLocally, madlad lub eurollm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0460
  program: translate-toolkit
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.20.0"
---

# translate-toolkit

Format PO jest wspólnym mianownikiem: plik źródłowy z aplikacji (JSON, YAML, properties) zamieniasz
na PO, tłumacz pracuje w PO, CSV albo XLIFF, a wynik wraca do formatu aplikacji z szablonem
źródła. Narzędzia nie tłumaczą — przenoszą i kontrolują istniejące tłumaczenia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `translate-toolkit POLECENIE …` → `…/web/python-web/srodowisko/bin/POLECENIE` |
| wersja | Translate Toolkit 3.20.0 |
| lista poleceń | `translate-toolkit` bez argumentów (74 polecenia) |
| własne opcje | brak — `translate-toolkit --version` kończy się `Nieznane polecenie`, kod 2; wersja: `translate-toolkit pocount --version` |

Kiedy co innego: tłumaczenie maszynowe treści — `translateLocally`, `madlad`, `eurollm`;
wyciąganie kluczy `t()` z kodu React — `i18next-cli`; gettext w aplikacji Pythona — `pybabel`;
kompilacja `.mo` i kontrola składni — `msgfmt -c`.

## Najważniejsze polecenia

| Polecenie | Działanie |
|---|---|
| `json2po`, `yaml2po`, `prop2po`, `html2po`, `md2po`, `csv2po`, `xliff2po` | format do PO (bez `-t`: szablon POT) |
| `po2json -t en.json`, `po2yaml -t`, `po2prop -t`, `po2html -t`, `po2md -t` | PO z powrotem do formatu aplikacji według szablonu |
| `po2csv`, `po2xliff` | PO dla tłumacza w arkuszu albo narzędziu CAT |
| `pot2po -t stary.po nowy.pot nowy.po` | aktualizacja tłumaczeń po zmianie źródła |
| `pocount [--csv] [--incomplete]` | statystyki: przetłumaczone, fuzzy, brakujące, słowa |
| `pofilter [--gnome] [-t test] [--language=pl]` | kontrola jakości: komentarze `# (pofilter)` przy problemach |
| `pomerge`, `pogrep`, `poterminology` | łączenie, wyszukiwanie, słownik terminów |

## Przepisy

### JSON aplikacji do PO i z powrotem

```bash przepis
echo '{"hello":"Hello","bye":"Goodbye","files":"{{count}} files"}' > en.json
translate-toolkit json2po en.json en.pot > /dev/null
python3 -c "import sys; s=open('en.pot').read(); open('pl.po','w').write(s.replace('msgid \"Hello\"\nmsgstr \"\"', 'msgid \"Hello\"\nmsgstr \"Cześć\"'))"
translate-toolkit po2json -t en.json pl.po pl.json > /dev/null; cat pl.json
translate-toolkit po2json --removeuntranslated -t en.json pl.po pl-tylko.json > /dev/null; cat pl-tylko.json
# oczekiwane: "hello": "Cześć",
# oczekiwane: "bye": "Goodbye",
# oczekiwane: {
```

`po2json` wstawia tekst źródłowy w miejsce brakujących tłumaczeń — aplikacja pokaże angielski.
`--removeuntranslated` usuwa je (biblioteka i18n użyje wtedy języka zapasowego). Wpisy fuzzy są
domyślnie pomijane (`--nofuzzy`); `--fuzzy` je dołącza.

### Kontrola jakości przed wydaniem

```bash przepis
cp $SKILL_DIR/assets/kontrola-pl.po pl.po
translate-toolkit pofilter --gnome pl.po 2>/dev/null | grep -o '(pofilter) [a-z]*' | sort -u
# oczekiwane: (pofilter) endpunc
# oczekiwane: (pofilter) isfuzzy
# oczekiwane: (pofilter) printf
# oczekiwane: (pofilter) untranslated
```

Plik próbny `assets/kontrola-pl.po` zawiera cztery typowe błędy. `printf` wyłapuje zmienioną zmienną (`%(imie)s` zamiast `%(name)s` — aplikacja się wywróci),
`endpunc` inną interpunkcję na końcu. Komentarze trafiają do kopii pliku PO, więc tłumacz widzi je
w swoim edytorze.

### Liczba form mnogich dla polskiego

```bash przepis
printf 'msgid ""\nmsgstr ""\n"Language: pl\\n"\n"Plural-Forms: nplurals=2; plural=(n != 1);\\n"\n\nmsgid "%%d file"\nmsgid_plural "%%d files"\nmsgstr[0] "%%d plik"\nmsgstr[1] "%%d pliki"\n' > m.po
translate-toolkit pofilter --gnome m.po 2>/dev/null | grep -c nplurals || true
translate-toolkit pofilter -t nplurals --language=pl m.po 2>/dev/null | grep -o '(pofilter) nplurals'
# oczekiwane: 0
# oczekiwane: (pofilter) nplurals
```

Nagłówek skopiowany z angielskiego (`nplurals=2`) daje „2 plików”, „22 plików”. Profil `--gnome` go
nie wykrywa; wykrywa dopiero `-t nplurals --language=pl`. Polski wymaga
`nplurals=3; plural=(n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);`.

### Postęp, aktualizacja po zmianie źródła i arkusz dla tłumacza

```bash przepis
echo '{"hello":"Hello","bye":"Goodbye"}' > en.json
translate-toolkit json2po en.json szkic.po > /dev/null
translate-toolkit po2csv szkic.po pl.csv > /dev/null; sed -i 's/^".hello","Hello",""/".hello","Hello","Cześć"/' pl.csv
translate-toolkit csv2po pl.csv pl.po > /dev/null
echo '{"hello":"Hello","bye":"Goodbye","nowy":"New"}' > en2.json
translate-toolkit json2po en2.json en2.pot > /dev/null
translate-toolkit pot2po -t pl.po en2.pot pl2.po > /dev/null
translate-toolkit pocount --csv pl2.po | tail -1 | cut -d, -f1,2,7
grep -A1 'msgid "Hello"' pl2.po | tail -1
# oczekiwane: pl2.po,1,2
# oczekiwane: msgstr "Cześć"
```

CSV z `po2csv` ma końce wierszy CRLF (jak z Excela). `pot2po` przenosi istniejące tłumaczenia do nowego szablonu i dodaje nowe klucze jako brakujące.
Kolumny `pocount --csv`: plik, przetłumaczone, słowa przetłumaczone (źródło, cel), fuzzy, słowa
fuzzy, brakujące, słowa brakujące, razem, słowa razem. Bez `--csv` wynik ma kolory ANSI.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Nieznane polecenie translate-toolkit: --version`, kod 2 | dyspozytor wymaga polecenia | `translate-toolkit pocount --version` |
| angielski tekst w polskiej wersji aplikacji | `po2json` uzupełnia brakujące źródłem | `--removeuntranslated` albo kontrola `pocount` |
| tłumaczenia znikają po wydaniu | wpisy fuzzy pomijane domyślnie | przejrzyj fuzzy albo `--fuzzy` |
| „22 plików” w aplikacji | `Plural-Forms` z angielskiego | `pofilter -t nplurals --language=pl` |
| kolory ANSI w raporcie | domyślny format `pocount` | `--csv` |

## Pliki paczki

- `assets/kontrola-pl.po` — plik PO z typowymi błędami tłumaczenia i poprawnym polskim nagłówkiem `Plural-Forms`; użyj do sprawdzenia kontroli jakości i jako wzór nagłówka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `translate-toolkit` · danaco-id-0460 · plik `SKILL.md`
