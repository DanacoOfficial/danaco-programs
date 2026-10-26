---
skill: pdfcpu
danaco-id: danaco-id-0429
program: pdfcpu
plik: references/druk-i-zabezpieczenia.md
temat: "TrimBox i BleedBox, n-up, broszura, hasła AES-256 i uprawnienia"
---

# Druk i zabezpieczenia

Kiedy czytać ten plik: gdy plik idzie do drukarni (ramki, spady), na arkusz zbiorczy (n-up, broszura) albo ma być
zabezpieczony hasłem z określonymi uprawnieniami.

## 1. Ramki druku

- **MediaBox**: cały arkusz pliku. **TrimBox**: format netto po obcięciu. **BleedBox**: obszar ze spadem.
- Spad musi istnieć w treści. Dokument A4 ze spadem 3 mm składasz jako 216 × 303 mm, dopiero potem ustawiasz TrimBox
  3 mm do środka: `pdfcpu boxes add -u mm -- "trim:3" we.pdf wy.pdf`. `trim:3` na zwykłym A4 daje format netto
  204 × 291 mm i jest to zły produkt (zmierzone).
- Kontrola: `pdfcpu boxes list -u mm wy.pdf` i odczyt `TrimBox w=210.00 h=297.00`.
- `crop` ustawia tylko CropBox (widok), nie TrimBox.
- Format spadu, margines bezpieczny i profil kolorów podaje drukarnia; kolory CMYK i profile robi `gs`, zgodność druku
  sprawdza `verapdf` albo `danaco-preflight`.

## 2. N-up i broszura

```bash
pdfcpu nup -- "form:A4, border:off, margin:5" podglad-4up.pdf 4 katalog.pdf
pdfcpu booklet -- "formsize:A4" broszura.pdf 2 katalog.pdf
```

- Zawsze podaj format arkusza (`form:`, `formsize:`); inaczej `pdfcpu` przyjmie rozmiar pierwszej strony.
- N-up: liczba stron na arkusz to 2, 4, 8, 12, 16 (sprawdź `pdfcpu nup --help`).
- Broszura wymaga liczby stron podzielnej przez 4: dopełnij pustymi stronami (`pages insert -p N -m after`).
- Wynik broszury ma 2 strony arkusza na kartkę (przód i tył); sprawdź zrzutem, czy kolejność składania jest właściwa.
- Impozycję zaawansowaną (składki, arkusze drukarskie, znaczniki cięcia) robi `pdfimpose`.

## 3. Hasła i uprawnienia

```bash
HASLO_ODCZYT=…   # wartości z menedżera lub zmiennej środowiskowej, nie wpisane na stałe
pdfcpu encrypt --key 256 --upw "$HASLO_ODCZYT" --opw "$HASLO_WLASCICIEL" --perm print oferta.pdf oferta-haslo.pdf
pdfcpu info --upw "$HASLO_ODCZYT" oferta-haslo.pdf | grep Encrypted
pdfcpu decrypt --upw "$HASLO_ODCZYT" oferta-haslo.pdf oferta-jawna.pdf
```

| Opcja | Znaczenie |
|---|---|
| `--key 256`, `-m aes` | AES-256 (domyślny tryb to `aes`) |
| `--upw` | hasło użytkownika: bez niego plik się nie otworzy |
| `--opw` | hasło właściciela: zmiana uprawnień |
| `--perm none\|print\|all` | uprawnienia użytkownika; domyślnie `none` |

- **Domyślne uprawnienia to `none`**: klient otworzy plik, ale program może odmówić druku i kopiowania. Do oferty dodaj `--perm print`.
- Hasła są opcjami długimi (`--upw`); `-upw` daje `unknown shorthand flag`.
- Samo hasło właściciela nie chroni treści: każdy czytnik otwiera plik, a `qpdf --decrypt` zdejmuje ograniczenia. Poufność
  daje hasło użytkownika.
- Szyfrowanie ostatnie w łańcuchu i po podpisie unieważnia podpis. Hasło przekaż innym kanałem niż plik.
- Zmiana haseł: `changeupw`, `changeopw` (wymagają starego hasła).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `references/druk-i-zabezpieczenia.md`
