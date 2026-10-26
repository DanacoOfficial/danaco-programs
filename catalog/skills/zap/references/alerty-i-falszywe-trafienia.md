---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/alerty-i-falszywe-trafienia.md
temat: "Czytanie alertów: ryzyko, pewność, dowód, fałszywe trafienia i ich wyciszanie"
---

# Czytanie alertów i fałszywe trafienia

Kiedy czytać ten plik: gdy masz raport i musisz zdecydować, co jest realne, co pilne, a co szumem.

## Anatomia alertu (`traditional-json`)

| Pole | Znaczenie | Jak używać |
|---|---|---|
| `pluginid` | identyfikator reguły, stały | klucz w skryptach, wyciszeniach i porównaniach |
| `riskcode` | 0 informacja, 1 niskie, 2 średnie, 3 wysokie | próg kontroli; nie czytaj `riskdesc`, bo jest tłumaczony |
| `confidence` | 0 fałszywy, 1 niska, 2 średnia, 3 wysoka, 4 potwierdzona | niska pewność = zweryfikuj ręcznie zanim zgłosisz |
| `instances[]` | każde trafienie: `uri`, `method`, `param`, `attack`, `evidence`, `otherinfo` | **dowód**: co dokładnie wysłano i co odpowiedziało |
| `count` | liczba wystąpień | jeden brakujący nagłówek na 40 adresach to jedna poprawka, nie 40 |
| `solution`, `reference`, `cweid`, `wascid` | zalecenie, źródła, klasa błędu | do zgłoszenia i SARIF |

Ryzyko × pewność: wysokie z pewnością wysoką to pilne; średnie z pewnością niską to „sprawdź”; informacyjne
to wiedza o aplikacji, nie usterka.

## Pasywne: co jest zwykle prawdziwe

Brakujące nagłówki (CSP 10038, `nosniff` 10021, anty-clickjacking 10020, HSTS 10035) są prawdziwe z definicji — odpowiedź
ich nie zawiera. Wartość zależy od kontekstu: HSTS nie dotyczy HTTP na `127.0.0.1` (ZAP go pomija na HTTP), a
anty-clickjacking nie dotyczy odpowiedzi API zwracających JSON. Ciasteczko bez `HttpOnly` (10010) i bez `SameSite` (10054)
jest prawdziwe dla ciasteczka sesji, a nieistotne dla ciasteczka z preferencją interfejsu.

## Aktywne: co weryfikować

1. **Czy atak naprawdę zadziałał?** XSS: wartość `attack` pojawia się w odpowiedzi w kontekście wykonywalnym (poza `<textarea>`, komentarzem i atrybutem w cudzysłowie, który został zamknięty). SQL injection: różnica odpowiedzi między warunkiem prawdziwym a fałszywym albo komunikat bazy w `evidence`.
2. **Powtórz ręcznie** `curl` z `attack` z instancji — to dowód do zgłoszenia i do testu regresji.
3. **Sprawdź odpowiedź prawdziwą i fałszywą**: reguły boolowskie mylą się, gdy strona sama zwraca zmienną treść (licznik, czas, losowy token). Ta sama odpowiedź na różne warunki = fałszywy alarm.
4. **Reguły czasowe** (`40019` itd.) na obciążonym serwerze dają fałszywe trafienia: opóźnienie pochodzi z kolejki, nie z `sleep`.

## Typowe fałszywe i drugorzędne trafienia

| Alert | Dlaczego bywa fałszywy | Jak sprawdzić |
|---|---|---|
| CSP: Wildcard Directive, `unsafe-inline` | świadoma decyzja dla starego kodu | czy są skrypty inline; plan migracji do `nonce` |
| Timestamp Disclosure (10096), Information Disclosure — Suspicious Comments (10027) | liczby przypominające czas, słowa „debug” w bibliotekach | `evidence` w pliku zewnętrznej biblioteki = szum |
| Cookie No HttpOnly | ciasteczko czytane przez JS z założenia (np. token CSRF dla SPA) | nazwa ciasteczka i jego rola |
| Application Error Disclosure (90022) | komunikat 500 na zepsutym żądaniu | czy w odpowiedzi jest ślad stosu lub zapytanie SQL (prawdziwe) czy ogólny komunikat (szum) |
| Cross-Domain Misconfiguration (10098) | `Access-Control-Allow-Origin: *` na publicznym API bez ciasteczek | czy API zwraca dane zależne od sesji |
| Modern Web Application (10109) | informacja, że pająk klasyczny nie wystarczy | uruchom `spiderAjax` |

## Wyciszanie: tylko z uzasadnieniem

Zadanie `alertFilter` zmienia ryzyko albo wycisza (`newRisk: False Positive`) alert dla reguły i, jeśli trzeba,
adresu lub parametru:

```yaml
- type: alertFilter
  alertFilters:
    - {ruleId: 10027, ruleName: "Podejrzane komentarze", newRisk: "False Positive", url: ".*/statyczne/.*", urlIsRegex: true}
```

Zasady: wyciszenie dotyczy **konkretnej** reguły i adresu, nigdy całej klasy; każdy wpis ma powód w komentarzu planu
(kto, dlaczego, do kiedy). Wyciszenie, które „uciszyło kontrolę”, a nie zostało zweryfikowane, to ukryta luka.

## Co raport musi odróżnić

- **Potwierdzone** (powtórzone ręcznie, dowód w zgłoszeniu).
- **Do weryfikacji** (pewność niska lub średnia, nie powtórzone).
- **Odrzucone** (fałszywe z uzasadnieniem — wolno je pokazać, żeby następny skan ich nie wskrzeszał).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/alerty-i-falszywe-trafienia.md`
