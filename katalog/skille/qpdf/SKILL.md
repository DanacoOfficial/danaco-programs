---
name: qpdf
description: "qpdf 12.3.2 na serwerze Danaco: przekształcenia struktury PDF bez utraty jakości, czyli łączenie i wybór stron, podział, obrót, przeplatanie skanów dwustronnych, znak wodny i papier firmowy (overlay, underlay), szyfrowanie AES-256 z uprawnieniami i zdejmowanie haseł, naprawa uszkodzonych plików, linearyzacja, załączniki, JSON. Zawiera zawężony profil AppArmor (tylko pliki .pdf, .qdf i .json w /danaco/uzytkownik/admin/tmp, /tmp i wybranych katalogach Nexus), hasła przez stdin, kody 0/2/3 i pikepdf jako obejście. Sięgaj, gdy pada: połącz PDF, wytnij strony, hasło na PDF, zdejmij hasło, napraw PDF, znak wodny w PDF, qpdf."
---

# qpdf 12.3.2 — struktura PDF bez zmiany treści: łączenie, strony, szyfrowanie, naprawa

qpdf przekształca **strukturę** pliku PDF: strony, obiekty, strumienie, szyfrowanie, linearyzację i
załączniki. Treści nie renderuje ani nie rysuje, więc nic nie traci na jakości. Łączy i dzieli pliki,
wybiera i obraca strony, nakłada znak wodny z innego PDF (overlay i underlay), przeplata strony ze
skanów dwustronnych, zakłada i zdejmuje hasła, naprawia uszkodzone tablice odsyłaczy, linearyzuje pliki
dla przeglądarek i zrzuca strukturę do JSON.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`)
w `$TMPDIR/rozb/qp`. Pliki testowe:

- `wejscie.pdf`: 1 strona, 11 818 B;
- `enfuse.pdf`: 137 stron, 1 432 715 B, skopiowany z `/usr/share/doc/enfuse`.

## Do czego służy i kiedy sięgać

- łączenie dokumentów i wybór stron (umowa i załączniki, oferta z okładką) bez utraty jakości;
- dzielenie dużego PDF na części albo strony, obracanie stron, przeplatanie stron z dwóch skanów;
- znak wodny „WZÓR” albo papier firmowy z osobnego PDF (`--overlay`, `--underlay`);
- hasło na PDF dla klienta, zdjęcie hasła albo ograniczeń (drukowania, kopiowania);
- naprawa uszkodzonego pliku („file is damaged”) i kontrola spójności przed wysłaniem do drukarni;
- linearyzacja dużych PDF osadzanych na stronie WWW;
- załączniki w PDF (np. dane faktury w JSON) i zrzut struktury do JSON.

### Kiedy nie używać i czym zastąpić

| Potrzeba | Narzędzie | Różnica wobec qpdf |
|---|---|---|
| zmniejszenie PDF ze zdjęciami | `gs -dPDFSETTINGS=/ebook` (skill `gs`) | gs koduje obrazy od nowa: 1 432 715 → 835 638 B (−42%) w 1,45 s; qpdf bezstratnie tylko −0,5% (przepis 11) |
| tekst, obrazy, podgląd strony | `pdftotext`, `pdfimages`, `pdftoppm`, `pdfinfo`, `pdffonts` (Poppler), `mutool` | qpdf nie renderuje |
| zmiana treści strony, pisanie po PDF | `mutool`, `weasyprint`, `python-druk` (pikepdf, reportlab) | qpdf układa gotowe strony, ale nic na nich nie rysuje |
| logika w Pythonie, pliki spoza katalogów AppArmor | `python-druk`: pikepdf 10.13.0 na libqpdf 12.3.2 | ta sama biblioteka, ale bez profilu AppArmor programu `qpdf` (przepis 16) |
| tworzenie PDF od zera | `tectonic`, `typst`, `pandoc`, `rsvg-convert -f pdf` | qpdf nie składa dokumentów z tekstu |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/usr/bin/qpdf` (pakiet systemowy), w standardowym PATH |
| Wersja | `qpdf --version` → `qpdf version 12.3.2`; licencja w `qpdf --copyright` |
| Rejestr | `/danaco/programy/katalog/rejestr/dokumenty.json`, status „dziala”, wywołanie `qpdf --empty --pages umowa.pdf zalacznik.pdf -- razem.pdf` |
| Pomoc | `qpdf --help`, `qpdf --help=all`, `qpdf --help=--opcja`, `qpdf --help=exit-status` |
| **Profil AppArmor** | `/etc/apparmor.d/qpdf` i uzupełnienie serwera `/etc/apparmor.d/local/qpdf` („zawężone po weryfikacji systemu”, 28.09.2026) |

