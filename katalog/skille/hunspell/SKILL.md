---
name: hunspell
description: "Hunspell 1.7.2 ze słownikami pl_PL (hunspell-pl 25.2.3) i en_US sprawdza pisownię słów: lista błędnych słów (-l), wiersze z błędami (-L), sugestie (-a), tematy i analiza morfologiczna (-s, -m), słownik firmowy z odmianą według wzorca (-p, słowo/wzór), dwa słowniki naraz (pl_PL,en_US), wejście HTML, XML, TeX, ODT i CP1250. Używaj, gdy pada: sprawdź pisownię po polsku, znajdź literówki przed publikacją, lista nieznanych słów, dodaj nazwy firmy do słownika, brakujące polskie znaki, kontrola pisowni w skrypcie lub CI. Gramatykę i interpunkcję sprawdza languagetool, styl marki vale, literówki w kodzie typos i cspell; DOCX i Markdown najpierw przez pandoc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0405
  program: hunspell
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.7.2"
---

# hunspell

Hunspell sprawdza każde słowo względem słownika form (plik `.dic` z tematami i `.aff` z regułami
odmiany), więc zna „książkami” jako formę „książki”. To kontrola pisowni słowa, nie zdania:
„ta książka jest mój” przechodzi bez uwag.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hunspell` → `/usr/bin/hunspell`, Hunspell 1.7.2 |
| słowniki | `/usr/share/hunspell/pl_PL` (hunspell-pl 1:25.2.3, kodowanie ISO-8859-2), `en_US` |
| kod wyjścia | 0 także przy znalezionych błędach — w skryptach sprawdzaj pustość wyniku `-l` |
| bez `-d` | słownik z locale; bez `LANG` błąd `Can't open affix or dictionary files for dictionary named "default"` — zawsze `-d` |

Kiedy co innego: gramatyka, interpunkcja, pisownia łączna z wyjaśnieniem — `languagetool`; styl
i terminologia marki — `vale`; literówki w kodzie — `typos`, `cspell`; przeredagowanie — model
językowy (`eurollm`).

## Opcje

| Opcja | Działanie |
|---|---|
| `-d pl_PL[,en_US]` | słowniki; słowo poprawne, gdy jest w którymkolwiek |
| `-l`, `-L`, `-G` | błędne słowa; wiersze z błędami; tylko poprawne |
| `-a` | protokół Ispell: `& słowo N poz: sugestie`, `*` poprawne, `#` bez sugestii |
| `-s`, `-m` | tematy; analiza morfologiczna (`st:` temat, `fl:` flaga) |
| `-p PLIK` | słownik osobisty: słowo w wierszu albo `słowo/wzór` (odmiana jak wzór) |
| `-H`, `-X`, `-t`, `-n`, `-O` | HTML, XML, TeX, nroff, ODF; `.html`, `.tex`, `.odt` rozpoznaje po rozszerzeniu |
| `-1`, `-i KODOWANIE` | tylko pierwsza kolumna TSV; kodowanie wejścia (`cp1250`) |
| `--check-url` | włącza sprawdzanie adresów URL i e-mail (domyślnie pomijane) |
| `-D` | ścieżki i dostępne słowniki |

## Przepisy

### Lista błędów i wiersze z błędami

```bash przepis
cat > tekst.txt <<'EOF'
To jest przykladowy tekst z bledami, ktory wogole nie był sprawdzony.
Napewno poszłem wczoraj do sklepu Danaco, żeby wziąść nowy model.
Kontakt: biuro@danaco-group.pl, https://danaco.pl/oferta
EOF
hunspell -d pl_PL -l tekst.txt | sort -u | paste -sd' '
hunspell -d pl_PL -L tekst.txt | wc -l
# oczekiwane: bledami Danaco ktory Napewno poszłem przykladowy wogole wziąść
# oczekiwane: 2
```

Wykrywa brak znaków, pisownię łączną, błędne formy i nazwy spoza słownika; adresy pomija.

### Sugestie i bezpieczna poprawka samych polskich znaków

```bash przepis
printf 'wogole\nbledami\nktory\n' | hunspell -a -d pl_PL | grep '^&' | cut -d, -f1
printf 'wogole\nbledami\nktory\n' | hunspell -a -d pl_PL | python3 "$SKILL_DIR/scripts/diakrytyki.py"
# oczekiwane: & wogole 7 0: mogole
# oczekiwane: bledami	błędami
# oczekiwane: ktory	który
```

