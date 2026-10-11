---
name: typeshare
description: "Generuje z typów Rust oznaczonych #[typeshare] odpowiedniki w TypeScript, Swift, Kotlin, Scala, Go i Pythonie (typeshare 1.13): struktury, wyliczenia, aliasy, opcjonalne pola, nazwy pól z serde. Używaj zawsze, gdy rdzeń w Rust (Tauri, serwer) ma dzielić modele danych z interfejsem w TypeScript albo z aplikacją mobilną, przy „typy rust do typescript”, „wspólne modele tauri”, „typeshare”. Typy z JSON robi quicktype, z OpenAPI openapi-typescript."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1293
  program: typeshare
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.13.4"
---

# typeshare: wspólne typy Rust i innych języków

typeshare czyta źródła Rust (`typeshare . --lang=typescript --output-file=types.ts`), znajduje elementy z atrybutem `#[typeshare]` i zapisuje je w wybranym języku. Zgodność z serde (`rename`, `tag`, `content`) jest zachowana, więc kształt JSON po obu stronach jest ten sam. W Tauri typy poleceń i zdarzeń trafiają do interfejsu bez ręcznego przepisywania.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| typy z kodu Rust do TypeScript, Swift, Kotlin, Go, Python | **typeshare** |
| typy z przykładowych odpowiedzi JSON | `quicktype` |
| typy z OpenAPI | `openapi-typescript` |
| typy z JSON Schema | `json2ts` |
| szkielet aplikacji Tauri | `create-tauri-app` |

## Przepisy

### TypeScript ze struktury i wyliczenia

Pole `Option<T>` staje się `pole?: T`, a wyliczenie bez danych — `enum` napisów.

```bash przepis
cat > model.rs <<'E'
use typeshare::typeshare;

#[typeshare]
pub struct Faktura {
    pub id: String,
    pub kwota: f64,
    pub status: Option<Status>,
}

#[typeshare]
pub enum Status {
    Szkic,
    Wystawiona,
}
E
typeshare . --lang=typescript --output-file=types.ts > /dev/null 2>&1
grep -E 'export interface Faktura|status\?: Status|export enum Status' types.ts
# oczekiwane: export enum Status
# oczekiwane: export interface Faktura
# oczekiwane: status?: Status
```

### Ten sam model w Kotlinie i Swifcie

Jedno źródło prawdy dla kilku platform.

```bash przepis
cat > model.rs <<'E'
use typeshare::typeshare;

#[typeshare]
pub struct Faktura {
    pub id: String,
    pub kwota: f64,
    pub status: Option<Status>,
}

#[typeshare]
pub enum Status {
    Szkic,
    Wystawiona,
}
E
typeshare . --lang=kotlin --output-file=Types.kt > /dev/null 2>&1
typeshare . --lang=swift --output-file=Types.swift > /dev/null 2>&1
grep -E 'data class Faktura' Types.kt
grep -E 'struct Faktura' Types.swift
# oczekiwane: data class Faktura
# oczekiwane: struct Faktura
```

### Wyliczenie z danymi i zgodność z serde

Atrybuty `serde(tag, content)` przechodzą do wyniku jako unia z polem rozróżniającym.

```bash przepis
cat > zdarzenie.rs <<'E'
use serde::{Deserialize, Serialize};
use typeshare::typeshare;

#[typeshare]
#[derive(Serialize, Deserialize)]
#[serde(tag = "typ", content = "dane")]
pub enum Zdarzenie {
    Zapisano(String),
    Usunieto,
}
E
typeshare . --lang=typescript --output-file=zdarzenie.ts > /dev/null 2>&1
grep -E 'typ: "Zapisano"|typ: "Usunieto"' zdarzenie.ts
# oczekiwane: typ: "Zapisano"
# oczekiwane: typ: "Usunieto"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak typu w wyniku | struktura bez atrybutu `#[typeshare]` | dodaj `#[typeshare]` do każdego typu i typów, do których się odwołuje |
| liczby `i64` i `u64` jako `number` | TypeScript traci precyzję powyżej 2^53 | oznacz pola `#[typeshare(serialized_as = "String")]` albo użyj `#[typeshare(typescript(type = "bigint"))]` |
| log INFO z długą ścieżką na stderr | program loguje start i koniec | w skryptach `2>/dev/null` |
| błąd o nieznanym typie z innego crate | typeshare nie widzi typów spoza przeszukiwanych źródeł | przeszukaj też crate ze wspólnymi typami albo zadeklaruj typ zastępczy w `typeshare.toml` |
| plik wynikowy w repozytorium rozjeżdża się | plik generowany | generuj w kroku budowy i kontroluj różnicę w CI |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typeshare` · danaco-id-1293 · plik `SKILL.md`