### AppArmor: gdzie qpdf może czytać i pisać

Program `qpdf` ma własny profil AppArmor, niezależny od uprawnień plików. Dozwolone są **tylko pliki
z rozszerzeniem `.pdf`, `.qdf` i `.json` (dowolna wielkość liter)** oraz pliki tymczasowe
`~qpdf-temp#` i `~qpdf-orig#`, i to tylko w tych miejscach:

- `$TMPDIR` kont: `/danaco/cache/konta/*/tmp/**` (plik musi należeć do konta);
- `/tmp/**`, `/var/tmp/**`, `/mnt/**`, `/media/**` oraz niekropkowane ścieżki w `$HOME`;
- wybrane katalogi aplikacji Nexus (`/danaco/nexus/aplikacja/*/uzytkownicy/{pliki,strony,kod,chmura}`,
  `…/dane/{praca,cache,pobieranie,tmp,files,work,agent,strony}`, `/danaco/nexus/{repozytorium/.tmp,skille-robocze}`).

Jawnie zabronione są konfiguracje, profile Claude i sekrety (`audit deny`). Sprawdzone:

| Plik | Wynik |
|---|---|
| `$TMPDIR/rozb/qp/enfuse.pdf` | działa |
| `/danaco/programy/katalog/skille/qpdf/proby/wejscie.pdf` | `qpdf: open …: Permission denied` |
| `/danaco/cache/konta/admin/qp-test/wejscie.pdf` (poza `tmp`) | `Permission denied`, kod 2 |
| `$TMPDIR/…/bez-rozszerzenia` | `Permission denied` |
| `$TMPDIR/…/ukryty.PDF` | działa (wielkość liter nie ma znaczenia) |
| `haslo.txt` dla `--password-file` | `Permission denied` (przepis 7) |

**`Permission denied` przy poprawnych uprawnieniach oznacza AppArmor.** Skopiuj plik do `$TMPDIR` pod
nazwą z `.pdf`, przetwórz go, a wynik przenieś dalej. Możesz też użyć pikepdf (przepis 16).
Wcześniejsza wersja skilla podawała, że dozwolone jest całe `/danaco/**`. Po zawężeniu profilu to już
nieaktualne.

## Pliki tymczasowe

- Zwykłe polecenie `qpdf we.pdf wy.pdf` nie tworzy plików tymczasowych.
- `--replace-input` zapisuje wynik w miejscu wejścia przez plik pośredni `~qpdf-temp#`, na który profil
  pozwala. Po udanej operacji nie zostały żadne pozostałości (przepis 12).
- Pracuj w `$TMPDIR=/danaco/cache/konta/$USER/tmp`. Z powodu AppArmor to najprostsze miejsce, choć
  `systemd-tmpfiles` czyści je po 2 dniach, więc wyniki przenoś od razu do projektu.

## Przegląd opcji

| Grupa | Opcje |
|---|---|
| Kontrola | `--check`, `--show-npages`, `--show-pages`, `--show-encryption`, `--requires-password`, `--is-encrypted`, `--show-object=N`, `--json[=2]`, `--json-key=…` |
| Strony | `--empty --pages PLIK [ZAKRES] … --` (także `--file=`/`--range=`), zakresy `1-3,7,9-z`, `r1` (od końca), `:odd`, `:even`; `--collate[=n]`; `--split-pages[=N] wy-%d.pdf`; `--rotate=[+\|-]kąt[:zakres]` |
| Nakładanie | `--overlay PLIK [--from=] [--to=] [--repeat=] --`, `--underlay … --` |
| Szyfrowanie | `--encrypt --user-password=… --owner-password=… --bits=256 [--print=none\|low\|full] [--extract=n] [--modify=none\|…] --` (też stara składnia pozycyjna `--encrypt U O 256 --`); `--decrypt`, `--password=`, `--password-file=PLIK\|-`, `--copy-encryption`, `--remove-restrictions` |
| Rozmiar i struktura | `--object-streams=generate\|preserve\|disable`, `--compress-streams=y`, `--recompress-flate`, `--compression-level=9`, `--linearize`, `--qdf`, `--normalize-content`, `--remove-unreferenced-resources`, `--flatten-annotations` |
| Załączniki | `--add-attachment PLIK [--description=] [--mimetype=] --`, `--list-attachments`, `--show-attachment=KLUCZ`, `--remove-attachment`, `--copy-attachments-from` |
| Metadane i wersja | `--set-page-labels`, `--min-version`, `--force-version`, `--creationdate`, `--moddate` |
| Zapis | `--replace-input`, `--warning-exit-0`, `--job-json-file=zadanie.json` (całe zadanie w JSON) |

