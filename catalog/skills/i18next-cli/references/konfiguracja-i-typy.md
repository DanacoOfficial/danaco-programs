---
skill: i18next-cli
danaco-id: danaco-id-0730
program: i18next-cli
plik: references/konfiguracja-i-typy.md
temat: "Opcje i18next.config.js, przestrzenie nazw, typy TypeScript, migracja z i18next-parser, instrument i localize"
---

# Konfiguracja i typy

## Kiedy czytać ten plik

Czytaj, gdy rozszerzasz `i18next.config.js` poza `locales`, `input` i `output`, generujesz typy
TypeScript kluczy, przenosisz projekt z `i18next-parser` albo rozważasz automatyczną
instrumentację kodu. Opcje sprawdzono w definicjach typów pakietu 1.74.4 (`types/types.d.ts`).

## Opcje sekcji extract

| Opcja | Znaczenie (domyślnie) |
|---|---|
| `input`, `ignore` | wzorce plików do skanowania i pominięcia |
| `output` | ścieżka zasobów z `{{language}}` i `{{namespace}}` |
| `defaultNS` | przestrzeń domyślna (`translation`); `false` — bez przestrzeni |
| `keySeparator` | separator zagnieżdżenia (`.`); `false` — klucze płaskie |
| `nsSeparator`, `contextSeparator`, `pluralSeparator` | separatory przestrzeni, kontekstu, liczby mnogiej (`_`) |
| `functions` | nazwy funkcji tłumaczących (`['t', '*.t']`) — dopisz własne, np. `i18n.t` |
| `transComponents` | komponenty jak `Trans` z treścią do wyciągnięcia |
| `primaryLanguage` | język z wartościami domyślnymi (pierwszy z `locales`) |
| `defaultValue` | wartość nowych kluczy w językach drugorzędnych (tekst albo funkcja) |
| `removeUnusedKeys` | usuwa z zasobów klucze nieobecne w kodzie (`true`) |
| `sort`, `indentation` | kolejność kluczy i wcięcie JSON (2) |

`removeUnusedKeys: true` oznacza, że klucz używany tylko dynamicznie znika przy każdym `extract`.
Takie klucze wypisz jawnie w kodzie albo wyłącz usuwanie i sprzątaj ręcznie.

## Typy TypeScript

```javascript
types: { input: ["locales/en/*.json"], output: "src/types/i18next.d.ts" }
```

`i18next-cli types` zapisuje `src/types/i18next.d.ts` i `src/types/resources.d.ts`; `tsc` zgłasza
wtedy literówkę w kluczu `t('zla.sciezka')` jako błąd kompilacji. `types --ci` kończy się kodem 1,
gdy definicje są nieaktualne; `extract --with-types` odświeża je przy ekstrakcji.

## Migracja z i18next-parser

`i18next-cli migrate-config i18next-parser.config.js` przepisuje starą konfigurację na nowy format.
Po migracji uruchom `extract --dry-run` i porównaj liczbę kluczy przed i po.

## instrument i localize

- `instrument --dry-run` pokazuje, które teksty na sztywno zamieniłby na wywołania `t()`;
  `--interactive` pyta o każdy (wymaga terminala). Bez `--dry-run` zmienia pliki źródłowe —
  tylko na czystym drzewie gita, z przeglądem diffu.
- `localize` i `locize-*` łączą się z usługą Locize (konto, klucz API, tłumaczenie maszynowe) —
  poza serwerem bez zgody właściciela nie wysyłaj tekstów klienta do usług zewnętrznych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `i18next-cli` · danaco-id-0730 · plik `references/konfiguracja-i-typy.md`
