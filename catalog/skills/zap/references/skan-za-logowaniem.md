---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/skan-za-logowaniem.md
temat: "Kontekst, uwierzytelnianie formularzem i nagłówkiem, weryfikacja sesji, użytkownik w pająku i skanie"
---

# Skan za logowaniem

Kiedy czytać ten plik: gdy aplikacja ma panel, konto użytkownika albo API z tokenem.

## Dlaczego to osobny temat

Bez zalogowania pająk widzi stronę główną i formularz logowania, czyli kilka procent aplikacji. Skan, który
kończy się zielono na ekranie logowania, niczego nie dowodzi. Drugi typowy błąd: sesja wygasa w połowie skanu,
ZAP skanuje dalej jako anonim i nikt tego nie zauważa. Dlatego logowanie **i jego weryfikacja** to dwie osobne części planu.

## Elementy planu (`assets/plan-logowanie.yaml`)

| Element | Rola |
|---|---|
| `urls` i `includePaths` | co należy do kontekstu; poza kontekstem ZAP nie skanuje |
| `authentication.method` | `form` (formularz POST), `json` (logowanie JSON), `http` (podstawowe lub Digest), `script` (własny skrypt), `manual` (sesja przeniesiona ręcznie) |
| `loginRequestBody` | treść żądania z `{%username%}` i `{%password%}`; nazwy pól muszą zgadzać się z formularzem |
| `verification` | skąd ZAP wie, że jest zalogowany: `loggedInRegex` (obecny po zalogowaniu, np. „Wyloguj”) albo `loggedOutRegex` (obecny po wylogowaniu, np. pole formularza logowania) |
| `sessionManagement` | `cookie` dla ciasteczka sesji, `http` dla nagłówka; to ZAP odtwarza po wygaśnięciu |
| `users` | konto testowe; hasło ze zmiennej `${HASLO_ZAP}`, nie z pliku |
| `user: jan` w `spider` i `activeScan` | bez tego zadanie biegnie jako anonim |

## Procedura

1. **Ręcznie sprawdź logowanie** `curl -i -d 'uzytkownik=jan&haslo=…' ADRES/logowanie`: kod, `Set-Cookie`, przekierowanie, treść po zalogowaniu.
2. Wybierz **dwa niezależne znaczniki** zalogowania: tekst obecny tylko po zalogowaniu i tekst obecny tylko po wylogowaniu.
3. W planie dodaj zadanie `requestor` z `user` na chronionej stronie i `responseStatusCode: 200`. Jeśli kończy się błędem — logowanie nie działa; napraw zanim ruszy pająk.
4. Pająk z `user` i `logoutAvoidance: true`; w `excludePaths` wyłącz wylogowanie (`.*/wyloguj.*`).
5. Test statystyki pająka: liczba adresów po logowaniu ma być większa niż bez niego; porównaj z trybem anonimowym.
6. Skan aktywny z `user`. Po skanie sprawdź w dzienniku aplikacji, że żądania szły z sesją konta testowego.

## Uwierzytelnianie nagłówkiem lub tokenem

API z `Authorization: Bearer …` nie ma formularza. Najprostszy sposób to zadanie `replacer`, które dokłada
nagłówek do każdego żądania (`assets/plan-api.yaml`, token ze zmiennej `${TOKEN_API}`). Gdy token wygasa,
ZAP go sam nie odnowi — wygeneruj token o długości życia dłuższej niż skan albo użyj uwierzytelniania skryptem.
Dla aplikacji, w której logowanie wymaga JavaScriptu, użyj `method: json` albo przeglądarkowego `authhelper`, a
w ostateczności zaloguj się ręcznie i przenieś ciasteczko jako `Cookie` regułą `replacer`.

## Ochrona kont i danych

Konto testowe ma najmniejsze uprawnienia i dane fikcyjne. Skan aktywny na koncie administratora potrafi usunąć
rekordy, zmienić hasła i wysłać wiadomości — wyklucz takie ścieżki i nigdy nie używaj konta produkcyjnego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/skan-za-logowaniem.md`
