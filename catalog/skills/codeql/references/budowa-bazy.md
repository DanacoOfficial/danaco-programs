---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/budowa-bazy.md
temat: "Budowa bazy CodeQL dla Pythona, JavaScript/TypeScript, Go i Javy: tryby, czas, rozmiar, pułapki"
---

# Budowa bazy CodeQL

Kiedy czytać ten plik: przed pierwszym `codeql database create` w projekcie albo gdy baza jest pusta, zbudowana źle lub za wolno.

## Tryby budowy według języka

| Język | Tryb | Polecenie | Pomiar na próbce (4 wątki, `nice`) |
|---|---|---|---|
| Python | bez budowy | `--language=python --source-root=KAT` | 4–7 s, 5 MB |
| JavaScript / TypeScript | bez budowy | `--language=javascript --source-root=KAT` | 5–10 s, 12 MB |
| Go | autobuild albo własna budowa | `--command='go build -buildvcs=false -o /dev/null ./...'` | 6–10 s, 6 MB |
| Java / Kotlin | `--build-mode=none` | `--language=java --build-mode=none` | 13 s, wyniki identyczne jak z kompilacją |
| Java z kompilacją | polecenie budowy | `--command='javac -d KLASY -sourcepath ... Plik.java'` albo `mvn -q -DskipTests package` | 8–14 s |
| C#, C/C++, Rust, Swift | polecenie budowy (C#: `--build-mode=none` możliwy) | `--command='make'` | zależnie od projektu |
| GitHub Actions | bez budowy | `--language=actions` | sekundy |

Tryb `none` dla Javy nie wymaga działającego Mavena ani zależności: wynik na próbce (4 alerty) był taki sam jak po kompilacji.
Brakujące zależności osłabiają modele bibliotek, więc przy realnym projekcie porównaj liczbę wyników obu trybów.

## Pomiar jednym poleceniem

```bash
scripts/budowa-bazy.sh JEZYK KATALOG_ZRODEL BAZA [--polecenie 'BUDOWA'] [--watki 4]
# python	4.4 s	5 MB	bazy/py
```

Skrypt odrzuca powyżej 4 wątków: baza większego projektu to ciężka próba (`ciezka-proba.sh`, 8 wątków, zadanie w tle).

## Rozmiar baz rośnie z każdą analizą

Zaraz po budowie baza próbki ma 5–12 MB. Każde `database analyze` dopisuje do `BAZA/log/` dziennik ewaluatora:
dla Javy ok. 90–100 MB na przebieg, po kilku analizach baza miała 490 MB, choć dane (`db-java/`) zajmują 15 MB.
`codeql database cleanup` tego nie zmniejsza, `--verbosity=errors` też nie. Nowy przebieg w nowym katalogu
daje czysty rozmiar. Bazę, którą przekazujesz dalej, buduj świeżo; `--overwrite` nie czyści starego `log/`.

## Pułapki budowy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error obtaining VCS status` przy `go build` | projekt leży w repozytorium git, którego Go nie może odczytać | `-buildvcs=false` |
| baza Go lub Java pusta, 0 plików | kod nie został skompilowany pod nadzorem | polecenie w `--command`, nie osobny krok przed `create` |
| `Failed to find dynload path` w dzienniku Pythona | sondowanie modułów binarnych | nieszkodliwe, gdy kończy się `Successfully created database` |
| zapytania o serwlet nie widzą żądań | brak typów `javax.servlet` w kodzie | `--build-mode=none` z zależnościami albo dołącz źródła szkieletów typów (próbka: `assets/probka/java/stub`) |
| `AccessDeniedException` na `~/.codeql` | wywołanie z pominięciem nakładki | `codeql` z `bin/` |
| baza TypeScript bez plików `.ts` | `--source-root` wskazuje katalog bez źródeł albo pliki są w `.gitignore` | wskaż katalog ze źródłami; ekstraktor czyta drzewo katalogów, nie git |
| budowa trwa minuty na małym projekcie | serwer obciążony, `nice` oddaje rdzenie | zmierz dwa razy, porównuj w tym samym obciążeniu |

Sprawdzenie, że baza zawiera kod: `grep -E 'Successfully|files|Warning' BAZA.log` oraz `codeql database print-baseline BAZA`.
Baza z zerem plików daje zero wyników, które wyglądają jak czysty audyt.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/budowa-bazy.md`
