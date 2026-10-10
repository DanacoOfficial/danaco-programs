---
name: carbone-render
description: "Wypełnia szablon DOCX, ODT, XLSX albo PPTX ze znacznikami {d.pole} danymi z JSON i zapisuje wynik jako PDF, DOCX, ODT albo TXT (Carbone 3.8.2): pętle po pozycjach, warunki, polskie formaty kwot i dat. Używaj zawsze, gdy zadanie brzmi: wygeneruj fakturę, umowę, raport albo certyfikat z danych, seria pism do wielu klientów z jednego wzoru, wypełnij dokument Worda danymi i zapisz jako PDF, korespondencja seryjna, także gdy użytkownik nie wymienia Carbone. Sama konwersja bez danych to libreoffice, dokument projektowany od zera to typst albo weasyprint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0377
  program: carbone-render
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.8.2"
---

# carbone-render

Szablon biurowy plus dane JSON daje gotowy dokument. Szablon ma tylko wyświetlać — sumy, VAT
i kwoty słownie licz w danych, a każdy wynik sprawdzaj skryptem kontroli, bo błędy szablonu
(literówka w polu, pętla z jednym wierszem) kończą się kodem 0 i pustym miejscem w dokumencie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `carbone-render szablon dane.json wynik` → nakładka `/danaco-nexus/danaco-programs/bin/carbone-render` → `dokumenty/carbone/program/carbone-render.mjs` (Node 26) |
| biblioteka | Carbone 3.8.2 |
| ustawienia stałe | `lang: 'pl'`, strefa `Europe/Warsaw`, waluta PLN |
| formaty wyjścia | z rozszerzenia: `pdf`, `docx`, `odt`, `txt` dla szablonu tekstowego; `xlsx` tylko z szablonu XLSX |
| czas | DOCX 0,4 s; PDF około 3 s (uruchamia LibreOffice bez okna) |
| kody wyjścia | 0 zapisano; 1 błąd (`Blad: …` albo surowy `SyntaxError` przy złym JSON); 2 brak argumentów |

## Przepisy

### Faktura z pętlą po pozycjach do DOCX i PDF

```bash przepis
cp "$SKILL_DIR/assets/faktura-szablon.docx" szablon.docx
cat > dane.json <<'EOF'
{"numer":"FV/1/2026","data":"2026-10-02","nabywca":{"nazwa":"Łódzka Spółka"},"poz":[{"nazwa":"Usługa A","ilosc":2,"netto":1234567.89},{"nazwa":"Usługa B","ilosc":1,"netto":100}],"brutto":1234667.89}
EOF
carbone-render szablon.docx dane.json faktura.docx
carbone-render szablon.docx dane.json faktura.pdf
pdftotext faktura.pdf - | grep -E 'października|Usługa B|1 234 567,89'
# limit: 300
# oczekiwane: Zapisano faktura.pdf
# oczekiwane: Faktura FV/1/2026 z dnia 2 października 2026
# oczekiwane: Usługa B
# oczekiwane: 1 234 567,89 zł
```

Szablon w `assets/` ma tabelę z wierszami `{d.poz[i].…}` i `{d.poz[i+1].…}`, kwoty `formatC()`
i datę `formatD(LL)`. Otwórz go, gdy budujesz własny wzór.

### Kontrola wyniku: pozostałości szablonu i niewypełnione pola

```bash przepis
cat > dane.json <<'EOF'
{"numer":"FV/1/2026","data":"2026-10-02","nabywca":{"nazwa":"Łódzka Spółka"},"poz":[{"nazwa":"Usługa A","ilosc":2,"netto":1234567.89},{"nazwa":"Usługa B","ilosc":1,"netto":100}],"brutto":1234667.89}
EOF
python-biuro -c "
from docx import Document
d = Document(); d.add_paragraph('Pozycja: {d.poz[i].nazwa}'); d.add_paragraph('Termin: {d.termin}'); d.save('zly.docx')"
carbone-render zly.docx dane.json zly.docx.wynik.docx
python3 "$SKILL_DIR/scripts/kontrola_wyniku.py" zly.docx.wynik.docx dane.json || echo "kod=$?"
# oczekiwane: UWAGA: etykieta bez wartości: 'Termin:'
# oczekiwane: nie znaleziono w dokumencie: d.poz[1].nazwa = 'Usługa B'
# oczekiwane: kod=1
```