### Kody wyjścia (z `qpdf --help=exit-status`, sprawdzone)

| Kod | Znaczenie | Przykład |
|---|---|---|
| 0 | brak błędów i ostrzeżeń | `--check` poprawnego pliku |
| 2 | błędy, pliku wynikowego nie ma | brak dostępu (AppArmor), złe hasło, nienaprawialny plik |
| 3 | ostrzeżenia, ale wynik powstał | naprawa uszkodzonej tablicy xref |

`--warning-exit-0` zamienia 3 na 0. `--requires-password` zwraca 0, gdy plik ma hasło użytkownika, 2,
gdy nie jest zaszyfrowany, i 3, gdy ma tylko hasło właściciela.

## Przepisy krok po kroku

Na początku: `cd $TMPDIR/…` i pliki `.pdf` skopiowane tutaj (sekcja AppArmor).

### 1. Kontrola pliku od klienta

```bash
qpdf --check wejscie.pdf; echo "kod=$?"
```

Wynik: `PDF Version: 1.5`, `File is not encrypted`, `File is not linearized`, `No syntax or stream
encoding errors found; the file may still contain errors that qpdf cannot detect` i `kod=0`. qpdf
sprawdza strukturę, a nie wygląd. Stronę obejrzyj przez `pdftoppm -r 40 -png`.

### 2. Łączenie i wybór stron

```bash
qpdf --empty --pages enfuse.pdf 1-3,z wejscie.pdf -- wybor.pdf                     # 5 stron, 0,04 s
qpdf --empty --pages --file=enfuse.pdf --range=5-6 --file=wejscie.pdf -- wybor2.pdf # 3 strony
```

Kolejność argumentów wyznacza kolejność stron, `z` oznacza ostatnią stronę, a brak zakresu oznacza cały
plik. Nowa składnia `--file=`/`--range=` jest czytelniejsza w skryptach. Zakresy przyjmują też `r1`
(ostatnia), `r3-r1` (trzy ostatnie) oraz `:odd` i `:even`.

### 3. Znak wodny albo papier firmowy z innego PDF

```bash
rsvg-convert -f pdf -o znak.pdf znak.svg                 # A4, półprzezroczysty napis „WZÓR” obrócony o −45°
qpdf enfuse.pdf --overlay znak.pdf --repeat=1 -- ze-znakiem.pdf    # 137 stron w 0,11 s
qpdf list.pdf --underlay papier-firmowy.pdf -- na-papierze.pdf
```

Podgląd strony 2 (`pdftoppm -f 2 -l 2 -r 40`) pokazał czerwony, półprzezroczysty napis „WZÓR” w poprzek
tekstu. `--repeat=1` powtarza stronę 1 nakładki na wszystkich stronach. `--from`/`--to` wybierają strony
docelowe. `--overlay` kładzie nakładkę nad treścią, a `--underlay` pod nią (papier firmowy, tło).
Nakładka jest wektorowa, więc rozmiar rośnie nieznacznie.

### 4. Skany dwustronne: przeplatanie stron

```bash
qpdf --empty --pages enfuse.pdf 1-10:odd -- nieparzyste.pdf
qpdf --empty --pages enfuse.pdf 1-10:even -- parzyste.pdf
qpdf --empty --collate --pages nieparzyste.pdf parzyste.pdf -- przeplecione.pdf     # 10 stron
```

Strona 2 wyniku zgadzała się z oryginalną stroną 2 (`pdftotext`). Przy skanerze, który daje przody
i tyły w odwrotnej kolejności, podaj drugi plik odwrócony: `parzyste.pdf z-1`.

### 5. Podział dużego pliku

```bash
mkdir -p czesci && qpdf --split-pages=50 enfuse.pdf czesci/enfuse-%d.pdf
```

W 0,10 s powstały `enfuse-001-050.pdf`, `enfuse-051-100.pdf` i `enfuse-101-137.pdf`. `%d` zastępowany
jest zakresem stron. Z `--split-pages` bez liczby każda strona trafia do osobnego pliku, co przydaje
się przy wysyłce pojedynczych dokumentów.

