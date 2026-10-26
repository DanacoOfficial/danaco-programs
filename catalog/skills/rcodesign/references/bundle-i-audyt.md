---
skill: rcodesign
danaco-id: danaco-id-0944
program: rcodesign
plik: references/bundle-i-audyt.md
temat: "Podpis pakietów .app, aplikacje Electron i Tauri, audyt cudzej aplikacji i struktura podpisu Mach-O"
---
# Pakiety i audyt

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy podpisujesz pakiet `.app` z wieloma plikami, oceniasz aplikację dostarczoną przez klienta
albo musisz zrozumieć, co zawiera podpis.

## Podpis pakietu

```bash
rcodesign sign --pem-source cert.crt --pem-source cert.key --code-signature-flags runtime \
  --entitlements-xml-file uprawnienia.plist Aplikacja.app
```

`sign` na katalogu podpisuje zagnieżdżone binarki od środka (frameworki, pomocnicze pliki), potem główną, i tworzy
`Contents/_CodeSignature/CodeResources` ze skrótami zasobów. Próba na pakiecie z jedną binarką trwała 0,23 s.
Pracuj na kopii: podpis zastępuje istniejący.

Aplikacje Electron mają kilka pomocniczych aplikacji w `Contents/Frameworks`; wszystkie muszą mieć ten sam Team ID i
`runtime`. Aplikacje Tauri mają jedną binarkę i zasoby. Po budowie na Linuksie (krzyżowej) sprawdź, że binarki są
Mach-O (`file`), zanim zaczniesz podpis.

## Kontrola

```bash
scripts/sprawdz-bundle.sh Aplikacja.app
```

Skrypt weryfikuje każdy Mach-O, porównuje skrót `Info.plist` ze slotem „Info (1)” w podpisie, sprawdza `CodeResources`
i drukuje flagi, identyfikator, Team ID i czas podpisu. Kod 1 oznacza problem (np. `Info.plist zmieniony po podpisaniu`).
`rcodesign verify` sam wystarcza tylko dla pojedynczej binarki i program ostrzega, że bywa mylący.

## Audyt cudzej aplikacji

```bash
rcodesign print-signature-info Aplikacja.app/Contents/MacOS/Aplikacja
rcodesign extract cms-info Aplikacja.app/Contents/MacOS/Aplikacja
rcodesign extract requirements Aplikacja.app/Contents/MacOS/Aplikacja
rcodesign diff-signatures przed.app/Contents/MacOS/Aplikacja po.app/Contents/MacOS/Aplikacja
```

Na co patrzeć:

- `flags` zawiera `RUNTIME` (bez tego notaryzacja niemożliwa);
- Team ID zgodny z deklarowanym wydawcą, a w certyfikacie `Developer ID Application`;
- znacznik czasu obecny (bez niego podpis traci ważność razem z certyfikatem);
- `ADHOC` w aplikacji do dystrybucji oznacza w praktyce brak podpisu;
- wszystkie zagnieżdżone binarki podpisane tym samym Team ID;
- uprawnienia (pole `entitlements_plist` w wyniku `print-signature-info`) bez `get-task-allow`.

Pliki `.ipa` i `.zip` rozpakuj `unzip`, obrazy `.dmg` rozpakuj `7z x`.

## Struktura podpisu

CodeDirectory (skróty stron kodu i sloty specjalne: Info (1), Resources (3), Entitlements (5 i 7)), RequirementSet
(wymaganie „designated”), podpis CMS (łańcuch certyfikatów, Team ID, czas). Flagi: `ADHOC`, `LINKER_SIGNED` (binarki
zbudowane przez `ld64.lld` mają taki podpis domyślnie), `RUNTIME`.

## Zmiana pliku po podpisie

Zmiana choćby jednego bajtu kodu daje `code digest mismatch` i kod wyjścia 1 przy `verify`. Brak podpisu też daje kod 1.
Zmiana `Info.plist` jest widoczna tylko przy porównaniu skrótu (skrypt paczki).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rcodesign` · danaco-id-0944 · plik `references/bundle-i-audyt.md`