Szablon ma pętlę z jednym wierszem (renderuje tylko pierwszą pozycję) i pole spoza danych — Carbone
kończy oba przypadki kodem 0. Skrypt wykrywa też pozostałe znaczniki `{d.…`, `undefined`, `NaN`
i liczby w zapisie `1,234.56` (kod 2).

### Zły JSON i nieobsługiwany format wyjścia

```bash przepis
cp "$SKILL_DIR/assets/faktura-szablon.docx" szablon.docx
echo '{"numer":' > zle.json
carbone-render szablon.docx zle.json x.docx 2>&1 | grep -m1 SyntaxError || true
cat > dane.json <<'EOF'
{"numer":"FV/1/2026","data":"2026-10-02","nabywca":{"nazwa":"Łódzka Spółka"},"poz":[{"nazwa":"Usługa A","ilosc":2,"netto":1234567.89},{"nazwa":"Usługa B","ilosc":1,"netto":100}],"brutto":1234667.89}
EOF
carbone-render szablon.docx dane.json x.xlsx 2>&1 || true
# oczekiwane: SyntaxError: Unexpected end of JSON input
# oczekiwane: Format "docx" can't be converted to "xlsx"
```

Przed renderem sprawdzaj dane `jq empty dane.json` — komunikat Node nie wskazuje miejsca błędu.

### Wersja tekstowa dokumentu bez LibreOffice

```bash przepis
cp "$SKILL_DIR/assets/faktura-szablon.docx" szablon.docx
cat > dane.json <<'EOF'
{"numer":"FV/1/2026","data":"2026-10-02","nabywca":{"nazwa":"Łódzka Spółka"},"poz":[{"nazwa":"Usługa A","ilosc":2,"netto":1234567.89},{"nazwa":"Usługa B","ilosc":1,"netto":100}],"brutto":1234667.89}
EOF
carbone-render szablon.docx dane.json faktura.txt
grep -c 'Łódzka Spółka' faktura.txt
# oczekiwane: 1
```

Wyjście `.txt` (UTF-8 z BOM) przydaje się do szybkiej kontroli danych w serii, zanim powstaną PDF.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylko pierwsza pozycja | pętla z jednym wierszem | wiersze `[i]` i `[i+1]` |
| `2październik2026`, `Dozapłaty` | spacje w znaczniku znikają | `formatD(LL)`, blok `showBegin`/`showEnd` |
| pusto po etykiecie | literówka w polu albo brak w JSON | `kontrola_wyniku.py`, `jq paths` |
| `{d.…` widoczne w wyniku | znacznik rozbity formatowaniem | wpisz znacznik jednym ciągiem |
| `1,234.56 zł` | nieznany klucz języka we własnym skrypcie | `lang: 'pl'` |
| seria trwa minutami | każdy PDF uruchamia LibreOffice | najpierw DOCX, potem jedna konwersja |
| obraz się nie zmienia | Carbone 3.8.2 nie podmienia obrazów | stempel `pdfcpu` albo `typst` |

Kiedy co innego: konwersja gotowego dokumentu bez danych — `libreoffice` albo `unoconvert`; dokument
projektowany od zera — `typst`, `weasyprint`, `quarto`; łączenie gotowych DOCX — `docxcompose`;
e-faktura KSeF — dziedzina danaco (`ksef`).

## Pliki paczki

- `references/jezyk-szablonu.md` — czytaj przy pisaniu szablonu (formatery, warunki, pułapki składni),
  serii dokumentów, PDF/A i zmianie języka lub waluty.
- `scripts/kontrola_wyniku.py` — uruchamiaj po każdym renderze nowego szablonu i w serii dla każdego
  pliku (`python3 kontrola_wyniku.py wynik.pdf dane.json`; kod 0, 1 uwagi, 2 błędy).
- `assets/faktura-szablon.docx` — działający wzorzec faktury z pętlą (dane jak w pierwszym przepisie),
  punkt wyjścia dla własnego szablonu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `carbone-render` · danaco-id-0377 · plik `SKILL.md`
