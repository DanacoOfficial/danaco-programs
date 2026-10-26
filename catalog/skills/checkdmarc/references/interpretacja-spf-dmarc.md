---
skill: checkdmarc
danaco-id: danaco-id-0057
program: checkdmarc
plik: references/interpretacja-spf-dmarc.md
temat: "Jak czytać wynik checkdmarc: SPF, DMARC, MTA-STS, DNSSEC, BIMI, ocena ryzyka i przykład domen Danaco"
---

# checkdmarc: interpretacja wyniku

## Kiedy czytać ten plik

Czytaj ten plik, gdy masz już wynik `checkdmarc` i musisz powiedzieć, co z niego wynika: czy konfiguracja
poczty domeny jest poprawna, jakie jest ryzyko podszycia się pod domenę, co zalecić klientowi i jak
odczytać konkretne pola JSON. Plik zawiera objaśnienie rekordów, tabelę ustaleń z poziomem ryzyka, wzorce
wyciągania danych przez `jq` i wynik oceny domen Danaco z 1 października 2026.

## Spis treści

1. SPF
2. DMARC
3. MTA-STS, TLS-RPT, DNSSEC i BIMI
4. Tabela ustaleń i zaleceń
5. Wzorce jq
6. Przykład: domeny Danaco
7. Pułapki odczytu

## 1. SPF

SPF (Sender Policy Framework) to rekord TXT w DNS wymieniający serwery uprawnione do wysyłania poczty w
imieniu domeny, na przykład `v=spf1 include:_spf.google.com ~all`.

- `include:` dołącza politykę innej domeny, zwykle dostawcy poczty.
- `~all` (soft fail) oznacza pocztę z niewymienionych serwerów jako podejrzaną, ale jej nie odrzuca.
- `-all` (hard fail) wymaga odrzucenia poczty z niewymienionych serwerów. To zalecana wartość dla domeny w
  pełni skonfigurowanej, nie będącej w budowie.
- `+all` pozwala wysyłać komukolwiek i unieważnia sens SPF; to błąd krytyczny do natychmiastowej poprawy.
- Brak rekordu SPF program zgłasza w sekcji `spf` wyniku (pola `error` i `warnings`). Domena bez SPF
  jest łatwym celem podszywania się.
- Limit zapytań DNS w SPF wynosi 10; pole `dns_lookups` pokazuje, ile zapytań zużywa rekord.
  Domena z 0 lub 4 zapytaniami jest daleko od limitu.

## 2. DMARC

Rekord TXT pod nazwą `_dmarc.domena.pl`, na przykład `v=DMARC1; p=reject; rua=mailto:raporty@domena.pl; pct=100`.

- `p=none`: tylko monitorowanie, bez działań po niepowodzeniu SPF i DKIM. To typowy pierwszy krok wdrożenia,
  docelowo przechodzi w `quarantine` albo `reject`.
- `p=quarantine`: poczta niepowodząca weryfikacji trafia do spamu.
- `p=reject`: poczta niepowodząca weryfikacji jest odrzucana na serwerze odbiorcy. To najsilniejsza
  ochrona i zalecany cel dla domeny produkcyjnej.
- `rua=mailto:...`: adres zbiorczych raportów o nieudanych weryfikacjach. To cenne źródło informacji o próbach
  podszycia się pod domenę klienta.
- `adkim` i `aspf` określają rygor dopasowania domen: `s` (strict) wymaga dokładnej zgodności, `r` (relaxed)
  dopuszcza subdomeny. W wyniku widać je jako pola `dmarc_adkim` w CSV.
- Parametr `pct` jest oznaczony jako przestarzały w DMARCbis, więc nowych wdrożeń nie opieraj na stopniowaniu
  przez `pct`.

Brak `p=reject` nie jest błędem technicznym, ale ryzykiem podszywania. Opisz to klientowi jako ryzyko, a nie
jako awarię.

## 3. MTA-STS, TLS-RPT, DNSSEC i BIMI

- **MTA-STS** wymusza szyfrowane połączenia między serwerami poczty. Sprawdzaj go po polu
  `.mta_sts.policy.mode`: `testing` oznacza politykę istniejącą, lecz nie wymuszaną, a docelowa wartość to
  `enforce`. Brak polityki nie zawsze daje `valid: false`, więc samo pole `valid` nie wystarcza.
- **TLS-RPT** dostarcza raporty o błędach TLS; jego obecność oznacza, że raporty dochodzą.
- **DNSSEC** podpisuje strefę DNS. Pole `dnssec` w wyniku ma wartość logiczną. Brak DNSSEC osłabia ochronę
  przed podszyciem DNS, ale zależnie od profilu ryzyka klienta nie zawsze jest krytyczny.
