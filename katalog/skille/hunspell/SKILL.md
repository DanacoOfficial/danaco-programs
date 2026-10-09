---
name: hunspell
description: "Hunspell 1.7.2 ze słownikami pl_PL (hunspell-pl 25.2.3) i en_US — kontrola pisowni pojedynczych słów: lista błędnych słów (-l), wiersze z błędami (-L), sugestie poprawek (-a), tematy i analiza morfologiczna (-s, -m), własny słownik firmowy z odmianą według wzorca (-p, słowo/wzór), dwa słowniki naraz (pl_PL,en_US), formaty HTML, XML, TeX, nroff, ODF (ODT) z rozpoznaniem po rozszerzeniu. Użyj, gdy pada „sprawdź pisownię po polsku”, „znajdź literówki przed publikacją”, „lista nieznanych słów w dokumencie”, „dodaj nazwy firmy do słownika”, „jakie są poprawne formy”, „kontrola pisowni w CI”. Gramatyka i interpunkcja → languagetool (usługa 127.0.0.1:8010); literówki w kodzie → typos/codespell; styl marki → vale; DOCX/Markdown → najpierw pandoc do tekstu."
license: Hunspell — MPL 1.1 / GPL 2+ / LGPL 2.1+ (do wyboru). Słownik pl_PL (SJP.PL, pakiet hunspell-pl) — licencje wolne według /usr/share/doc/hunspell-pl/copyright (m.in. MPL, GPL, LGPL, CC-BY-SA 4.0); sama kontrola pisowni nie ogranicza użycia sprawdzanych tekstów.
---

# hunspell — kontrola pisowni (pl_PL, en_US)

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Hunspell sprawdza każde słowo względem słownika: pliku `.dic` (tematy z flagami) i `.aff` (reguły odmiany,
zamiany do sugestii). Rozpoznaje więc formy odmienione („książkami” → temat „książka”), podpowiada poprawki
i potrafi analizę morfologiczną. To kontrola **pisowni słowa**, nie gramatyki: zdania „Kot je rybę szybko
bardzo” i „ta książka jest mój” przechodzą bez uwag (sprawdzone), bo każde słowo istnieje.

