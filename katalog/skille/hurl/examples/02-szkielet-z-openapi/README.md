# Przykład 02: od OpenAPI do testów – szkielet i uzupełnienie

**Zadanie.** Mając `openapi.yaml` API klientów (5 operacji), szybko zbudować testy kontraktu.

**Polecenia (sprawdzone 01.10.2026).**
```bash
H=/danaco-nexus/danaco-programs/katalog/skille/hurl; E=$H/examples/02-szkielet-z-openapi
python3 $H/scripts/szkielet-z-openapi.py $E/openapi.yaml --wyjscie $TMPDIR/szkielet.hurl
python3 $H/examples/01-api-klienci/serwer.py 19011 & P=$!
printf 'baza=http://127.0.0.1:19011\nlogin=jan@example.pl\n' > $TMPDIR/env2
hurl --test --variables-file $TMPDIR/env2 --secret haslo=Tajne-Haslo-1 $TMPDIR/szkielet.hurl   # surowy
hurl --test --variables-file $TMPDIR/env2 --secret haslo=Tajne-Haslo-1 $E/uzupelniony.hurl     # po uzupełnieniu
kill $P
```
**Wynik.**
- Generator: `zapisano szkielet.hurl: 5 operacji` – na operację: żądanie, `Authorization` gdy wymaga
  bezpieczeństwa, `[Query]` z przykładów, ciało JSON z przykładów schematu, pierwszy status 2xx,
  `Content-Type`, typy pól wymaganych (`isString`, `isInteger`, `isCollection`, `isIsoDate` dla
  `date-time`), komentarz `# TODO` z pozostałymi statusami. `hurlfmt --check` – kanoniczny.
- Surowy szkielet: kod 3, `Undefined variable` – brak `token` i `id` (zgodnie z założeniem: szkielet to
  start, nie gotowy test).
- `uzupelniony.hurl` (+ logowanie z `redact`, `[Captures] id`, 401 bez tokenu, 422 walidacji, 404 po
  usunięciu, `count <= 2`): **9 żądań, zielono, 2 ms**.

**Ocena.** Generator oszczędza przepisywanie ścieżek i pól, ale nie zna reguł biznesowych – wartości
(np. przycięcie nazwy, kody błędów walidacji) i przepływy dopisuje człowiek. Specyfikację przed
generowaniem sprawdź `spectral lint`.
