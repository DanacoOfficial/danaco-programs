---
name: qpdf
description: "qpdf 12.3.2 przekształca strukturę PDF bez zmiany treści i bez utraty jakości: łączenie i wybór stron (--pages), podział, obrót, przeplatanie skanów dwustronnych, znak wodny i papier firmowy (overlay, underlay), szyfrowanie AES-256 z uprawnieniami i zdejmowanie haseł, naprawa uszkodzonych plików, kontrola (--check), linearyzacja do szybkiego podglądu w WWW, załączniki, zrzut struktury do JSON. Sięgaj po ten skill przy zleceniach: połącz PDF, wytnij strony, hasło na PDF, zdejmij hasło, napraw PDF, znak wodny w PDF, linearyzacja. Stemple i walidacja strict to pdfcpu, formularze FDF to pdftk, impozycja to pdfimpose. Profil AppArmor ogranicza qpdf do plików .pdf, .qdf i .json w wybranych katalogach."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program qpdf: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0444
  program: qpdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "12.3.2"
---

# qpdf

Skill programu `qpdf`: struktura PDF bez zmiany treści. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/`, `scripts/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `qpdf`

`qpdf` przekształca strukturę pliku PDF: strony, obiekty, strumienie, szyfrowanie, linearyzację i załączniki.
Treści nie renderuje ani nie rysuje, więc nic nie traci na jakości.

Co robi `qpdf`:

- łączy dokumenty i wybiera strony (umowa i załączniki, oferta z okładką),
- dzieli duży PDF na części i obraca strony,
- przeplata strony ze skanów dwustronnych,
- nakłada znak wodny lub papier firmowy z osobnego PDF,
- zakłada i zdejmuje hasła, ustawia uprawnienia (AES-256),
- naprawia uszkodzone tablice odsyłaczy i sprawdza spójność (`--check`),
- linearyzuje pliki dla przeglądarek,
- dodaje załączniki (na przykład dane faktury w JSON),
- zrzuca strukturę do JSON.

Czego `qpdf` nie robi:

- nie renderuje stron i nie wyciąga tekstu (to `pdftotext`, `pdftoppm`, `mutool`),
- nie zmienia treści strony ani nie pisze po PDF (to `mutool`, `weasyprint`, `python-druk`),
- nie zmniejsza plików ze zdjęciami tak jak `gs` (przekodowuje obrazy tylko `gs`),
- nie tworzy PDF od zera z tekstu (to `typst`, `tectonic`, `pandoc`).

## 2. Kiedy użyć `qpdf`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| naprawa uszkodzonego PDF | `qpdf` |
| hasło na PDF albo jego zdjęcie | `qpdf --encrypt`, `--decrypt` |
| połącz pliki PDF bez utraty jakości | `qpdf --empty --pages` |
| linearyzacja do szybkiego otwierania w przeglądarce | `qpdf --linearize` |
| zmniejszenie PDF ze zdjęciami | `gs -dPDFSETTINGS=/ebook` |
| stemple, znaki wodne i walidacja strict | `pdfcpu` |
| wypełnianie formularzy FDF | `pdftk` |
| impozycja | `pdfimpose` |
| tekst, obrazy, podgląd strony | `pdftotext`, `pdfimages`, `pdftoppm`, `pdfinfo` |
| logika w Pythonie, pliki spoza katalogów AppArmor | `python-druk` (pikepdf) |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `qpdf` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/qpdf` (`/usr/bin/qpdf`, pakiet systemowy) |
| wersja | `qpdf --version` zwraca 12.3.2 |
| licencja | `qpdf --copyright`: Apache-2.0 |
| dziedzina w rejestrze | dokumenty |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| pomoc | `qpdf --help`, `--help=all`, `--help=--opcja`, `--help=exit-status` |
| powiązane programy | `pdfcpu`, `pdftk`, `pdfimpose`, `verapdf` |

Gdzie działa:

- na `danaco-nexus` polecenie `qpdf` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

### Profil AppArmor

`qpdf` ma własny profil AppArmor, niezależny od uprawnień plików. Dozwolone są tylko pliki z rozszerzeniem
`.pdf`, `.qdf` i `.json` oraz pliki tymczasowe `~qpdf-temp#` i `~qpdf-orig#`, w `$TMPDIR` kont
(`/danaco-nexus/danaco-cache/konta/*/tmp/`), w `/tmp`, `/var/tmp`, `/mnt`, `/media`, w niekropkowanych ścieżkach `$HOME` i w
wybranych katalogach aplikacji Nexus. `Permission denied` przy poprawnych uprawnieniach oznacza AppArmor:
skopiuj plik do `$TMPDIR` pod nazwą z `.pdf`. Pełny opis: `references/apparmor-i-pliki-robocze.md`.

