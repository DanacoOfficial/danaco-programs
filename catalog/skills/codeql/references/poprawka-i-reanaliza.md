---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/poprawka-i-reanaliza.md
temat: "Z wyniku konkretna poprawka kodu i ponowna analiza potwierdzająca zniknięcie alertu"
---

# Poprawka i ponowna analiza

Kiedy czytać ten plik: gdy masz oceniony alert prawdziwy i musisz go naprawić oraz udowodnić, że zniknął.

## Zasada: przyczyna, nie objaw

Naprawa ma zamknąć **klasę ataku w ujściu**, a nie ukryć konkretną wartość. Alert znika też po zmianie, która niczego nie naprawia
(np. przeniesienie wartości do zmiennej, której przepływ CodeQL nie śledzi) — dlatego ocenia poprawkę człowiek, a nie samo zniknięcie alertu.

| Klasa | Zła poprawka | Dobra poprawka |
|---|---|---|
| SQL injection | wycięcie apostrofów z wartości | parametr zapytania: `execute("... = ?", (nazwa,))`, `PreparedStatement`, `db.Query(q, nazwa)`, `query('... = ?', [nazwa])` |
| path traversal | usunięcie `../` zamianą napisu (omijane przez `....//` i kodowanie) | `safe_join` (Python), `path.basename`, `filepath.Base` z odrzuceniem pustej nazwy, w Javie `getCanonicalFile()` i `startsWith(katalog + separator)` |
| XSS | własny `replace("<", "")` | kodowanie wyjścia: `escape()`, `escape-html`, `html.EscapeString`; JSON zwracaj przez `jsonify` (typ `application/json`) |
| deserializacja | filtr po nazwie klasy w danych | format bez wykonania kodu: `json.loads`, `JSON.parse`; `pickle`, `ObjectInputStream`, `node-serialize` tylko dla zaufanych danych |

## Pętla potwierdzenia

1. alert prawdziwy z `sarif-miejsca.py --kroki` (miejsce, źródło, klasa);
2. poprawka w kodzie (najmniejsza zmiana, która zamyka ścieżkę);
3. testy aplikacji: zmiana nie może zepsuć działania (`danaco-quality-check` albo testy projektu);
4. **świeża baza**: `kontrola-codeql.sh` buduje nową bazę w katalogu roboczym — analiza na starej bazie nie zobaczy zmian;
5. alert zniknął, nowy się nie pojawił, liczba miejsc spadła o naprawione;
6. w raporcie: przed i po (liczby miejsc), diff poprawki.

Pomiar na próbce Pythona (4 podatności: SQL, ścieżka, XSS, deserializacja): przed `miejsca=4`, po poprawkach z tabeli `miejsca=0`, kod kontroli 1 → 0 (przepis w `SKILL.md`).

## Gdy alert nie znika

- Poprawka nie zamyka ścieżki (np. `os.path.join` z oczyszczaną nazwą po złączeniu): przeczytaj kroki przepływu ponownie.
- Powstał nowy alert w innej klasie (np. po `str(...)` pojawia się XSS): poprawka przesunęła wartość do innego ujścia.
- Alert pozostaje przy bezpiecznej sanityzacji własnej funkcji: opisz to jako fałszywy alarm z uzasadnieniem albo dodaj model (`references/modele-ramy-wlasne.md`),
  nie wyciszaj komentarzem bez powodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/poprawka-i-reanaliza.md`