Kiedy sięgać:
- literówki i brak polskich znaków w tekstach, opisach produktów, dokumentacji, plikach HTML/TeX/ODT;
- lista nieznanych słów z dużego zbioru tekstów (np. do budowy słownika firmowego);
- szybka bramka pisowni w skrypcie lub CI (milisekundy na akapit, ok. 4 s na 10 MB);
- formy podstawowe słów (tematy) do dalszego przetwarzania tekstu.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Uwagi (sprawdzone 29.09.2026) |
|---|---|---|
| gramatyka, interpunkcja, składnia, typowe błędy językowe | LanguageTool — usługa `danaco-nexus-languagetool` na `127.0.0.1:8010`, polecenie `languagetool` (skill `languagetool`) | dla „poszłem” daje regułę `PL_SIMPLE_REPLACE` z wyjaśnieniem |
| literówki w kodzie, identyfikatorach, komentarzach | `typos` 1.50.0, `codespell` 2.4.3, `cspell` (skill `typos`) | rozumieją konwencje nazw w kodzie |
| zgodność ze stylem i terminologią marki | `vale` 3.19.0 (skill `vale`) | reguły stylu, może używać słowników Hunspell |
| alternatywny słownik polski (SJP.PL) | `aspell -l pl list` (skill `narzedzia-jezykowe-pl`) | inne źródło słownika, podobny wynik |
| przeredagowanie tekstu | modele językowe (np. `pllum`, Bielik) | hunspell nie poprawia stylu |
| DOCX, PDF, Markdown z kodem | najpierw `pandoc … -t plain` (przepis 9) | hunspell czyta DOCX jako śmieci (`błąd — iconv`) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/usr/bin/hunspell` (pakiet systemowy), w PATH; bez nakładki w `/danaco-nexus/danaco-programs/bin` |
| Wersja | `hunspell --version` → `@(#) International Ispell Version 3.2.06 (but really Hunspell 1.7.2)` |
| Słowniki | `/usr/share/hunspell/pl_PL.aff` + `pl_PL.dic` (4,5 MB, pakiet `hunspell-pl 1:25.2.3-1build1`, kodowanie **ISO8859-2**), `en_US.aff` + `en_US.dic` (pakiet `hunspell-en-us 1:2020.12.07`, UTF-8) |
| Dzielenie wyrazów | `/usr/share/myspell/dicts/hyph_pl_PL` — dla LibreOffice/pyphen, nie dla polecenia `hunspell` |
| Lista słowników | `hunspell -D` (ścieżki wyszukiwania i wczytany słownik) |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/dokumenty.json`, `"polecenie": "hunspell"`, dział `dokumenty` |
| Wywołanie z rejestru | `hunspell -d pl_PL -l tekst.txt \| sort -u` |
| Próba z rejestru | `echo klijenta \| hunspell -d pl_PL -l \| grep -q klijenta` |

## 3. Pliki tymczasowe i cache

Hunspell niczego nie zapisuje poza wskazanym słownikiem osobistym (`-p`, zapis tylko w trybie
interaktywnym). Nie ma cache. Słowniki własne projektu trzymaj w repozytorium (np. `slownik/firma.dic`),
a listy robocze, wyniki `-l` i teksty wyciągnięte z DOCX/PDF — w `$TMPDIR` =
`/danaco-nexus/danaco-cache/konta/$USER/tmp`, nie w `~`. Ścieżka wyszukiwania słowników obejmuje katalogi w `~`
(`.openoffice.org…`), ale nic tam nie kładź — `~` jest zamknięty.

## 4. Przegląd opcji

| Opcja | Znaczenie |
|---|---|
| `-d SŁOWNIK[,SŁOWNIK2]` | słowniki (`-d pl_PL`, `-d pl_PL,en_US` — słowo poprawne, jeśli jest w którymkolwiek) |
| `-D` | ścieżki, dostępne i wczytane słowniki |
| `-l` | tylko błędne słowa (po jednym w wierszu) |
| `-L` | całe wiersze z błędami |
| `-G` | tylko poprawne słowa/wiersze |
| `-w` | wejście „jedno słowo na wiersz” — wypisuje błędne wiersze |
| `-a` | protokół Ispell (linia `& słowo N przesunięcie: sugestie`; `*` poprawne; `#` brak sugestii) |
| `-s` | tematy słów; `-m` analiza morfologiczna (`st:` temat, `fl:` flaga); `-S` przyrostki (dla pl_PL w próbie brak wyniku) |
| `-p PLIK` | słownik osobisty: słowo na wiersz, opcjonalnie `słowo/wzór` (odmiana jak wzór) |
| `-H`, `-X`, `-t`, `-n`, `-O` | wejście HTML, XML, TeX/LaTeX, nroff/troff, OpenDocument; dla plików `.html`, `.tex`, `.odt` tryb włącza się sam po rozszerzeniu |
| `-1` | sprawdzaj tylko pierwszą kolumnę (TSV) |
| `-r` | ostrzegaj o rzadkich słowach (w słowniku pl_PL w próbach nic nie zgłosił) |
| `-i KODOWANIE` | kodowanie wejścia (np. `cp1250`) |
| `--check-url` | **sprawdzaj** adresy URL, e-mail i ścieżki (domyślnie są pomijane) |
| `--check-apostrophe` | apostrof typograficzny |

Kod wyjścia: 0 także wtedy, gdy znalazł błędy — w skryptach sprawdzaj pustość wyniku `-l`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `mkdir -p "$TMPDIR/hunspell-proba" && cd "$TMPDIR/hunspell-proba"`.

```bash
cat > tekst.txt <<'EOF'
To jest przykladowy tekst z bledami, ktory wogole nie był sprawdzony.
Napewno poszłem wczoraj do sklepu Danaco, żeby wziąść nowy model Nexusa.
Działa poprawnie: zażółć gęślą jaźń. Kontakt: biuro@danaco-group.pl, https://danaco.pl/oferta
Kot je rybę szybko bardzo, ale ta książka jest mój.
EOF
```

### Przepis 1. Lista błędnych słów

```bash
hunspell -d pl_PL -l tekst.txt
# przykladowy bledami ktory wogole Napewno poszłem Danaco wziąść   (po jednym w wierszu)
echo $?                                   # 0 — mimo błędów
hunspell -d pl_PL -l tekst.txt | sort -u | wc -l    # 8
```

Wykrył brak znaków (`przykladowy`, `bledami`, `ktory`), pisownię łączną (`wogole`, `Napewno`), błędne
formy (`poszłem`, `wziąść`) i nazwę spoza słownika (`Danaco`). Pominął adres e-mail i URL (domyślnie
pomijane) oraz błędy gramatyczne w ostatnim wierszu.

### Przepis 2. Wiersze z błędami — kontekst do poprawy

```bash
hunspell -d pl_PL -L tekst.txt
# To jest przykladowy tekst z bledami, ktory wogole nie był sprawdzony.
# Napewno poszłem wczoraj do sklepu Danaco, żeby wziąść nowy model Nexusa.
grep -n -F -f <(hunspell -d pl_PL -L tekst.txt) tekst.txt | cut -d: -f1   # numery wierszy: 1, 2
```

### Przepis 3. Sugestie poprawek (tryb `-a`)

```bash
printf 'wogole\nnapewno\nposzłem\nwziąść\nbledami\n' | hunspell -a -d pl_PL
# & wogole 7 0: mogole, Mogole, Gogole, wo gole, wo-gole, googole, wole
# & napewno 4 0: na pewno, na-pewno, pewno, pewna
# & poszłem 5 0: posłem, poszyłem, poszłam, poszedłem, pospołem
# & wziąść 2 0: wziąć, wsiąść
# & bledami 7 0: błędami, blefami, bleedami, blendami, bedlami, biedami, pledami
```

Pierwsza sugestia bywa zła („wogole” → „mogole”, a nie „w ogóle”) — automatyczna podmiana pierwszej
sugestii jest ryzykowna. Sugestie traktuj jako listę do wyboru przez człowieka lub model.

### Przepis 4. Tekst polsko-angielski

```bash
echo "The quick brown fox skacze przez płot, deployment pipeline." | hunspell -d pl_PL,en_US -l   # (pusto)
echo "deployment pipeline" | hunspell -d pl_PL -l      # deployment pipeline
echo "This sentense has a mistake in recieve." | hunspell -d en_US -l   # sentense recieve
```

### Przepis 5. Słownik firmowy — z odmianą

```bash
printf 'Danaco\nNexus\n' > firma.dic
echo "Danaco i Danacu oraz Nexus, Nexusa, Nexusem." | hunspell -d pl_PL -p firma.dic -l   # Danacu
echo "Kwadrox Kwadroxa Kwadroxem Kwadroxowi Kwadroxy" | hunspell -d pl_PL -l             # wszystkie 5 błędne
printf 'Kwadrox\n' > a.dic;     … | hunspell -d pl_PL -p a.dic -l    # Kwadroxa Kwadroxem Kwadroxowi Kwadroxy
printf 'Kwadrox/kot\n' > b.dic; … | hunspell -d pl_PL -p b.dic -l    # (pusto) — odmiana jak „kot”
printf 'Kwadrox/Kraków\n' > c.dic; echo "Kwadroxa Kwadroxie" | hunspell -d pl_PL -p c.dic -l   # Kwadroxa Kwadroxie
```

Słownik osobisty to słowo na wiersz, bez liczby w pierwszym wierszu (ta jest potrzebna tylko w plikach
`.dic` słowników głównych). Zapis `nowe/wzór` nadaje nowemu słowu odmianę słowa-wzoru; wzorem musi być
zwykłe słowo o tej samej odmianie (z `kot` zadziałało, z nazwą własną `Kraków` — nie). Po dodaniu
sprawdź formy przypadków na próbce, jak wyżej.

### Przepis 6. Formy podstawowe i analiza morfologiczna

```bash
echo "działania poszedłem książkami" | hunspell -d pl_PL -s
# działania działanie / działania działać / poszedłem poszedłem / książkami książka
echo "działania" | hunspell -d pl_PL -m
# działania  st:działanie fl:U
# działania  st:działać fl:i
```

Jedno słowo może mieć kilka interpretacji (rzeczownik i czasownik). `-s` przydaje się do grupowania
słów przed statystyką tekstu lub budową listy terminów.

### Przepis 7. HTML, XML, TeX — format po rozszerzeniu albo jawnie

```bash
printf '<html><body class="naglowekxyz"><p title="podpowiedzxyz">To jest przykladowy akapit.</p><a href="https://przyklad.pl/sciezkaxyz">Oferta</a></body></html>\n' > strona.html
hunspell -d pl_PL -l strona.html            # przykladowy   (tryb HTML włączony przez .html)
cat strona.html | hunspell -d pl_PL -l      # html naglowekxyz title podpowiedzxyz przykladowy href
cat strona.html | hunspell -d pl_PL -H -l   # przykladowy
printf '\\documentclass{article}\n\\begin{document}\n\\section{Wstep}\nTo jest \\textbf{przykladowy} tekst \\cite{kowalski2020}.\n\\end{document}\n' > praca.tex
cat praca.tex | hunspell -d pl_PL -t -l     # Wstep przykladowy
hunspell -d pl_PL -X -l opis.xml            # tylko treść elementów, bez nazw i atrybutów
```

Przy danych ze stdin (potoki, `curl`) oraz plikach o innym rozszerzeniu (np. szablon `.txt` z HTML)
zawsze podawaj `-H`/`-t`/`-X` jawnie — bez tego znaczniki trafiają na listę błędów.

### Przepis 8. OpenDocument (ODT) bez konwersji

```bash
pandoc dok.md -o dok.odt              # przykładowy dokument
hunspell -d pl_PL -l dok.odt          # przykladowy zmiennaxyz Napewno   (także z -O)
```

Plik `.odt` hunspell czyta bezpośrednio (także Flat ODF). DOCX już nie: `hunspell -l dok.docx` wypisuje
tylko `błąd — iconv: ISO8859-2 → UTF-8`.

### Przepis 9. Markdown i DOCX: najpierw tekst, bez bloków kodu

```bash
printf '# Oferta\n\nTo jest przykladowy dokument z `kodem_funkcji()` i [linkiem](https://przyklad.pl/adresxyz).\n\n```python\nzmiennaxyz = 1\n```\n\nNapewno działa.\n' > dok.md
hunspell -d pl_PL -l dok.md                          # przykladowy python zmiennaxyz Napewno
printf 'function Code(el) return {} end\nfunction CodeBlock(el) return {} end\n' > bez-kodu.lua
pandoc dok.md -t plain --lua-filter bez-kodu.lua | hunspell -d pl_PL -l   # przykladowy Napewno
pandoc dok.docx -t plain | hunspell -d pl_PL -l                            # DOCX przez pandoc
```

Filtr Lua usuwa kod w linii i bloki kodu, więc zostają tylko prawdziwe błędy treści.

### Przepis 10. Dane tabelaryczne i kodowanie Windows

```bash
printf 'slowo1\tprzykladowy\nbledne\tpoprawne\n' > kolumny.tsv
hunspell -d pl_PL -1 -l kolumny.tsv                 # slowo1 bledne — tylko pierwsza kolumna
echo "Zażółć gęślą jaźń błędami" | iconv -f utf-8 -t cp1250 > cp1250.txt
hunspell -d pl_PL -l cp1250.txt                     # dami   ← zły odczyt
hunspell -d pl_PL -i cp1250 -l cp1250.txt           # (pusto) — poprawnie
```

### Przepis 11. Słownik projektu z listy nieznanych słów

```bash
hunspell -d pl_PL,en_US -l tekst.txt dok.odt | sort | uniq -c | sort -rn > kandydaci.txt
# ręcznie: zostaw nazwy własne i terminy, usuń prawdziwe literówki
cut -c9- kandydaci.txt > slownik-projektu.dic
hunspell -d pl_PL,en_US -p slownik-projektu.dic -l tekst.txt   # zostają tylko literówki
```

Na 10,6 MB tekstu (wszystkie skille serwera) lista `-l` miała 230 514 wystąpień i 19 180 różnych
słów; najczęstsze to `bash`, `json`, `python`, `png`, `version` — terminy techniczne, nie literówki.
Dla takich tekstów słownik projektu i `en_US` są konieczne, inaczej wynik jest bezużyteczny.

### Przepis 12. Bramka pisowni w skrypcie lub haku

```bash
bledy=$(pandoc README.md -t plain --lua-filter bez-kodu.lua | hunspell -d pl_PL,en_US -p slownik-projektu.dic -l | sort -u)
if [ -n "$bledy" ]; then printf 'Literówki:\n%s\n' "$bledy"; exit 1; fi
```

Hunspell kończy się kodem 0 nawet przy błędach, więc warunek opiera się na pustości wyniku. W `lefthook`:
zadanie z `glob: "*.md"` i tym poleceniem dla `{staged_files}` (w pętli po plikach).

### Przepis 13. Pisownia i gramatyka razem (hunspell + LanguageTool)

```bash
curl -s --data-urlencode "text=Kot je rybę szybko bardzo, ale ta książka jest mój. Napewno poszłem." \
  --data "language=pl-PL" http://127.0.0.1:8010/v2/check \
  | jq -r '.matches[] | "\(.rule.id): \(.message)"'
# MORFOLOGIK_RULE_PL_PL: Wykryto prawdopodobny błąd pisowni
# PL_SIMPLE_REPLACE: Wyraz „poszłem” to najczęściej literówka; poprawnie pisze się: poszedłem.
```

LanguageTool podaje regułę i wyjaśnienie, ale też nie wychwycił tu „ta książka jest mój” — ostatecznej
korekty tekstu do publikacji nie zastąpi żadne z tych narzędzi.

### Przepis 14. Bezpieczna automatyczna poprawka: tylko brakujące polskie znaki

```bash
cat > diakrytyki.py <<'PY'
#!/usr/bin/env python3
"""Z wyjścia `hunspell -a` wybiera poprawki różniące się TYLKO polskimi znakami."""
import sys, unicodedata
def ascii_(s):
    s = s.replace('ł', 'l').replace('Ł', 'L')
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
for linia in sys.stdin:
    if not linia.startswith('&'):
        continue
    naglowek, sugestie = linia.rstrip('\n').split(': ', 1)
    slowo = naglowek.split()[1]
    for s in sugestie.split(', '):
        if s != slowo and ascii_(s) == slowo:
            print(f"{slowo}\t{s}")
            break
PY
hunspell -d pl_PL -l tekst.txt | sort -u | hunspell -a -d pl_PL | /usr/bin/python3 diakrytyki.py
# bledami      błędami
# ktory        który
# przykladowy  przykładowy
```

Skrypt przyjmuje sugestię tylko wtedy, gdy po usunięciu znaków diakrytycznych jest identyczna z błędnym
słowem — „wogole”, „poszłem” i „wziąść” zostają do decyzji człowieka. Pary „błąd → poprawka” zastosuj
potem w edytorze albo `sd`, zawsze z przeglądem `git diff`.

### Przepis 15. Pisownia opisów skilli i dokumentacji technicznej na tym serwerze

```bash
for s in ninja yq vips; do
  yq -f extract '.description' /danaco-nexus/danaco-programs/katalog/skille/$s/SKILL.md \
    | hunspell -d pl_PL,en_US -l | sort -u | tr '\n' ' '; echo " <- $s"
done
# clangd cmake CMake compdb deps gcc json  <- ninja
# CSV duckdb HCL INI jq JSON Kubernetes md mikefarah pyproject qsv toml TOML TSV YAML yamllint yml yq  <- yq
```

W tekstach technicznych prawie wszystkie „błędy” to nazwy programów i formatów — zbierz je raz do
słownika projektu (przepis 11) i sprawdzaj z `-p`; wtedy na liście zostają tylko prawdziwe literówki.
`yq -f extract` czyta sam nagłówek YAML bez treści Markdown.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `pandoc` 3.9 | DOCX/Markdown/HTML → tekst przed hunspell (przepisy 8–9) |
| LanguageTool (`127.0.0.1:8010`, `languagetool`) | gramatyka i interpunkcja po kontroli pisowni (przepis 13) |
| `vale` | styl i terminologia marki — uruchamiaj po kontroli pisowni |
| `typos`, `codespell`, `cspell` | literówki w kodzie i komentarzach — hunspell zostaw dla treści |
| `aspell -l pl`, `enchant-2 -d pl_PL` | inne interfejsy do sprawdzania pisowni (enchant używa słownika hunspell) |
| `lefthook`, `pre-commit` | hak pisowni dla `*.md`, `*.html`, `*.odt` (przepis 12) |
| `bramka` | nie sprawdza pisowni (Python, JS/TS, Go, Rust); kontrola treści zostaje w haku |
| `jq`, `sort`, `uniq` | liczenie i porządkowanie wyników |

## 7. Wydajność

| Pomiar | Wynik |
|---|---|
| start i sprawdzenie jednego słowa | 0,12 s, 36 MB (wczytanie słownika pl_PL) |
| 200 KB tekstu | 0,19 s |
| 10,6 MB (1,35 mln słów) `-l` | 3,92 s, 36 MB |
| to samo z `pl_PL,en_US` | 3,98 s, 44 MB |

- Koszt stały to wczytanie słownika (ok. 0,1 s) — przy wielu małych plikach podawaj je razem w jednym
  wywołaniu (`hunspell -l *.txt`) zamiast pętli uruchamiającej hunspell na każdy plik.
- Drugi słownik prawie nie spowalnia; zmniejsza liczbę fałszywych alarmów w tekstach technicznych
  (19 180 → 13 193 różnych słów na próbce 10,6 MB).
- Pamięć stała, niezależna od rozmiaru tekstu.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `błąd — iconv: ISO8859-2 → UTF-8` w wyjściu | słowo z literą spoza ISO-8859-2 (ñ, ï, Ø, å, cyrylica, ligatura ﬁ) — słownik pl_PL jest w ISO8859-2 | słowo nie zostało sprawdzone; dla takich tekstów filtruj wynik (`grep -v iconv`) lub sprawdzaj fragmenty w innym języku innym słownikiem |
| DOCX daje tylko błędy iconv | DOCX to ZIP z XML | `pandoc plik.docx -t plain \| hunspell …` |
| na liście są `html`, `href`, `class`, `documentclass` | stdin lub nietypowe rozszerzenie bez `-H`/`-t`/`-X` | podaj format jawnie |
| skrypt „przechodzi” mimo literówek | kod wyjścia 0 również przy błędach | warunek na pusty wynik `-l` (przepis 12) |
| `--check-url` nagle zgłasza `https danaco group` | ta opcja **włącza** sprawdzanie adresów | usuń ją (domyślnie adresy są pomijane) |
| forma odmieniona nazwy firmowej zgłaszana jako błąd | słowo osobiste bez wzoru odmiany | `Nazwa/wzór` (np. `Kwadrox/kot`), sprawdź formy |
| wzór odmiany nie działa | wzorem jest nazwa własna lub słowo o innej odmianie | zwykłe słowo pospolite o tej samej odmianie |
| zła pierwsza sugestia („mogole” dla „wogole”) | sugestie z zamian liter, bez kontekstu | wybór przez człowieka; łączna/rozdzielna pisownia — LanguageTool |
| tysiące „błędów” w dokumentacji technicznej | terminy angielskie i nazwy techniczne | `-d pl_PL,en_US` + słownik projektu (przepis 11) |
| tekst w CP1250 daje fragmenty słów | złe kodowanie wejścia | `-i cp1250` albo `iconv -f cp1250 -t utf-8` |
| brak słownika `pl_PL` na innej maszynie | pakiet `hunspell-pl` niezainstalowany | `hunspell -D` pokaże dostępne słowniki |

## 9. Checklista

- [ ] Właściwy słownik: `-d pl_PL`, dla tekstów technicznych `-d pl_PL,en_US`.
- [ ] Format wejścia: `.html/.tex/.odt` rozpoznawane po rozszerzeniu, w innym wypadku `-H/-t/-X/-O`.
- [ ] DOCX i Markdown — przez `pandoc -t plain`, bloki kodu usunięte filtrem Lua.
- [ ] Słownik projektu w repozytorium; nazwy odmienne jako `słowo/wzór`, formy sprawdzone.
- [ ] Wynik `-l | sort -u`; w skryptach warunek na pustość wyniku, nie na kod wyjścia.
- [ ] Ostrzeżenia `iconv` odfiltrowane i ocenione (słowa z obcymi literami nie są sprawdzane).
- [ ] Po pisowni — gramatyka w LanguageTool, styl w `vale`.
- [ ] Pliki robocze w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Podstawy (10 min).** Przepisy 1–3: `-l`, `-L`, `-a`; zrozum, dlaczego kod wyjścia jest 0 i czemu
   pierwsza sugestia bywa zła.
2. **Słowniki.** Przepisy 4–5: dwa słowniki, słownik osobisty, odmiana według wzorca.
3. **Formaty.** Przepisy 7–10: HTML/TeX/XML, ODT, Markdown i DOCX przez pandoc, TSV, kodowania.
4. **Morfologia.** Przepis 6: tematy i analiza — podstawa statystyk tekstu i list terminów.
5. **Automatyzacja.** Przepisy 11–12: słownik projektu z listy kandydatów, bramka w haku.
6. **Pełna korekta.** Przepis 13: pisownia (hunspell) → gramatyka (LanguageTool) → styl (vale);
   dla dużych słowników branżowych — własna para plików `.aff`/`.dic` wzorowana na `/usr/share/hunspell/pl_PL.aff`
   (pierwszy wiersz `.dic` to liczba słów, dalej `słowo/FLAGI`); opis opcji w `man hunspell`.

## 11. Licencja

Hunspell — MPL 1.1 / GPL 2+ / LGPL 2.1+ (do wyboru). Słownik pl_PL (pakiet `hunspell-pl`, źródło SJP.PL) —
wolne licencje wymienione w `/usr/share/doc/hunspell-pl/copyright` (m.in. MPL, GPL, LGPL, CC-BY-SA 4.0);
en_US — `/usr/share/doc/hunspell-en-us/copyright`. Kontrola pisowni nie nakłada ograniczeń na sprawdzane teksty.