### 6. Obrót stron i zrzut struktury do JSON

```bash
qpdf --rotate=+90:1-2 wybor.pdf obrocone.pdf
qpdf --json --json-key=pages obrocone.pdf | jq -c '[.pages[] | .object] | .[0:3]'    # ["3 0 R","4 0 R","5 0 R"]
qpdf --show-object=3 obrocone.pdf | grep -o '/Rotate [0-9]*'                         # /Rotate 90
```

`--rotate` ustawia atrybut `/Rotate`, więc treść nie jest przeliczana i nic nie traci. JSON (format 2)
pozwala skryptom zbadać strony, obiekty i szyfrowanie bez parsowania PDF samodzielnie.

### 7. Hasło dla klienta: szyfrowanie AES-256 z uprawnieniami

```bash
qpdf --encrypt --user-password=klient1 --owner-password=wlasciciel9 --bits=256 \
  --print=none --extract=n --modify=none -- wejscie.pdf szyfr.pdf
qpdf --show-encryption --password=klient1 szyfr.pdf
printf '%s\n' "$HASLO" | qpdf --password-file=- --decrypt szyfr.pdf odszyfrowany.pdf
```

`--show-encryption` pokazał `R = 6` (AES-256), `print high resolution: not allowed`, `extract for any
purpose: not allowed` i `modify other: not allowed`. `--password-file=haslo.txt` skończył się `Permission
denied`, bo profil AppArmor nie pozwala czytać `.txt`. **Podawaj hasło przez stdin (`--password-file=-`)**.
Nie jest wtedy widoczne w `ps` ani w historii powłoki. `--check szyfr.pdf` bez hasła daje `invalid
password` i kod 2.

### 8. Ograniczenia bez hasła użytkownika to nie zabezpieczenie

```bash
qpdf --encrypt --owner-password=tylkowlasciciel --bits=256 --print=none -- wejscie.pdf ograniczony.pdf
qpdf --requires-password ograniczony.pdf; echo "kod=$?"       # 3: otwiera się bez hasła
qpdf --decrypt ograniczony.pdf wolny.pdf                       # kod 0, bez żadnego hasła
qpdf --show-encryption wolny.pdf                               # File is not encrypted
```

PDF z samym hasłem właściciela otwiera każdy, a qpdf zdejmuje ograniczenia bez hasła. Jeśli dokument
ma być naprawdę chroniony, ustaw hasło użytkownika. `--remove-restrictions` dotyczy ograniczeń podpisanych
dokumentów, a nie szyfrowania: na tym pliku szyfrowanie zostało (`R = 6`).

### 9. Naprawa uszkodzonej tablicy odsyłaczy

```bash
qpdf --check zle-xref.pdf; echo "kod=$?"          # WARNING: … file is damaged, xref not found; kod=3
qpdf zle-xref.pdf naprawiony.pdf; echo "kod=$?"    # te same ostrzeżenia, kod=3, plik powstaje
qpdf --check naprawiony.pdf; echo "kod=$?"          # bez błędów, kod=0, 137 stron
```

Plik z zepsutym wskaźnikiem `startxref` qpdf odbudował („Attempting to reconstruct cross-reference
table”). Plik ucięty w połowie, bez słownika trailer, **nie dał się naprawić**: `unable to find trailer
dictionary while recovering damaged file`, kod 2 i brak wyniku. Wtedy poproś o ponowne przesłanie
pliku. W skryptach kod 3 oznacza „naprawione z ostrzeżeniami” (albo `--warning-exit-0`).

### 10. Linearyzacja dla stron WWW

```bash
qpdf --linearize enfuse.pdf enfuse-lin.pdf          # 0,10 s; 1 432 715 → 1 466 092 B
qpdf --check enfuse-lin.pdf | grep linearized        # File is linearized
```

Plik urósł o 2,3% (wcześniej `wejscie.pdf`: 11 818 → 12 957 B), ale przeglądarka pokazuje pierwszą
stronę, zanim pobierze resztę. Ma to sens przy dużych PDF podlinkowanych na stronie.

### 11. Rozmiar: qpdf bezstratnie a gs stratnie

```bash
qpdf --object-streams=generate --recompress-flate --compression-level=9 enfuse.pdf maly.pdf   # 0,15 s
gs -q -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -o gs-ebook.pdf enfuse.pdf                          # 1,45 s
```

