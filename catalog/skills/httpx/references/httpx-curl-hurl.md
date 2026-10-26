---
skill: httpx
danaco-id: danaco-id-0282
program: httpx
plik: references/httpx-curl-hurl.md
temat: "Wybór między httpx, curl i hurl oraz odpowiedniki opcji"
---

# httpx, curl czy hurl

Kiedy czytać ten plik: gdy decydujesz, którym narzędziem wysłać żądanie HTTP, albo przepisujesz
polecenie z dokumentacji API (zwykle w składni curl) na httpx lub odwrotnie.

## Wybór

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| obejrzeć odpowiedź z nagłówkami i ładnym JSON | `httpx` | czytelny podgląd bez dodatkowych opcji |
| status lub pole w skrypcie powłoki | `curl -s -o plik -w '%{http_code}'` | przewidywalne wyjście i kody błędów (6, 7, 28, 22 z `-f`) |
| łańcuch żądań z asercjami, test API w CI | `hurl` | plik testu, zmienne, sprawdzenia |
| logika w Pythonie, wiele adresów, ponowienia | biblioteka httpx (`python-wiedza`) | `references/biblioteka-python.md` |

Kod wyjścia polecenia `httpx` to 0 albo 1 — nie mówi, czy zawiodła sieć, czy serwer zwrócił 4xx.

## Odpowiedniki opcji

| curl | httpx |
|---|---|
| `-X PUT` | `-m PUT` |
| `-H 'X-A: b'` | `-h X-A b` |
| `--get --data-urlencode 'q=Łódź'` | `-p q Łódź` |
| `-H 'Content-Type: application/json' -d '{…}'` | `-j '{…}'` |
| `-F imie=Jan -F plik=@a.txt` | `-d imie Jan -f plik a.txt` |
| `-u jan:tajne` | `--auth jan tajne` |
| `-L` | `--follow-redirects` |
| `-m 10` | `--timeout 10` |
| `-o plik` | `--download plik` |
| `-k` | `--no-verify` |
| `--http2` | `--http2` |
| `-x http://p:3128` | `--proxy http://p:3128` |
| `-v` | `-v` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `httpx` · danaco-id-0282 · plik `references/httpx-curl-hurl.md`