- **BIMI** pokazuje logo marki w skrzynce odbiorcy i wymaga egzekwowanego DMARC. To element opcjonalny.
- Pole `record` występuje dla SPF i DMARC, ale nie dla MTA-STS.

## 4. Tabela ustaleń i zaleceń

| Ustalenie z `checkdmarc` | Ryzyko | Zalecenie |
|---|---|---|
| brak rekordu SPF | wysokie | dodać `v=spf1 include:... -all`, na start dopuszczalne `~all` |
| SPF z `+all` | krytyczne | błąd konfiguracji, zmienić natychmiast |
| brak rekordu DMARC | wysokie | dodać przynajmniej `p=none` z `rua=` do monitorowania przed przejściem na `reject` |
| DMARC `p=none` od lat | średnie | domena tylko monitoruje, rozważyć `quarantine` i `reject` |
| `dnssec: false` | niskie do średniego | zalecić DNSSEC u rejestratora domeny |
| MX bez wsparcia STARTTLS | wysokie | poczta może iść niezaszyfrowana między serwerami; poprawić u dostawcy poczty |
| MTA-STS w trybie `testing` | niskie | po okresie obserwacji przejść na `enforce` |

Pusta sekcja `dmarc` albo jej brak w JSON oznacza brak rekordu DMARC w ogóle. To samo w sobie jest ustaleniem
audytu: domena jest podatna na spoofing bez polityki odrzucania.

## 5. Wzorce jq

Jeden wiersz podsumowania na domenę (działa dla listy domen; dla jednej domeny wynik jest obiektem, więc
użyj skryptu `scripts/raport-domen.sh`, który obsługuje oba kształty):

```bash
jq -r '.[] | "\(.domain) SPF:\(.spf.valid) lookups:\(.spf.dns_lookups) DMARC:\(.dmarc.record) MTA-STS:\(.mta_sts.policy.mode // "brak") DNSSEC:\(.dnssec)"' wynik.json
```

Ostrzeżenia SPF i DMARC razem, z nazwą domeny:

```bash
jq -r '.[] | .domain as $d | [.spf.warnings[], .dmarc.warnings[]] | .[] | "\($d): \(.)"' wynik.json
```

Do prostych kontroli w skryptach wystarczy `jq -r '.domain'` dla jednej domeny albo `jq length` dla liczby
sprawdzonych domen.

## 6. Przykład: domeny Danaco (stan z 1 października 2026)

| Element | danaco-nexus.pl | danacogroup.com.pl | Ocena |
|---|---|---|---|
| SPF | `v=spf1 ip4:5.39.69.152 -all`, 0 zapytań | `v=spf1 mx include:mx.ovh.com -all`, 4 zapytania | oba poprawne, `-all` to twarde odrzucenie, limit 10 zapytań daleko |
| ostrzeżenie SPF | brak | `ptr mechanism should not be used` w rekordach OVH | w cudzym `include`, informacyjne, nie do naprawy po naszej stronie |
| DMARC | `p=none; adkim=s; aspf=s` | `p=none; aspf=r` | nieegzekwowany, `p=none` tylko raportuje; następny krok `p=quarantine` po przeglądzie raportów `rua` |
| MTA-STS | `mode: testing`, `max_age` 604800 | `mode: testing` | polityka istnieje, ale w trybie testowym; docelowo `enforce` |
| TLS-RPT | jest | jest | raporty o błędach TLS dochodzą |
| DNSSEC | brak | jest | brak DNSSEC osłabia ochronę przed podszyciem DNS |
| BIMI | brak | brak | opcjonalne; wymaga egzekwowanego DMARC |

## 7. Pułapki odczytu

- Brak polityki MTA-STS nie zawsze daje `valid: false`; czytaj `.mta_sts.policy.mode`.
- Pole `record` jest dla SPF i DMARC, a nie dla MTA-STS.
- Ostrzeżenia z cudzych rekordów `include` (na przykład `ptr mechanism should not be used` u dostawcy poczty)
  są informacją, nie wadą konfiguracji domeny.
- Wynik zależy od pamięci podręcznej resolvera. Po zmianie rekordu poczekaj na wygaśnięcie TTL.
- Kolejność domen w wyniku może różnić się od kolejności argumentów.
- Dla `google.com` wynik pokazał `dnssec: false` i politykę DMARC `reject`; brak DNSSEC nie przekreśla
  poprawnej polityki odrzucania poczty.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkdmarc` · danaco-id-0057 · plik `references/interpretacja-spf-dmarc.md`