## 4. Składnia i opcje

```bash
qpdf [opcje] wejscie.pdf [wyjscie.pdf]
qpdf --empty --pages umowa.pdf zalacznik.pdf -- razem.pdf
```

| Grupa | Opcje |
|---|---|
| kontrola | `--check`, `--show-npages`, `--show-pages`, `--show-encryption`, `--requires-password`, `--json`, `--json-key=` |
| strony | `--empty --pages PLIK [ZAKRES] ... --`, `--collate`, `--split-pages[=N]`, `--rotate=[+\|-]kąt[:zakres]` |
| nakładanie | `--overlay PLIK --`, `--underlay PLIK --`, `--repeat=`, `--from=`, `--to=` |
| szyfrowanie | `--encrypt ... --`, `--decrypt`, `--password=`, `--password-file=PLIK\|-`, `--bits=256`, `--print=`, `--extract=`, `--modify=` |
| rozmiar i struktura | `--object-streams=`, `--recompress-flate`, `--compression-level=9`, `--linearize`, `--qdf` |
| załączniki | `--add-attachment`, `--list-attachments`, `--show-attachment=` |
| zapis | `--replace-input`, `--warning-exit-0`, `--job-json-file=` |

Kody wyjścia: 0 brak błędów i ostrzeżeń, 2 błędy (pliku wynikowego nie ma), 3 ostrzeżenia przy udanym zapisie
(na przykład naprawa uszkodzonej tablicy xref). Strony i nakładki: `references/strony-nakladki-i-podzial.md`.
Szyfrowanie, naprawa i rozmiar: `references/szyfrowanie-naprawa-i-rozmiar.md`.

## 5. Zasady działania

1. Przy `--pages` podaj `--empty` albo plik bazowy i zakończ listę znakiem `--`; inaczej metadane i formularze
   bierze pierwszy plik.
2. Kod wyjścia 3 oznacza ostrzeżenia przy udanym zapisie: w skryptach sprawdź komunikat, nie traktuj go jak
   błędu (albo `--warning-exit-0`).
3. Hasło podawaj przez `--password-file=-` ze standardowego wejścia, nie przez `--password=`: trafia do historii
   powłoki i listy procesów.
4. Ochrona dokumentu wymaga hasła użytkownika; samo hasło właściciela otwiera każdy i qpdf zdejmuje ograniczenia.
5. Pracuj w `$TMPDIR` z plikami `.pdf` (AppArmor) i wyniki przenoś do projektu od razu.
6. Przy zmniejszaniu: najpierw `gs`, potem `qpdf` (linearyzacja, szyfrowanie); odwrotnie `gs` zdejmie oba.
7. `qpdf --check` sprawdza strukturę, nie wygląd: stronę obejrzyj przez `pdftoppm`.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/wejscie.pdf` ma 1 stronę (11 818 B); `assets/dane-faktury.json` zawiera dane faktury.

### Przepis 1: wersja programu

```bash przepis
qpdf --version
# oczekiwane: qpdf version 12.3
```

### Przepis 2: kontrola pliku

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --check wejscie.pdf; echo kod=$?
# oczekiwane: No syntax or stream encoding errors found
# oczekiwane: kod=0
```

