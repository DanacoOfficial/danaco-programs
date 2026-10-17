---
name: dart
description: "Uruchamia, formatuje, analizuje, testuje i kompiluje programy w Dart 3.13.4 (SDK z Fluttera): dart run, dart format, dart analyze z kodem wyjścia dla CI, dart test, dart compile exe (jeden plik wykonywalny Linux x86_64) i compile js, projekty dart create, pakiety pub bez sieci z pamięci serwera. Używaj zawsze, gdy zadanie brzmi: napisz skrypt albo narzędzie wiersza poleceń w Dart, skompiluj program Dart do pliku wykonywalnego, sformatuj lub sprawdź kod Dart, uruchom testy pakietu Dart, przygotuj logikę wspólną dla aplikacji Flutter, także gdy użytkownik nie wymienia polecenia dart. Aplikacja z interfejsem to flutter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0936
  program: dart
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "3.13.4"
---

# dart — język Dart bez interfejsu graficznego

Polecenie `dart` to SDK Dart dołączone do Fluttera. Służy do skryptów, narzędzi wiersza poleceń,
pakietów z logiką wspólną dla aplikacji Flutter oraz do kontroli kodu (format, analiza) w CI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dart` → `/danaco-nexus/danaco-programs/kod/flutter/bin/dart` (Dart 3.13.4 stable, linux_x64) |
| stan narzędzi | nakładka przenosi `HOME` do `$DANACO_KONTO/flutter-dom`, gdy dom jest zamknięty |
| pakiety | `PUB_CACHE=/danaco-nexus/danaco-cache/packages/pub`; `dart pub get --offline` rozwiązuje pakiety z tej pamięci |
| kompilacja | `compile exe` tylko dla Linux x86_64 (bez kompilacji skrośnej), plik ok. 6 MB |

## Kiedy dart, a kiedy inny program

- **dart** — skrypt, narzędzie CLI, serwer HTTP w Dart, pakiet logiki bez UI, kontrola kodu.
- **flutter** — wszystko z interfejsem; w projekcie Flutter używaj `flutter pub`, `flutter test`,
  `flutter analyze` (te znają SDK Fluttera), a `dart format` i `dart fix` działają tak samo.
- **flutter_rust_bridge_codegen** — wywołania kodu Rust z Dart.
- Jednorazowy skrypt systemowy szybciej napiszesz w `python3` albo powłoce; Dart wybieraj, gdy kod
  ma trafić do aplikacji Flutter albo potrzebny jest pojedynczy plik wykonywalny bez środowiska.

## Przepisy

### Uruchomienie i kompilacja do pliku wykonywalnego

```bash przepis
cat > kwota.dart <<'EOF'
String kwota(int grosze) {
  final zl = grosze ~/ 100;
  final gr = (grosze % 100).toString().padLeft(2, '0');
  return '$zl,$gr zł';
}

void main(List<String> args) => print(kwota(int.parse(args.isEmpty ? '12345' : args[0])));
EOF
dart run kwota.dart 999
dart compile exe kwota.dart -o kwota >/dev/null
./kwota 5
# oczekiwane: 9,99 zł
# oczekiwane: 0,05 zł
```

`compile exe` daje samodzielny plik (środowisko Dart w środku) — kopiujesz go na inny serwer Linux
x86_64 bez instalacji SDK. `compile js` robi z tego samego kodu skrypt dla przeglądarki lub Node.

### Kontrola formatowania i analizy w CI

```bash przepis
printf "import 'dart:io';\nvoid main() { var x = 1; print('a'); }\n" > zly.dart
if dart format --output=none --set-exit-if-changed zly.dart >/dev/null; then echo "format OK"; else echo "format: kod $?"; fi
if dart analyze zly.dart > a.txt; then echo "analiza OK"; else echo "analiza: kod $?"; fi
grep -oE 'unused_import|unused_local_variable' a.txt | sort -u
# oczekiwane: format: kod 1
# oczekiwane: analiza: kod 2
# oczekiwane: unused_import
# oczekiwane: unused_local_variable
```

`dart analyze` kończy się kodem 3 przy błędach, 2 przy ostrzeżeniach, 0 gdy czysto; uwagi `info`
zmieniają kod tylko z `--fatal-infos`. Bez `analysis_options.yaml` (np. z `package:lints/recommended.yaml`)
zestaw reguł stylu jest pusty — samodzielny plik nie dostanie żadnych uwag `info`. Poprawki automatyczne: `dart fix --dry-run`, potem `--apply`.
Nie sprawdzaj kodu przez potok `| head` — potok gubi kod wyjścia analizatora.

### Projekt konsolowy z testami, bez sieci

```bash przepis
# limit: 240
# opcja-spoza-pomocy: --no-pub — dart create --help: --[no-]pub
dart create -t console --no-pub narzedzie >/dev/null
cd narzedzie
# opcja-spoza-pomocy: --offline — dart pub get --help: --[no-]offline
dart pub get --offline 2>&1 | grep -o 'Changed [0-9]* dependencies'
dart test 2>&1 | grep -o 'All tests passed!'
# oczekiwane: Changed
# oczekiwane: All tests passed!
```

Szablony `dart create -t`: `console`, `package`, `server-shelf`, `cli`, `web`. `--offline` działa,
dopóki potrzebne wersje są w pamięci pub serwera; nowe pakiety wymagają sieci (`dart pub add`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dart pub get` w projekcie Flutter zgłasza brak SDK | projekt zależy od `flutter` | `flutter pub get` |
| plik z `compile exe` nie startuje na innym systemie | kompilacja tylko dla Linux x86_64 | zbuduj na docelowym systemie albo użyj `compile js` |
| analiza „zielona” w CI mimo uwag | wynik przepuszczony przez potok | sprawdzaj `$?` bez potoku |
| `Because … depends on … which doesn't exist` przy `--offline` | wersji nie ma w pamięci pub | zależności z dostępem do sieci |
| tekst z polskimi znakami źle wypisany | terminal bez UTF-8 | `LANG=pl_PL.UTF-8`; Dart sam koduje UTF-8 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dart` · danaco-id-0936 · plik `SKILL.md`