qpdf zmniejszył plik z 1 432 715 do 1 424 845 B (−0,5%) bez zmiany treści. gs dał 835 638 B (−42%), bo
przekodował obrazy. Gdy liczy się waga pliku, użyj gs, a qpdf na końcu do `--linearize` i kontroli.
Na małych, już zwięzłych plikach object streams potrafią plik lekko powiększyć (poprzednio 11 818 →
11 926 B).

### 12. Zmiana w miejscu i załączniki

```bash
qpdf --linearize --replace-input zamiana.pdf                    # kod 0, bez plików pośrednich
qpdf faktura.pdf --add-attachment dane.json --description="Dane faktury" --mimetype=application/json -- z-zalacznikiem.pdf
qpdf --list-attachments z-zalacznikiem.pdf                      # dane.json -> 33,0
qpdf --show-attachment=dane.json z-zalacznikiem.pdf             # {"faktura":"FV/1/2026","kwota":123.45}
```

Załącznik JSON w PDF pozwala przekazać dane maszynowe razem z dokumentem dla człowieka (np. fakturę).
Plik załącznika też musi mieć rozszerzenie dozwolone przez AppArmor (`.json`, `.pdf`), inaczej qpdf go
nie przeczyta.

### 13. Postać QDF do ręcznej diagnozy

```bash
qpdf --qdf --object-streams=disable wejscie.pdf qdf.pdf
```

Poprzednio: 11 818 → 20 608 B. Każdy obiekt jest czytelny jako tekst (`%QDF-1.0`), więc można go
przeglądać `grep`-em (np. `/ColorSpace`, `/Rotate`, `/Font`). Służy wyłącznie do diagnozy, nie do
wysyłki.

### 14. Strony w liczbach dla skryptu

```bash
qpdf --show-npages enfuse.pdf                                  # 137
qpdf --show-pages wejscie.pdf                                   # page 1: 3 0 R, content 8 0 R
qpdf --json --json-key=pages enfuse.pdf | jq '.pages | length'   # 137
```

Przydaje się do kontroli przed wysyłką, np. „czy scalony dokument ma sumę stron wejściowych”.

### 15. Zadanie opisane w JSON

```bash
qpdf --job-json-help > wzor-zadania.json       # schemat
qpdf --job-json-file=zadanie.json
```

Całe polecenie (wejście, strony, szyfrowanie, wyjście) można zapisać w pliku `.json` i trzymać w repozytorium
jako powtarzalny przepis. Plik zadania musi mieć rozszerzenie `.json` i leżeć w katalogu dozwolonym
przez AppArmor.

### 16. Pliki poza katalogami AppArmor: pikepdf

```bash
python-druk -c "
import pikepdf
pdf = pikepdf.open('/danaco/programy/katalog/skille/qpdf/proby/wejscie.pdf')
print(pikepdf.__version__, pikepdf.__libqpdf_version__, len(pdf.pages))"
```

Wynik: `10.13.0.post1 12.3.2 1`, czyli plik, którego `qpdf` nie mógł otworzyć (`Permission denied`),
pikepdf odczytał bez problemu. Profil AppArmor dotyczy programu `/usr/bin/qpdf`, a nie biblioteki
w procesie Pythona. Operacje są te same, bo to ten sam silnik: `pdf.pages.extend`, `pdf.save(...,
linearize=True)`, `pikepdf.Encryption(...)`. Obowiązują jednak zwykłe prawa plików.

### 17. Scalanie katalogu z kontrolą liczby stron

```bash
#!/bin/bash
# scal.sh KATALOG WYNIK.pdf — łączy *.pdf z katalogu w kolejności nazw i sprawdza sumę stron
set -euo pipefail
kat=$1 wynik=$2
mapfile -t pliki < <(find "$kat" -maxdepth 1 -name '*.pdf' | sort)
suma=0
for f in "${pliki[@]}"; do suma=$((suma + $(qpdf --show-npages "$f"))); done
qpdf --empty --pages "${pliki[@]}" -- "$wynik"
qpdf --check "$wynik" >/dev/null
[ "$(qpdf --show-npages "$wynik")" -eq "$suma" ] || { echo "zła liczba stron" >&2; exit 1; }
echo "$wynik: ${#pliki[@]} plików, $suma stron"
```

`./scal.sh scal razem.pdf` połączył trzy części `enfuse` i `wejscie.pdf` w 0,31 s i wypisał
`razem.pdf: 4 plików, 138 stron`. `shellcheck` nie zgłosił uwag. Kolejność wyznacza `sort` nazw, więc
numeruj pliki z zerami wiodącymi (`01-`, `02-`). Skrypt przerywa pracę, gdy suma stron się nie zgadza
albo `--check` wykryje błąd.

