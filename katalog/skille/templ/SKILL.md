---
name: templ
description: "Kompiluje pliki .templ do kodu Go: komponenty HTML z parametrami o typach, automatycznym escapowaniem, pętlami, warunkami i kompozycją (templ 0.3). Wynik renderuje się do io.Writer, więc współpracuje z net/http, chi, echo, gin. Używaj zawsze, gdy w Go trzeba zbudować widoki HTML bez html/template, przy „szablony go”, „templ generate”, „komponent templ”, formatowaniu plików .templ (templ fmt) i kontroli składni. Interaktywność bez JS dodaje htmx, a style Tailwind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1291
  program: templ
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.3.1070"
---

# templ: szablony HTML w Go z kontrolą typów

templ to język szablonów, który zamienia `plik.templ` na `plik_templ.go`: każdy komponent to funkcja zwracająca `templ.Component` z metodą `Render(ctx, w)`. Błędy składni i typów wychodzą przy generowaniu i kompilacji, a nie w czasie działania. Treść wstawiana przez `{ zmienna }` jest escapowana. Moduł potrzebuje zależności `github.com/a-h/templ`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| widoki HTML w Go z kontrolą typów | **templ** |
| szablony tekstowe z biblioteki standardowej | `html/template` (bez generatora) |
| częściowe odświeżanie strony bez JS | `htmx` |
| kod Go z OpenAPI | `ogen` |
| formatowanie kodu Go | `gofmt`, `golangci-lint fmt` |

## Przepisy

### Generowanie kodu z komponentu

`templ generate` tworzy `*_templ.go` obok pliku `.templ`.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > strona.templ <<'E'
package main

templ Faktura(numer string, kwota string) {
	<article>
		<h1>Faktura { numer }</h1>
		<p>Do zapłaty: { kwota }</p>
	</article>
}
E
templ generate > /dev/null 2>&1
ls strona_templ.go
grep -E 'func Faktura\(' strona_templ.go
# oczekiwane: strona_templ.go
# oczekiwane: func Faktura(
```

### Renderowanie do standardowego wyjścia

Komponent ma metodę `Render`; treść z `{ zmienna }` jest escapowana.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > strona.templ <<'E'
package main

templ Wiersz(tekst string) {
	<p>{ tekst }</p>
}
E
printf 'package main\n\nimport (\n\t"context"\n\t"os"\n)\n\nfunc main() { _ = Wiersz("<b>x</b>").Render(context.Background(), os.Stdout) }\n' > main.go
templ generate > /dev/null 2>&1
go get github.com/a-h/templ@v0.3.1070 > /dev/null 2>&1
go run .
# limit: 300
# oczekiwane: <p>&lt;b&gt;x&lt;/b&gt;</p>
```

### Formatowanie i kontrola składni

`templ fmt` ujednolica plik, a niepoprawna składnia kończy generowanie błędem z numerem wiersza.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
printf 'package main\n\ntempl A() {\n<p>x</p>\n}\n' > a.templ
templ fmt . > /dev/null 2>&1
grep -c $'\t<p>x</p>' a.templ
printf 'package main\n\ntempl B() {\n\t<p>x\n}\n' > b.templ
templ generate > blad.txt 2>&1 || echo "blad kod=$?"
grep -c 'b.templ' blad.txt
# oczekiwane: 1
# oczekiwane: blad kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `templ not found in go.mod` przy generowaniu | moduł nie zależy od biblioteki templ | `go get github.com/a-h/templ@v0.3.1070`; kod zadziała po dodaniu zależności |
| plik `*_templ.go` w repozytorium rozjeżdża się ze źródłem | plik generowany | generuj w kroku budowy albo kontroluj `templ generate` i `git diff --exit-code` w CI |
| niezescapowany HTML z danych użytkownika | `templ.Raw` omija escapowanie | stosuj `{ zmienna }`; `templ.Raw` tylko dla zaufanej treści |
| brak podglądu na żywo | serwer podglądu `templ generate --watch --proxy` wymaga przeglądarki | na serwerze generuj jednorazowo i testuj `go run` |
| pomyłka w nazwie pakietu | plik `.templ` musi mieć deklarację `package` jak plik Go | ta sama nazwa pakietu co katalog |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `templ` · danaco-id-1291 · plik `SKILL.md`
