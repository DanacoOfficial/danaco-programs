# Przykład 03: kontrola publicznej witryny (monitoring syntetyczny)

**Zadanie.** Po wdrożeniu strony klienta i cyklicznie sprawdzać obietnice: HTTP→HTTPS, certyfikat
ważny > 14 dni, czas < 2 s, HTML z tytułem i `lang`, HSTS i `nosniff`, prawdziwe 404 (nie „miękkie
404” z kodem 200), `robots.txt`.

**Polecenie (sprawdzone 01.10.2026, sieć przez pośrednika serwera).**
```bash
hurl --test --continue-on-error --error-format long --variable domena=github.com \
  /danaco-nexus/danaco-programs/katalog/skille/hurl/examples/03-kontrola-witryny/witryna.hurl
```
**Wyniki.**
| Domena | Wynik | Uwagi |
|---|---|---|
| github.com | **zielono**, 4 żądania w 270 ms | wszystkie obietnice spełnione |
| example.com | kod 4: brak przekierowania na HTTPS (`status` 200), brak `Strict-Transport-Security`, brak `X-Content-Type-Options`, `robots.txt` → 404 | strona demonstracyjna – typowy obraz „surowego” serwera |
| www.gov.pl | nieistniejąca strona i `robots.txt` → **301** zamiast 404/200 | serwis przekierowuje (np. na stronę z ukośnikiem) – zdecyduj, czy to obietnica (wtedy `[Options] location: true`), czy błąd |

`--continue-on-error` jest tu celowy: raport ma pokazać wszystkie złamane obietnice naraz.
`{{newUuid}}` w adresie 404 gwarantuje, że strona naprawdę nie istnieje. Uruchamiaj tylko GET/HEAD,
nie częściej niż co kilka minut; kod ≠ 0 = alarm.