### Przepis 3: łączenie i wybór stron

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --empty --pages wejscie.pdf wejscie.pdf -- razem.pdf
echo strony=$(qpdf --show-npages razem.pdf)
qpdf --empty --pages razem.pdf 1 -- pierwsza.pdf
echo wybrana=$(qpdf --show-npages pierwsza.pdf)
# oczekiwane: strony=2
# oczekiwane: wybrana=1
```

### Przepis 4: podział na strony

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --empty --pages wejscie.pdf wejscie.pdf -- razem.pdf
qpdf --split-pages razem.pdf cz-%d.pdf
find . -maxdepth 1 -name 'cz-*.pdf' | wc -l
# oczekiwane: 2
```

### Przepis 5: hasło AES-256 i podanie hasła przez stdin

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --encrypt --user-password=klient1 --owner-password=wlasciciel9 --bits=256 --print=none -- wejscie.pdf szyfr.pdf
qpdf --show-encryption --password=klient1 szyfr.pdf
qpdf --check szyfr.pdf 2>&1 | grep -o 'invalid password'
printf 'klient1\n' | qpdf --password-file=- --decrypt szyfr.pdf odszyfrowany.pdf
echo odszyfrowany=$(qpdf --show-npages odszyfrowany.pdf)
# oczekiwane: R = 6
# oczekiwane: invalid password
# oczekiwane: odszyfrowany=1
```

### Przepis 6: samo hasło właściciela nie chroni

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --encrypt --owner-password=tylkowlasciciel --bits=256 --print=none -- wejscie.pdf ograniczony.pdf
qpdf --requires-password ograniczony.pdf; echo kod=$?
qpdf --decrypt ograniczony.pdf wolny.pdf
qpdf --show-encryption wolny.pdf
# oczekiwane: kod=3
# oczekiwane: File is not encrypted
```

### Przepis 7: linearyzacja

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --linearize wejscie.pdf lin.pdf
qpdf --check lin.pdf | grep 'File is linearized'
# oczekiwane: File is linearized
```

### Przepis 8: obrót i postać QDF

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
qpdf --rotate=+90:1 wejscie.pdf obr.pdf
qpdf --qdf --object-streams=disable obr.pdf qdf.pdf
grep -a -o '/Rotate [0-9]*' qdf.pdf
grep -a -q '%QDF-1.0' qdf.pdf && echo qdf-ok
# oczekiwane: /Rotate 90
# oczekiwane: qdf-ok
```

### Przepis 9: załącznik JSON

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf $SKILL_DIR/assets/dane-faktury.json .
qpdf wejscie.pdf --add-attachment dane-faktury.json --description="Dane faktury" --mimetype=application/json -- z-zalacznikiem.pdf
qpdf --list-attachments z-zalacznikiem.pdf
qpdf --show-attachment=dane-faktury.json z-zalacznikiem.pdf
# oczekiwane: dane-faktury.json
# oczekiwane: FV/1/2026
```

### Przepis 10: znak wodny z osobnego PDF

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
cat > znak.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="595" height="842" viewBox="0 0 595 842">
  <text x="100" y="500" font-size="96" fill="red" fill-opacity="0.3" transform="rotate(-45 300 421)">WZÓR</text>
</svg>
EOF
rsvg-convert -f pdf -o znak.pdf znak.svg
qpdf wejscie.pdf --overlay znak.pdf --repeat=1 -- ze-znakiem.pdf
qpdf --check ze-znakiem.pdf > /dev/null && echo znak-nalozony
# oczekiwane: znak-nalozony
```