Pierwsza sugestia bywa zła („wogole” → „mogole”, a nie „w ogóle”), więc nie podmieniaj jej
automatycznie. Skrypt przyjmuje tylko poprawki różniące się znakami diakrytycznymi; resztę decyduje
człowiek albo `languagetool`.

### Słownik firmowy z odmianą

```bash przepis
printf 'Danaco\n' > firma.dic
echo "Danaco i Danacu" | hunspell -d pl_PL -p firma.dic -l
printf 'Kwadrox/kot\n' > odmiana.dic
echo "Kwadrox Kwadroxa Kwadroxem" | hunspell -d pl_PL -p odmiana.dic -l | wc -l
# oczekiwane: Danacu
# oczekiwane: 0
```

`Kwadrox/kot` daje nazwie odmianę słowa „kot”. Wzór musi być słowem pospolitym o tej samej odmianie.

### Formaty: HTML ze stdin, Markdown bez kodu, CP1250

```bash przepis
printf '<p class="naglowekxyz">To jest przykladowy akapit.</p>\n' | hunspell -d pl_PL -l | paste -sd' '
printf '<p class="naglowekxyz">To jest przykladowy akapit.</p>\n' | hunspell -d pl_PL -H -l
printf 'Tekst z `kodem_xyz()`.\n\n```\nzmiennaxyz = 1\n```\n\nNapewno działa.\n' > dok.md
pandoc dok.md -t plain --lua-filter "$SKILL_DIR/assets/bez-kodu.lua" | hunspell -d pl_PL -l
echo "Zażółć gęślą jaźń" | iconv -f utf-8 -t cp1250 | hunspell -d pl_PL -i cp1250 -l | wc -l
# oczekiwane: naglowekxyz przykladowy
# oczekiwane: przykladowy
# oczekiwane: Napewno
# oczekiwane: 0
```

### Tematy, analiza i dwa słowniki

```bash przepis
echo "działania" | hunspell -d pl_PL -m
echo "deployment pipeline wdrożenia" | hunspell -d pl_PL -l | wc -l
echo "deployment pipeline wdrożenia" | hunspell -d pl_PL,en_US -l | wc -l
# oczekiwane: st:działanie fl:U
# oczekiwane: st:działać fl:i
# oczekiwane: 2
# oczekiwane: 0
```

### Kontrola pisowni w skrypcie

```bash przepis
printf 'Poprawny tekst oferty.\n' > ok.md && printf 'Tekst z bledem.\n' > zly.md
for f in ok.md zly.md; do
  b=$(pandoc "$f" -t plain | hunspell -d pl_PL,en_US -l | sort -u)
  if [ -n "$b" ]; then echo "$f: $b"; else echo "$f: czysto"; fi
done
# oczekiwane: ok.md: czysto
# oczekiwane: zly.md: bledem
```

Warunek opiera się na pustości wyniku, bo kod wyjścia jest zawsze 0.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt przechodzi mimo literówek | kod 0 przy błędach | warunek na pusty wynik `-l` |
| `html`, `class`, `href` na liście | stdin bez `-H`/`-t`/`-X` | format jawnie |
| DOCX daje tylko `błąd — iconv` | DOCX to archiwum ZIP | `pandoc plik.docx -t plain` |
| `błąd — iconv: ISO8859-2 → UTF-8` | litera spoza ISO-8859-2 (ligatura z PDF, cyrylica) | normalizacja NFKC, właściwy słownik, `grep -v iconv` |
| fragmenty słów (`dami`) | plik w CP1250 | `-i cp1250` |
| tysiące „błędów” w dokumentacji technicznej | terminy angielskie | `-d pl_PL,en_US` i słownik projektu |
| zła pierwsza sugestia | sugestie bez kontekstu | wybór przez człowieka, `languagetool` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/diakrytyki.py` | przy masowych tekstach bez polskich znaków: wybiera z `hunspell -a` tylko bezpieczne poprawki diakrytyczne |
| `assets/bez-kodu.lua` | przy Markdown i dokumentacji z kodem: filtr pandoc usuwający kod przed kontrolą |
| `references/formaty-i-slowniki.md` | przy innych formatach wejścia, budowie słownika projektu, dużych zbiorach i błędach iconv |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hunspell` · danaco-id-0405 · plik `SKILL.md`