## Integracja z innymi programami serwera

- **rsvg-convert, typst, tectonic:** tworzenie nakładek, okładek i stron do scalenia (przepis 3).
- **gs:** zmniejszanie (przepis 11), CMYK dla drukarni. **Kolejność:** najpierw gs, potem qpdf
  (`--linearize`, szyfrowanie). Odwrotnie gs zdejmie szyfrowanie i linearyzację.
- **pdftoppm, pdftotext, pdfinfo, pdffonts:** kontrola wizualna i treści po każdej operacji.
- **python-druk (pikepdf):** logika w Pythonie i pliki poza profilem AppArmor (przepis 16).
- **jq:** raporty z `--json`.

## Wydajność

- Operacje strukturalne są bardzo szybkie: wybór stron 0,04 s, overlay na 137 stronach 0,11 s, podział
  0,10 s, linearyzacja 0,10 s, rekompresja 0,15 s (plik 1,4 MB).
- Czas rośnie z liczbą obiektów, a nie z liczbą pikseli. Nawet duże skany przetwarza się w sekundach,
  bo obrazów qpdf nie dekoduje (chyba że `--recompress-flate` lub `--decode-level`).
- `nice` nie jest potrzebne.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `open …: Permission denied` przy dobrych prawach | profil AppArmor (katalog albo rozszerzenie) | kopia do `$TMPDIR` z `.pdf`; pikepdf |
| `--password-file=haslo.txt`: Permission denied | AppArmor nie czyta `.txt` | `--password-file=-` ze stdin |
| `invalid password`, kod 2 | plik zaszyfrowany, brak albo złe hasło | `--password=` / `--password-file=-` |
| `unable to find trailer dictionary …`, kod 2 | plik ucięty, nienaprawialny | nowa kopia pliku |
| kod 3 i `file is damaged` | naprawa z ostrzeżeniami, wynik jest | sprawdź wynik `--check` (0) i wizualnie |
| plik po `--linearize` większy | struktura pomocnicza | to normalne |
| plik po `--object-streams=generate` większy | mały plik, narzut strumieni | porównuj rozmiary; do zdjęć gs |
| „zabezpieczony” PDF otwiera się bez hasła | tylko hasło właściciela | ustaw hasło użytkownika (przepis 8) |
| znak wodny tylko na pierwszej stronie | brak `--repeat=1` | `--overlay znak.pdf --repeat=1 --` |
| brak `--` po liście stron albo opcjach nakładki | parser traktuje dalszy ciąg jako strony | zamykaj `--pages … --`, `--overlay … --`, `--encrypt … --` |

## Checklista

- [ ] Pliki `.pdf` w `$TMPDIR` (AppArmor), a wyniki przeniesione do projektu po sprawdzeniu.
- [ ] `qpdf --check` przed i po operacji, liczba stron zgodna z oczekiwaniem, podgląd przez `pdftoppm`.
- [ ] Hasła przez `--password-file=-`, nigdy w wierszu poleceń, a ochrona dokumentu przez hasło
  użytkownika.
- [ ] Przy zmniejszaniu: najpierw gs, potem qpdf (linearyzacja, szyfrowanie).
- [ ] Skrypty obsługują kody 0, 2 i 3 zgodnie z `--help=exit-status`.

## Ścieżka nauki

1. **Podstawy:** `--check`, `--show-npages`, `--empty --pages`, zakresy (przepisy 1–2, 14).
2. **Układ dokumentu:** overlay i underlay, collate, split, rotate (przepisy 3–6).
3. **Bezpieczeństwo:** szyfrowanie, uprawnienia, hasło przez stdin, słabość samych ograniczeń
   (przepisy 7–8).
4. **Naprawa i optymalizacja:** odbudowa xref, linearyzacja, rekompresja a gs, QDF (przepisy 9–11, 13).
5. **Automatyzacja:** `--replace-input`, załączniki, JSON, zadania `--job-json-file`, pikepdf, skrypt
   scalający z kontrolą (przepisy 12, 15–17). Dokumentacja: `https://qpdf.readthedocs.io`.

## Licencja

qpdf jest wydany na licencji **Apache-2.0** (`qpdf --copyright`), a pikepdf na MPL-2.0. Użycie komercyjne
jest wolne, a przetwarzane dokumenty niczego nie dziedziczą.