### Przepis 11: scalanie katalogu z kontrolą liczby stron

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
mkdir scal
cp wejscie.pdf scal/01-a.pdf
cp wejscie.pdf scal/02-b.pdf
cp wejscie.pdf scal/03-c.pdf
bash $SKILL_DIR/scripts/scal-katalog.sh scal razem.pdf
# oczekiwane: razem.pdf: 3 plików, 3 stron
```

### Przepis 12: pikepdf na tym samym silniku

```bash przepis
cp $SKILL_DIR/assets/wejscie.pdf .
python-druk -c "
import pikepdf
pdf = pikepdf.open('wejscie.pdf')
print(pikepdf.__libqpdf_version__, len(pdf.pages))"
# oczekiwane: 12.3.2 1
```

### Przepis 13: rozmiar po rekompresji

```bash przepis-bez-uruchomienia
# powód: wynik zależy od zawartości dużego pliku PDF ze zdjęciami (pomiar na pliku 1,4 MB: tylko 0,5 procent)
qpdf --object-streams=generate --recompress-flate --compression-level=9 duzy.pdf maly.pdf
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `open ...: Permission denied` przy dobrych prawach | profil AppArmor | kopia do `$TMPDIR` z `.pdf`; `pikepdf` |
| `--password-file=haslo.txt`: Permission denied | AppArmor nie czyta `.txt` | `--password-file=-` |
| `invalid password`, kod 2 | brak albo złe hasło | `--password=` lub `--password-file=-` |
| `unable to find trailer dictionary`, kod 2 | plik ucięty | nowa kopia |
| kod 3 i `file is damaged` | naprawa z ostrzeżeniami | `--check` (0) i podgląd wizualny |
| „zabezpieczony” PDF otwiera się bez hasła | tylko hasło właściciela | hasło użytkownika |
| znak wodny tylko na pierwszej stronie | brak `--repeat=1` | `--overlay znak.pdf --repeat=1 --` |
| brak `--` po liście stron | parser traktuje dalszy ciąg jako strony | zamykaj `--pages ... --` |
| plik po `--linearize` większy | struktura pomocnicza | to normalne |
| metadane z pierwszego pliku | brak `--empty` | `--empty --pages ...` |

## 8. Weryfikacja wyniku

1. `qpdf --check wynik.pdf` zwraca kod 0 (albo 3 po naprawie z ostrzeżeniami).
2. Liczba stron zgodna z oczekiwaniem: `qpdf --show-npages`.
3. Podgląd wizualny: `pdftoppm -r 40 -png -f 1 -l 1 wynik.pdf podglad`.
4. Szyfrowanie: `qpdf --show-encryption --password=... wynik.pdf` (`R = 6`).
5. Linearyzacja: `qpdf --check wynik.pdf` zawiera „File is linearized”.
6. Wynik przeniesiony z `$TMPDIR` do projektu przed upływem dwóch dni.

## 9. Scenariusze zleceń

### Scenariusz A: połączenie umowy z załącznikami

1. Skopiuj pliki do `$TMPDIR`.
2. `qpdf --empty --pages umowa.pdf zalacznik1.pdf zalacznik2.pdf -- razem.pdf`.
3. Sprawdź liczbę stron i `--check`.

### Scenariusz B: PDF z hasłem dla klienta

1. `qpdf --encrypt --user-password=... --owner-password=... --bits=256 -- we.pdf wy.pdf`.
2. Hasła przekaż osobnym kanałem; w skryptach hasło ze zmiennej przez stdin.
3. `--show-encryption` potwierdza `R = 6`.

### Scenariusz C: naprawa uszkodzonego PDF

1. `qpdf --check plik.pdf`.
2. `qpdf plik.pdf naprawiony.pdf` (kod 3 oznacza naprawę z ostrzeżeniami).
3. `qpdf --check naprawiony.pdf` i podgląd.

### Scenariusz D: znak wodny na wszystkich stronach

1. Przygotuj `znak.pdf` (na przykład z SVG programem `rsvg-convert`).
2. `qpdf plik.pdf --overlay znak.pdf --repeat=1 -- wynik.pdf`.

### Scenariusz E: PDF na stronę WWW

