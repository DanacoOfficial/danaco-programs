---
skill: markdown-it
danaco-id: danaco-id-0416
program: markdown-it
plik: references/bezpieczenstwo-html.md
temat: "Bezpieczeństwo Markdown do HTML: surowy HTML przechodzi bez sanityzacji, tryb html:false, linki javascript:, skrypt render-bezpieczny.py"
---

# Bezpieczeństwo: surowy HTML w Markdown

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy konwertujesz Markdown pochodzący od użytkowników lub klientów (komentarze, zgłoszenia,
wklejone treści) i wynik trafia na stronę WWW, albo gdy musisz wyjaśnić, czemu `<script>` przechodzi przez konwersję.

## Spis treści

1. Zachowanie polecenia
2. Pomiary
3. Tryb html:false
4. Skrypt render-bezpieczny.py
5. Linki javascript:
6. Brak sanityzacji po fakcie
7. Zasady
8. Typowe błędy

## 1. Zachowanie polecenia

Polecenie `markdown-it` zgodnie ze specyfikacją CommonMark przepuszcza surowy HTML osadzony w Markdownie bez zmian.
Nie zamienia go na encje i nie usuwa. Jest to poprawne dla tekstów własnych, ale niebezpieczne dla treści
niezaufanych, bo pozwala wstrzyknąć skrypt do strony (XSS).

## 2. Pomiary

| Wejście | Wynik polecenia `markdown-it` |
|---|---|
| `<script>alert(1)</script>` | `<script>alert(1)</script>` (bez zmian) |
| `<img src=x onerror=alert(3)>` | bez zmian |
| `<b>pogrubione</b> i *kursywa*` | `<p><b>pogrubione</b> i <em>kursywa</em></p>` |
| `[klik](javascript:alert(2))` | nie staje się odnośnikiem (walidacja schematu URL) |

## 3. Tryb html:false

Biblioteka z wyłączonym HTML zamienia surowe znaczniki na tekst z encjami:

```python
from markdown_it import MarkdownIt
MarkdownIt("commonmark", {"html": False}).render(tekst)
```

Dla `<script>alert(1)</script>` wynik to `<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>`, a dla
`<img src=x onerror=alert(3)>` to `<p>&lt;img src=x onerror=alert(3)&gt;</p>`. Biblioteka `markdown_it` jest w
środowisku `wiedza`:

```
/danaco-nexus/danaco-programs/code/python/srodowiska/wiedza/bin/python skrypt.py
```

## 4. Skrypt render-bezpieczny.py

```
/danaco-nexus/danaco-programs/code/python/srodowiska/wiedza/bin/python $SKILL_DIR/scripts/render-bezpieczny.py plik.md
printf '<script>alert(1)</script>' | /danaco-nexus/danaco-programs/code/python/srodowiska/wiedza/bin/python $SKILL_DIR/scripts/render-bezpieczny.py -
```

| Opcja | Znaczenie |
|---|---|
| plik albo `-` | plik Markdown albo standardowe wejście |
| `--wyjscie PLIK` | zapis do pliku zamiast na standardowe wyjście |
| `--zachowaj-html` | przepuszcza surowy HTML jak polecenie `markdown-it` |

Domyślnie skrypt wyłącza surowy HTML. Skrypt trzeba uruchomić interpreterem środowiska `wiedza`, który ma bibliotekę.

## 5. Linki javascript:

Link `[klik](javascript:alert(2))` nie staje się odnośnikiem ani w poleceniu, ani w bibliotece: schemat `javascript:`
jest odrzucany przy walidacji adresu. To zabezpieczenie nie obejmuje surowego HTML (`<a href="javascript:...">`), który
polecenie przepuszcza.

## 6. Brak sanityzacji po fakcie

Na serwerze nie ma bibliotek do czyszczenia HTML po konwersji (`bleach`, `nh3`). Dlatego zabezpieczenie robi się przed
konwersją: wyłączeniem surowego HTML w parserze.

## 7. Zasady

1. Treści od użytkowników i klientów renderuj zawsze z `html: False`.
2. Polecenia `markdown-it` użyj tylko dla tekstów własnych i zaufanych.
3. Wynik z niezaufanego źródła nie trafia na stronę bez tej kontroli.
4. W raporcie zapisz, który tryb zastosowano.
5. Nie wklejaj niezaufanego HTML do szablonów strony jako gotowego bloku.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt w wyniku konwersji | surowy HTML przepuszczony | `html: False` |
| `ModuleNotFoundError: markdown_it` | zły interpreter | interpreter środowiska `wiedza` |
| encje zamiast znaczników w tekście własnym | tryb bezpieczny | `--zachowaj-html`, tylko dla zaufanych treści |
| link `javascript:` w HTML | surowy HTML z linkiem | wyłączony HTML w parserze |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdown-it` · danaco-id-0416 · plik `references/bezpieczenstwo-html.md`
