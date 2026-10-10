---
name: python-dokumenty-2
description: "Python 3.13 ze środowiskiem do skryptów na PDF i DOCX: pypdf 6.19 (łączenie, dzielenie, obracanie, szyfrowanie stron), pdfplumber 0.11 (tekst, słowa z położeniem, tabele z liniami i bez), docxtpl 0.20 (umowy i pisma z szablonu DOCX w Jinja2, pętle w wierszach tabeli), pyHanko jako biblioteka (podpis PAdES i walidacja w kodzie), python-pptx, mammoth, MarkItDown. Używaj zawsze, gdy piszesz skrypt, który generuje serię umów z szablonu Worda, wyciąga tabele i współrzędne słów z PDF, składa albo dzieli PDF w pętli, podpisuje PDF z poziomu Pythona, także gdy użytkownik nie wymienia środowiska."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0438
  program: python-dokumenty-2
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-dokumenty-2

Interpreter do własnych skryptów na PDF i DOCX. Gotowe operacje z wiersza poleceń mają własne
programy (`pyhanko`, `markitdown`, `qpdf`); tu sięgaj, gdy potrzebna jest pętla, logika albo
połączenie kilku kroków.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-dokumenty-2` → `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty-2/srodowisko/bin/python` |
| wersja | Python 3.13.15 |
| biblioteki | pypdf 6.19.0, pdfplumber 0.11.10 (pdfminer.six 20260107), docxtpl 0.20.2 (Jinja2 3.1.6), python-docx 1.2.0, pyHanko 0.37.0 (certvalidator 0.32.1), python-pptx 1.0.2, mammoth 1.11.0, markitdown 0.1.8, openpyxl, pandas, xlrd, pillow |
| brak | `pip`, camelot, vobject (są w `python-biuro`) |

## Przepisy

### Seria umów z szablonu DOCX (docxtpl)

```bash przepis
cp "$SKILL_DIR/assets/umowa-szablon.docx" szablon.docx
cat > dane.json <<'EOF'
[{"numer": "1/2026", "klient": "Łódzka Spółka", "pozycje": [{"nazwa": "Usługa A", "kwota": "100,00"}, {"nazwa": "Usługa B", "kwota": "50,00"}]},
 {"numer": "2/2026", "klient": "Gdańskie Biuro", "pozycje": []}]