1. `qpdf --linearize plik.pdf plik-lin.pdf`.
2. Sprawdź „File is linearized”.

## 10. Lista kontrolna

- [ ] pliki `.pdf` w `$TMPDIR`,
- [ ] `--check` przed i po operacji,
- [ ] liczba stron zgodna,
- [ ] hasła przez stdin,
- [ ] ochrona dokumentu przez hasło użytkownika,
- [ ] skrypty obsługują kody 0, 2 i 3.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| xref | tablica odsyłaczy do obiektów PDF |
| linearyzacja | układ pliku pozwalający pokazać pierwszą stronę przed pobraniem reszty |
| overlay, underlay | nakładka nad treścią i pod treścią |
| hasło użytkownika | hasło wymagane do otwarcia dokumentu |
| hasło właściciela | hasło do zmiany uprawnień |
| QDF | postać pliku czytelna jako tekst, do diagnozy |
| AppArmor | mechanizm ograniczający pliki dostępne dla programu |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| kontrola | `qpdf --check plik.pdf` |
| liczba stron | `qpdf --show-npages plik.pdf` |
| połączenie | `qpdf --empty --pages a.pdf b.pdf -- wynik.pdf` |
| wybór stron | `qpdf --empty --pages a.pdf 1-3,z -- wynik.pdf` |
| podział | `qpdf --split-pages=50 a.pdf cz-%d.pdf` |
| obrót | `qpdf --rotate=+90:1-2 a.pdf wynik.pdf` |
| hasło | `qpdf --encrypt ... -- a.pdf wynik.pdf` |
| zdjęcie hasła | `printf '%s\n' "$HASLO" \| qpdf --password-file=- --decrypt a.pdf wynik.pdf` |
| linearyzacja | `qpdf --linearize a.pdf wynik.pdf` |
| struktura | `qpdf --json --json-key=pages a.pdf` |

## 13. Wzorce wywołań

Połączenie umowy z załącznikiem:

```bash
qpdf --empty --pages umowa.pdf zalacznik.pdf -- razem.pdf
```

Skan dwustronny:

```bash
qpdf --empty --pages skan.pdf 1-10:odd -- nieparzyste.pdf
qpdf --empty --pages skan.pdf 1-10:even -- parzyste.pdf
qpdf --empty --collate --pages nieparzyste.pdf parzyste.pdf -- przeplecione.pdf
```

Podział na części po 50 stron:

```bash
mkdir -p czesci
qpdf --split-pages=50 duzy.pdf czesci/duzy-%d.pdf
```

Zdjęcie hasła ze zmiennej:

```bash
printf '%s\n' "$HASLO" | qpdf --password-file=- --decrypt szyfr.pdf odszyfrowany.pdf
```

Ścieżki i nazwy zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Permission denied.** Plik poza katalogami AppArmor lub bez rozszerzenia `.pdf`: kopia do `$TMPDIR`.
2. **invalid password.** Hasło brakujące lub błędne.
3. **Kod 2 bez wyniku.** Plik nienaprawialny; poproś o nową kopię.
4. **Kod 3.** Naprawa z ostrzeżeniami; sprawdź `--check` i podgląd.
5. **Strony w złej kolejności.** Kolejność argumentów wyznacza kolejność stron.
6. **Metadane z pierwszego pliku.** Dodaj `--empty`.

## 15. Szablon notatki z przetwarzania PDF

1. Pliki wejściowe i ich liczby stron.
2. Polecenie `qpdf` dosłownie (bez haseł).
3. Kod wyjścia i ostrzeżenia.
4. Wynik `--check` i liczba stron wyniku.
5. Miejsce zapisu wyniku.

