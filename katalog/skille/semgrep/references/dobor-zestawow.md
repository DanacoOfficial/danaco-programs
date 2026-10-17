---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/dobor-zestawow.md
temat: "Który zestaw reguł do jakiego języka i ryzyka: OWASP, sekrety, wstrzyknięcia, SSRF, deserializacja"
---

# Dobór zestawów reguł do języka i ryzyka

Kiedy czytać ten plik: przy wyborze `--config`, gdy `kontrola-sast.sh` nie wykrywa frameworka, i gdy trzeba
wiedzieć, czy dana klasa błędu jest w ogóle pokryta gotowymi regułami.

Ścieżka bazowa: `R=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly`. Zestaw to katalog
(`$R/python/flask`); `--config` można powtarzać.

## Zestawy podstawowe

| Język | Zawsze | Dokładaj, gdy w kodzie jest |
|---|---|---|
| Python | `python/lang`, `python/requests`, `python/cryptography`, `python/jwt` | `flask`, `flask`+`jinja2`, `django`, `fastapi`, `sqlalchemy`, `boto3`, `pymongo` |
| JavaScript | `javascript/lang`, `javascript/browser` | `express`, `react`, `vue`, `angular`, `jsonwebtoken`, `sequelize`, `shelljs`, `puppeteer` |
| TypeScript | `typescript/lang` **oraz** `javascript/lang` | `javascript/express`, `typescript/react`, `typescript/nestjs`, `typescript/angular` |
| Go | `go/lang` | `go/gorm`, `go/gorilla`, `go/template`, `go/grpc`, `go/jwt-go` |
| Java | `java/lang` | `java/spring`, `java/servlets`, `java/jax-rs` |
| PHP | `php/lang` | `php/laravel`, `php/symfony`, `php/doctrine`, `php/wordpress-plugins` |
| Ruby, Rust, C#, Kotlin | `<język>/lang` | `ruby/rails`, `csharp/dotnet` |
| Infrastruktura | `dockerfile/security`, `terraform/lang`, `yaml/kubernetes`, `yaml/github-actions`, `bash/lang` | pliki `Dockerfile*`, `*.tf`, manifesty |
| Wszystko | `generic/secrets` | zawsze |

Pułapka TypeScript: `typescript/lang` nie dał na próbce TS ani jednego trafienia — wszystkie 11 reguł
w wyniku pochodziło z `javascript/lang` i `javascript/express`. Skan TS samym `typescript/lang` jest więc
pustym wynikiem, który wygląda jak czysty kod. `kontrola-sast.sh` dokłada zestawy JS do TS automatycznie.

## Klasa ryzyka na zestaw (OWASP Top 10 2021)

| Ryzyko | Co zawiera rejestr | Luka, którą wypełniają reguły własne |
|---|---|---|
| A01 kontrola dostępu, ścieżki, przekierowania | `python/flask` (open-redirect), `javascript/express` (path-join-resolve-traversal), `go/lang` (filepath-clean-misuse) | `danaco-go-sciezka-z-danych-zadania`, `danaco-ts-przekierowanie` |
| A02 kryptografia | `python/cryptography`, `python/lang` (md5, sha1), `go/lang` (use-of-md5, missing-ssl-minversion), `javascript/node-crypto` | — |
| A03 wstrzyknięcia (SQL, polecenia, szablony, XSS) | taint SQL w `python/lang`, `javascript/lang`, `go/lang`; `subprocess`, `exec`, `render-template-string` | `danaco-sql-z-danych-zadania`, `danaco-innerhtml-zmienna` |
| A05 błędna konfiguracja | `python/flask` (debug), `dockerfile/security`, `yaml/kubernetes`, `terraform/*` | — |
| A07 uwierzytelnianie, sekrety | `generic/secrets` (formaty znanych kluczy), `javascript/express` (hardcoded JWT) | `danaco-sekret-w-kodzie`, `danaco-ts-sekret-w-kodzie`, `danaco-go-sekret-w-kodzie` (nazwa zmiennej + wartość) |
| A08 deserializacja | `python/lang` (pickle, yaml.load, marshal), `java/lang`, `go/lang/security/deserialization` | — |
| A10 SSRF | `python/requests` i `python/flask` (ssrf-requests), `go/lang` (tainted-url-host, częściowo) | `danaco-ts-ssrf`, `danaco-go-ssrf` |

Czego rejestr nie robi: autoryzacja na poziomie obiektu (IDOR), brak uwierzytelniania na trasie,
podatne wersje zależności, błędy logiki. To `zap` (działająca aplikacja), `osv-scanner` i `trivy`
(zależności), czytanie tras przez człowieka.

## Sekrety: dwie warstwy

1. `generic/secrets` rozpoznaje **format** (klucze AWS, tokeny GitHub, klucze prywatne). Nie złapie
   `app.secret_key = "tajny-klucz-produkcyjny-2026"` — to zwykły napis (zmierzone: pominięte w Pythonie, TS i Go).
2. Reguły własne `danaco-*-sekret-w-kodzie` łapią **nazwę** (`password`, `secret`, `token`, `klucz`) przypisaną do
   literału o długości ≥ 8 (Python) albo ≥ 12 (TS, Go). Dają fałszywe trafienia na stałych typu `TOKEN_HEADER = "X-Auth-Token"`;
   wtedy dopisz przypadek `ok` do testu i zawęź `regex`.
3. Historia gita: `gitleaks`. Semgrep widzi tylko bieżące pliki.

## SSRF i deserializacja

SSRF wymaga źródła (parametr żądania) i ujścia (klient HTTP). Gotowe reguły Pythona działają tak; dla TS i Go
użyj reguł z `assets/reguly-danaco/typescript.yaml` i `go.yaml`. Poprawka to lista dozwolonych hostów po
`new URL(...).hostname` / `url.Parse(...).Hostname()`, nie filtr słów w adresie. Deserializacja: `pickle`,
`yaml.load` bez `SafeLoader`, `marshal`, `ObjectInputStream` z danymi spoza zaufania — zawsze błąd, poprawka to
JSON albo `yaml.safe_load`.

## Gdy brakuje zestawu

`ls $R/<język>` i `ls $R/<język>/<framework>`. Rejestr jest lustrem offline; nie ma `--config auto`. Brak reguł
dla frameworka: napisz własną regułę (`pisanie-regul.md`) albo użyj `codeql` dla Java, C, Go z przepływem między funkcjami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/dobor-zestawow.md`
