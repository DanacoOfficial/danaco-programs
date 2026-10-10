---
name: python-biuro
description: "Python 3.13 ze środowiskiem biurowym: camelot (tabele z PDF), docxcompose i python-docx (DOCX), extract-msg (poczta Outlook .msg), vobject (vCard i iCalendar), msoffcrypto-tool (pliki Office z hasłem), oletools, pandas i openpyxl. Używaj zawsze, gdy piszesz własny skrypt na tych bibliotekach: import kontaktów z CSV do vCard, zaproszenie .ics na spotkanie, odczyt wizytówek .vcf, odszyfrowanie DOCX lub XLSX z hasłem, tabele z PDF prosto do pandas, także gdy użytkownik nie wymienia środowiska. Gotowe polecenia mają własne skille: camelot, docxcompose, extract_msg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0436
  program: python-biuro
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-biuro

Interpreter Pythona z bibliotekami do dokumentów biurowych. Sięgaj po niego, gdy gotowe polecenie
nie wystarcza i potrzebny jest własny skrypt. Środowisko nie ma `pip` — nie doinstalujesz w nim
pakietu; brakująca biblioteka oznacza inne środowisko (`python-dokumenty-2`, `python-formaty`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-biuro` → `/danaco-nexus/danaco-programs/dokumenty/python-biuro/srodowisko/bin/python` |
| wersja | Python 3.13.15 |
| biblioteki | camelot-py 2.0.0, docxcompose 2.2.0, python-docx 1.2.0, extract-msg 0.56.1, vobject 0.9.9, msoffcrypto-tool 6.0.0, oletools 0.60.2, pandas 3.0.6, openpyxl 3.1.5, pypdfium2 5.13.0, pytz, python-dateutil |
| polecenia środowiska w PATH | `camelot`, `docxcompose`, `extract_msg` (osobne skille) |
| brak | `pip`, matplotlib, reportlab, pypdf |

Wersję biblioteki sprawdzisz tak:
`python-biuro -c "import importlib.metadata as m; print(m.version('vobject'))"`.

## Przepisy

### Wizytówka vCard: zapis i kontrola odczytu

```bash przepis
python-biuro - <<'EOF'
import vobject
c = vobject.vCard()
c.add("n").value = vobject.vcard.Name(family="Nowak", given="Anna")
c.add("fn").value = "Anna Nowak"
t = c.add("tel"); t.value = "+48601111222"; t.type_param = "CELL"
c.add("org").value = ["Łódzka Spółka"]
open("anna.vcf", "w", encoding="utf-8").write(c.serialize())
k = vobject.readOne(open("anna.vcf", encoding="utf-8").read())
print(k.fn.value, k.org.value, k.tel.value)
EOF
head -2 anna.vcf
# oczekiwane: Anna Nowak ['Łódzka Spółka'] +48601111222
# oczekiwane: VERSION:3.0
```

Wizytówka do importu potrzebuje `FN` i `N` (bez `N` część klientów pokazuje pustą nazwę), telefonu
w zapisie E.164 i typu (`CELL`, `WORK`). Pole `org` jest listą, `fn` napisem — `k.org.value.lower()`
kończy się `AttributeError`.

### Kontakty z CSV do pliku .vcf

```bash przepis
printf 'imie,nazwisko,telefon,email,firma\nAnna,Nowak,601 111 222,anna@example.pl,Łódzka Spółka\nJan,Żółć,0048601222333,,\n' > k.csv
python-biuro "$SKILL_DIR/scripts/kontakty_csv_do_vcf.py" k.csv kontakty.vcf
grep -c BEGIN:VCARD kontakty.vcf
grep TEL kontakty.vcf
# oczekiwane: zapisano 2 wizytówek do kontakty.vcf, pominięto 0
# oczekiwane: TEL;TYPE=CELL:+48601222333
```

Skrypt normalizuje numery do `+48…`, pomija wiersze bez imienia i nazwiska (kod 1, opis na stderr)
i każdą wizytówkę sprawdza odczytem.

### Zaproszenie .ics ze strefą Europe/Warsaw

```bash przepis
python-biuro - <<'EOF'
import datetime, pytz, vobject
cal = vobject.iCalendar()
ev = cal.add("vevent")
ev.add("uid").value = "spotkanie-2026-10-12@danaco"
ev.add("summary").value = "Spotkanie w Łodzi"
ev.add("location").value = "Łódź, ul. Piotrkowska 1"
waw = pytz.timezone("Europe/Warsaw")
ev.add("dtstart").value = waw.localize(datetime.datetime(2026, 10, 12, 9, 0))
ev.add("dtend").value = waw.localize(datetime.datetime(2026, 10, 12, 10, 0))
open("spotkanie.ics", "w", encoding="utf-8").write(cal.serialize())
EOF
grep DTSTART spotkanie.ics
# oczekiwane: DTSTART;TZID=Europe/Warsaw:20261012T090000
```

Strefę podawaj przez `pytz`. `zoneinfo.ZoneInfo("Europe/Warsaw")` i `dateutil.tz.gettz` dają
w vobject `TZID=CET` — kalendarz odbiorcy może wtedy źle przeliczyć godzinę po zmianie czasu.

### Plik Office z hasłem: odszyfrowanie

```bash przepis
python-biuro - <<'EOF'
import msoffcrypto; from docx import Document
from msoffcrypto.format.ooxml import OOXMLFile
d = Document(); d.add_paragraph("Poufne"); d.save("jawny.docx")
with open("jawny.docx", "rb") as src, open("haslo.docx", "wb") as out:
    OOXMLFile(src).encrypt("tajne", out)
plik = msoffcrypto.OfficeFile(open("haslo.docx", "rb"))
print("zaszyfrowany:", plik.is_encrypted())
plik.load_key(password="tajne")
with open("odszyfrowany.docx", "wb") as out:
    plik.decrypt(out)
print(Document("odszyfrowany.docx").paragraphs[0].text)
EOF
# oczekiwane: zaszyfrowany: True
# oczekiwane: Poufne
```

Działa dla DOCX, XLSX i PPTX z hasłem otwarcia oraz starszych DOC i XLS. Hasło podaje
właściciel pliku — trzymaj je w zmiennej środowiskowej, nie w skrypcie.

### Tabele z PDF prosto do pandas

```bash przepis
cat > t.typ <<'EOF'
#table(columns: 2, stroke: 0.5pt, [Pozycja], [Kwota], [Usługa], [100,00])
EOF
typst compile --ignore-system-fonts t.typ t.pdf
python-biuro -c "
import camelot
df = camelot.read_pdf('t.pdf', pages='1-end')[0].df
df.columns = df.iloc[0]; df = df[1:]
print(df.iloc[0]['Pozycja'])"
# oczekiwane: Usługa
```

Pełne zasady trybów, sklejania tabel wielostronicowych i kontroli sumy opisuje skill `camelot`.

## Inne biblioteki środowiska

- `docxcompose.composer.Composer` z `python-docx` — scalanie DOCX w skrypcie (skill `docxcompose`).
- `extract_msg.openMsg("plik.msg")` — poczta Outlook (skill `extract_msg`).
- `oletools`: `olevba plik.docm` wypisuje makra VBA, `oleid plik.doc` ocenia ryzyko pliku —
  szersza analiza makr należy do dziedziny bezpieczeństwa.
- `openpyxl` i `pandas` — zapis wyników do XLSX (`df.to_excel`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No module named pip` | środowisko zamknięte | inne środowisko z potrzebną biblioteką |
| `TZID=CET` w pliku .ics | strefa z `zoneinfo` albo `dateutil` | `pytz.timezone("Europe/Warsaw").localize(...)` |
| pusta nazwa po imporcie vCard | brak pola `N` | dodaj `N` i `FN` |
| `AttributeError` na `org.value` | pole strukturalne to lista | `k.org.value[0]` |
| `msoffcrypto.exceptions.InvalidKeyError` | złe hasło | sprawdź hasło; plik bez hasła ma `is_encrypted()` = False |
| `ModuleNotFoundError: matplotlib` | brak w środowisku | wykresy w `python-dane` |

Kiedy co innego: tabele z położeniem słów i tekst PDF — `python-dokumenty-2`; XLSX, ODS i inne
formaty danych — `python-formaty`; konwersja dokumentów — `pandoc` albo `libreoffice`.

## Pliki paczki

- `scripts/kontakty_csv_do_vcf.py` — sięgnij przy imporcie listy kontaktów z CSV lub arkusza do
  telefonu, Google albo Outlooka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-biuro` · danaco-id-0436 · plik `SKILL.md`
