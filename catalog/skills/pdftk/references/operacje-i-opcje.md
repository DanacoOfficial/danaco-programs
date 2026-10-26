---
skill: pdftk
danaco-id: danaco-id-0431
program: pdftk
plik: references/operacje-i-opcje.md
temat: "Operacje pdftk 3.3.3, zakresy stron, opcje wyjścia, hasła i uprawnienia"
---

# pdftk: operacje i opcje

Kiedy czytać ten plik: gdy potrzebujesz operacji spoza przepisów (`rotate`, `multistamp`,
`attach_files`, `unpack_files`, `generate_fdf`, `drop_xfa`), składni zakresów albo uprawnień przy
szyfrowaniu.

## Operacje

| Operacja | Działanie |
|---|---|
| `cat ZAKRESY` | nowy PDF ze stron w podanej kolejności (z wielu plików przez uchwyty) |
| `shuffle ZAKRESY` | przeplata strony z zakresów (A1 B1 A2 B2 …) — skan dwustronny |
| `rotate ZAKRESY` | jak `cat`, ale zachowuje wszystkie strony i obraca wskazane |
| `burst` | jedna strona = jeden plik (`output wzorzec_%02d.pdf`), plus `doc_data.txt` |
| `background PLIK`, `multibackground PLIK` | tło pod stronami (pierwsza strona tła / strona N) |
| `stamp PLIK`, `multistamp PLIK` | nakładka na wierzchu |
| `dump_data_utf8` | metadane, zakładki, liczba stron, etykiety stron |
| `update_info_utf8 PLIK` | nowe metadane i zakładki z pliku w formacie `dump_data` |
| `dump_data_fields_utf8` | pola formularza: nazwa, typ, wartość, `FieldStateOption` |
| `generate_fdf` | szkielet FDF z pustymi wartościami pól |
| `fill_form PLIK.fdf|xfdf` | wartości pól (nakładka dopisuje `replacement_font` DejaVu Sans, więc polskie litery działają — patrz SKILL.md) |
| `drop_xfa` | usuwa warstwę XFA, zostawia AcroForm |
| `attach_files PLIKI [to_page N]` | załączniki dokumentu albo strony |
| `unpack_files` | wypakowuje załączniki do katalogu `output` |

## Zakresy

`A1-3`, `B2`, `A4-end`, `r1` (ostatnia), `r3-r1` (trzy ostatnie), `even`, `odd`, `1-endeast`
(obrót wszystkich o 90° w prawo), `south` (180°), `west` (90° w lewo), `left`/`right`/`down`
(obrót względny). Bez uchwytów zakres dotyczy jedynego pliku wejściowego.

## Opcje wyjścia

| Opcja | Działanie |
|---|---|
| `flatten` | pola formularza zamienione w treść |
| `need_appearances` | przeglądarka ma sama narysować wygląd pól |
| `compress`, `uncompress` | kompresja strumieni (uncompress do podglądu treści strony) |
| `owner_pw H`, `user_pw H` | hasło właściciela i użytkownika |
| `encrypt_128bit` (domyślnie), `encrypt_40bit` | siła szyfrowania (maksimum AES-128) |
| `allow printing`, `allow degradedprinting`, `allow modifycontents`, `allow copycontents`, `allow fillin`, `allow screenreaders`, `allow assembly`, `allow annotations`, `allow all` | uprawnienia przy haśle właściciela |
| `keep_first_id`, `keep_final_id` | zachowanie identyfikatora dokumentu |
| `drop_xmp`, `verbose`, `dont_ask` | metadane XMP, szczegółowy dziennik, bez pytań |

## Hasła

- `input_pw HASŁO` po plikach wejściowych otwiera plik zaszyfrowany (dla uchwytów: `input_pw A=h1 B=h2`).
- `PROMPT` zamiast hasła — pdftk pyta na standardowym wejściu, hasło nie trafia do listy procesów.
- Plik z samym hasłem właściciela otwiera się bez niego (pdftk wypisuje ostrzeżenie).
- Do AES-256: `qpdf --encrypt UŻYTK WŁAŚC 256 -- we.pdf wy.pdf` albo `pdfcpu encrypt -mode aes -key 256`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdftk` · danaco-id-0431 · plik `references/operacje-i-opcje.md`