Zasady notatki: hasła nie trafiają do notatki.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| plik ma być mniejszy | `gs`, potem `qpdf --linearize` |
| plik poza katalogami AppArmor | kopia do `$TMPDIR` lub `pikepdf` |
| dokument ma być chroniony | hasło użytkownika AES-256 |
| plik uszkodzony | `qpdf` bez opcji (naprawa), kontrola |
| potrzebna zmiana treści | inne narzędzie (`mutool`, `weasyprint`) |
| wiele plików z katalogu | `scripts/scal-katalog.sh` |

## 17. Czego nie robić

- Nie podawaj haseł w wierszu poleceń (`--password=`).
- Nie licz na ochronę samym hasłem właściciela.
- Nie zostawiaj wyników w `$TMPDIR` dłużej niż dwa dni.
- Nie szyfruj przed zmniejszaniem plików programem `gs`.
- Nie traktuj kodu 3 jak błędu bez przeczytania komunikatu.

## 18. Pomiary

Sprawdzone 29.09.2026:

| Operacja | Wynik |
|---|---|
| wybór 5 stron z pliku 137-stronicowego | 0,04 s |
| nakładka na 137 stronach | 0,11 s |
| podział 137 stron na 3 pliki | 0,10 s |
| linearyzacja pliku 1,4 MB | 0,10 s, 1 432 715 na 1 466 092 B |
| rekompresja | 0,15 s, −0,5 procent |
| `gs -dPDFSETTINGS=/ebook` | 1,45 s, −42 procent |

## 19. Łączenie z innymi programami

- `rsvg-convert`, `typst`, `tectonic`: strony do scalenia, nakładki.
- `gs`: zmniejszanie plików i CMYK dla drukarni.
- `pdftoppm`, `pdftotext`, `pdfinfo`: kontrola wyniku.
- `python-druk` (pikepdf): logika w Pythonie, pliki poza AppArmor.
- `jq`: raporty z `--json`.
- `pdfcpu`, `pdftk`, `pdfimpose`, `verapdf`: operacje, których `qpdf` nie obejmuje.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Połącz te PDF-y” | `qpdf --empty --pages ... -- razem.pdf` |
| „Wytnij strony 3 do 5” | `qpdf --empty --pages a.pdf 3-5 -- wynik.pdf` |
| „Zdejmij hasło” | `--password-file=-` ze stdin i `--decrypt` |
| „Ten PDF się nie otwiera” | `--check`, naprawa, podgląd |
| „PDF na stronę WWW” | `--linearize` |

Po każdym zleceniu zapisz w raporcie: polecenie bez haseł, kod wyjścia, liczbę stron i wynik kontroli.

## 21. Kolejność pracy od początku

1. Skopiuj pliki `.pdf` do `$TMPDIR`.
2. `qpdf --check` źródeł.
3. Operacja.
4. `qpdf --check` wyniku, liczba stron, podgląd.
5. Przenieś wynik do projektu.

## 22. Licencja programu

`qpdf`: Apache-2.0 (`qpdf --copyright`), użycie komercyjne wolne. `pikepdf`: MPL-2.0. Przetwarzane dokumenty
niczego nie dziedziczą.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/apparmor-i-pliki-robocze.md` | gdy pojawia się `Permission denied`, planujesz miejsce pracy albo trzeba użyć `pikepdf` |
| `references/strony-nakladki-i-podzial.md` | gdy łączysz, dzielisz, obracasz strony, nakładasz znak wodny lub dodajesz załączniki |
| `references/szyfrowanie-naprawa-i-rozmiar.md` | gdy zakładasz lub zdejmujesz hasło, naprawiasz plik, linearyzujesz albo zmniejszasz rozmiar |
| `scripts/scal-katalog.sh` | gdy trzeba scalić pliki PDF z katalogu z kontrolą liczby stron (przepis 11) |
| `assets/wejscie.pdf` | gdy potrzebujesz jednostronicowego pliku PDF do prób (przepisy 2 do 12) |
| `assets/dane-faktury.json` | gdy potrzebujesz pliku danych do załącznika (przepis 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qpdf` · danaco-id-0444 · plik `SKILL.md`
