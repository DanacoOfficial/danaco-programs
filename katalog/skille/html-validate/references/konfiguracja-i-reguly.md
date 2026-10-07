---
skill: html-validate
danaco-id: danaco-id-1084
program: html-validate
plik: references/konfiguracja-i-reguly.md
temat: "html-validate 11.16.1: preset recommended, plik .htmlvalidate.json z extends, pułapka pojedynczej flagi --rule, podgląd konfiguracji --print-config, reguły dostępności i stylu"
---

# Konfiguracja i reguły html-validate

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz wyłączyć lub dodać regułę, wynik różni się od validator.w3.org albo nie wiesz, które reguły są aktywne dla pliku. Fakty z rejestru (html-validate 11.16.1, zweryfikowano 2026-10-01) i z prób.

## Preset domyślny

- Bez pliku `.htmlvalidate.json` działa preset `html-validate:recommended` z regułami WCAG.
- Wyniki różnią się od validator.w3.org, który sprawdza zgodność ze specyfikacją WHATWG; zgodność ze specyfikacją sprawdzaj programem `vnu`.
- Domyślny preset nie wychwytuje wszystkiego: w próbie plik z dwoma nagłówkami `<h1>` i obsługą zdarzenia `onclick` w atrybucie nie dał zgłoszeń z tych powodów.

## Plik konfiguracyjny

Zapisz plik `.htmlvalidate.json` w katalogu projektu (albo wskaż inny opcją `-c`):

```json
{
  "extends": ["html-validate:recommended"],
  "rules": {
    "wcag/h37": "off",
    "heading-level": "error"
  }
}
```

- `extends` zachowuje domyślny preset.
- Sekcja `rules` nadpisuje wybrane reguły: `off` wyłącza, `error` włącza jako błąd.
- W próbie ten plik wyłączył regułę `wcag/h37`, zostawił błąd o brakującym `lang` i dodał błąd `Multiple <h1> are not allowed` z reguły `heading-level`.

## Pułapka: pojedyncza flaga --rule

- W próbie polecenie z flagą `--rule "wcag/h37:off"` wyłączyło oba zgłaszane błędy (kod wyjścia 0, brak zgłoszeń), choć flaga dotyczyła jednej reguły.
- Pojedyncza flaga może nie scalać się z presetem `recommended` tak, jak się spodziewasz.
- Do precyzyjnego nadpisywania reguł używaj pliku konfiguracyjnego z jawnym `extends`.

## Podgląd efektywnej konfiguracji

```
html-validate --print-config strona.html
```

- Wypisuje pełny JSON z sekcją `rules`: dziesiątki reguł z domyślnego presetu wraz z parametrami (między innymi `area-alt`, `aria-hidden-body`, `aria-label-misuse`, `attr-case`).
- To najpewniejszy sposób sprawdzenia, co faktycznie obowiązuje dla danego pliku.

## Przykładowe reguły

| Reguła | Co zgłasza |
|---|---|
| `wcag/h37` | `<img>` bez atrybutu `alt` |
| `element-required-attributes` | brak wymaganego atrybutu, np. `lang` w `<html>` |
| `attr-quotes` | wartość atrybutu bez cudzysłowów |
| `heading-level` | niewłaściwa kolejność lub duplikat nagłówków |

## Kolejność prac przy konfiguracji

1. Uruchom walidację bez pliku konfiguracyjnego i zapisz zgłoszenia.
2. Zdecyduj, które reguły są dla projektu zbędne, a które brakuje.
3. Zapisz `.htmlvalidate.json` z `extends` i sekcją `rules`.
4. Sprawdź efektywną konfigurację poleceniem `--print-config`.
5. Powtórz walidację i porównaj zgłoszenia z krokiem pierwszym.
6. Dołącz plik konfiguracji do repozytorium, żeby CI używało tych samych reguł.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `html-validate` · danaco-id-1084 · plik `references/konfiguracja-i-reguly.md`