EOF
python-dokumenty-2 "$SKILL_DIR/scripts/dokumenty_z_szablonu.py" szablon.docx dane.json umowy
python-dokumenty-2 -c "
from docx import Document
d = Document('umowy/1-2026.docx'); print(d.paragraphs[0].text); print([c.text for c in d.tables[0].rows[2].cells])"
# oczekiwane: zapisano umowy/2-2026.docx
# oczekiwane: Umowa nr 1/2026 z Łódzka Spółka
# oczekiwane: ['Usługa B', '50,00']
```

Szablon w `assets/` ma akapit `Umowa nr {{ numer }} z {{ klient }}` i tabelę z pętlą w wierszach:
`{%tr for p in pozycje %}` w wierszu nad wzorcem, `{{ p.nazwa }}` we wzorcu, `{%tr endfor %}` pod
nim. Brakujące pole Jinja2 daje pusty tekst bez błędu — skrypt sprawdza tylko pozostałe znaczniki,
więc kompletność danych sprawdź przed renderem.

### Tabela bez linii i współrzędne słów (pdfplumber)

```bash przepis
printf '#table(columns: 3, stroke: none, [Towar], [Ilość], [Cena], [Śruba], [10], [2,50], [Łożysko], [2], [45,00])\n' > t.typ
typst compile --ignore-system-fonts t.typ t.pdf
python-dokumenty-2 -c "
import pdfplumber
s = pdfplumber.open('t.pdf').pages[0]
print('linie:', s.extract_tables())
t = s.extract_tables({'vertical_strategy': 'text', 'horizontal_strategy': 'text'})[0]
print([w for w in t if any(w)])
w = s.extract_words()[0]; print(w['text'], round(w['x0']), round(w['top']))"
# oczekiwane: linie: []
# oczekiwane: ['Łożysko', '2', '45,00']
# oczekiwane: Towar 76 75
```

Domyślna strategia szuka linii siatki; tabela bez ramek wymaga strategii `text`, która wstawia
puste wiersze między wierszami tekstu — odfiltruj je. Współrzędne są w punktach od lewego górnego
rogu (`top`).

### Kolejność stron, scalanie i hasło (pypdf)

```bash przepis
printf '= Strona A\n#pagebreak()\n= Strona B\n' > d.typ
typst compile --ignore-system-fonts d.typ d.pdf
python-dokumenty-2 -c "
from pypdf import PdfReader, PdfWriter
w = PdfWriter(); w.append('d.pdf', pages=[1]); w.append('d.pdf', pages=[0]); w.write('odwr.pdf')
print([p.extract_text().strip() for p in PdfReader('odwr.pdf').pages])
w = PdfWriter(clone_from='d.pdf'); w.encrypt('tajne', algorithm='AES-256'); w.write('haslo.pdf')
r = PdfReader('haslo.pdf'); print('szyfr:', r.is_encrypted, 'odblokowany:', bool(r.decrypt('tajne')))"
# oczekiwane: ['Strona B', 'Strona A']
# oczekiwane: szyfr: True odblokowany: True
```

### Podpis PAdES z kodu i walidacja (pyHanko)

```bash przepis
umask 077; openssl rand -hex 12 > haslo.txt
openssl req -x509 -newkey rsa:2048 -keyout k.pem -out cert.pem -days 30 -nodes -subj "/CN=Jan Testowy" 2>/dev/null
openssl pkcs12 -export -inkey k.pem -in cert.pem -out podpis.p12 -passout file:haslo.txt
printf '= Umowa\n' > u.typ && typst compile --ignore-system-fonts u.typ u.pdf
# opcja-spoza-pomocy: --powod — scripts/podpisz_i_sprawdz.py --help
python-dokumenty-2 "$SKILL_DIR/scripts/podpisz_i_sprawdz.py" u.pdf u-podp.pdf podpis.p12 haslo.txt cert.pem --powod Akceptacja
# oczekiwane: u-podp.pdf: pole Podpis1, ważny: True, zakres: ENTIRE_FILE
```

Podpis dopisuje się przyrostowo (`IncrementalPdfFileWriter`). Każdy zapis pliku przez pypdf bez
`incremental=True` po podpisie unieważnia podpis. Podpis z wiersza poleceń i jego pułapki opisuje
skill `pyhanko`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| znacznik `{{ pole }}` zostaje w DOCX | Word podzielił znacznik formatowaniem lub autokorektą | wpisz znacznik jednym ciągiem, bez poprawek w środku |
| puste miejsce zamiast wartości | brak pola w danych (Jinja2 nie zgłasza błędu) | sprawdź dane przed renderem |
| pętla w tabeli nie powtarza wiersza | `{% for %}` zamiast `{%tr for %}` | znaczniki `{%tr … %}` w osobnych wierszach tabeli |
| `extract_tables()` zwraca `[]` | tabela bez linii | strategia `text` |
| puste wiersze w tabeli | strategia `text` | filtr `if any(w)` |
| podpis nieważny po zmianie pypdf | plik przepisany | zmiany przed podpisem albo `PdfWriter(…, incremental=True)` |
| `No module named camelot` | biblioteka w innym środowisku | `python-biuro` |

Kiedy co innego: łączenie PDF z wiersza poleceń — `qpdf`, `pdfcpu`; tabele z PDF do CSV — `camelot`;
dokument z szablonu Worda bez kodu — `carbone-render`; Markdown z dokumentu — `markitdown`.

## Pliki paczki

- `scripts/dokumenty_z_szablonu.py` — seria DOCX z szablonu docxtpl i listy JSON z kontrolą
  pozostałych znaczników.
- `scripts/podpisz_i_sprawdz.py` — podpis PAdES w skrypcie z natychmiastową walidacją (kod 1 przy
  podpisie nieważnym lub niepełnym).
- `assets/umowa-szablon.docx` — wzorzec szablonu z polami i pętlą w tabeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-dokumenty-2` · danaco-id-0438 · plik `SKILL.md`
