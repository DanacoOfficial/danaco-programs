---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/smtp-conversation.md
temat: "Czytanie wypisu rozmowy SMTP, kody odpowiedzi i kody wyjścia swaksa"
---

# Rozmowa SMTP: jak ją czytać

Kiedy czytać ten plik: gdy trzeba zinterpretować wypis swaksa, kod odpowiedzi serwera albo kod wyjścia.

## Znaczniki w wypisie

| Znacznik | Znaczenie |
|---|---|
| `===` | informacja swaksa (połączenie, TLS, certyfikat) |
| ` ->` | klient wysłał do serwera |
| `<-` | serwer odpowiedział |
| ` ~>` i `<~` | to samo po zaszyfrowaniu TLS |
| `<**` albo `<~*` | odpowiedź błędna: swaks uznał ją za niezgodną z oczekiwaniem |
| `***` | błąd klienta lub krok, który się nie udał (TLS, AUTH, połączenie) |

Rozmowę z szyfrowaniem rozpoznasz po zmianie ` ->` na ` ~>` po `STARTTLS`; w wypisie z `--tls-on-connect` jest ` ~>` od początku.

## Kody odpowiedzi

| Kod | Znaczenie | Typowa przyczyna |
|---|---|---|
| 220 | gotowość | baner |
| 250 | polecenie wykonane | przyjęcie nadawcy, adresata, wiadomości |
| 354 | wysyłaj treść | odpowiedź na `DATA` |
| 421 | usługa niedostępna, rozłączenie | przeciążenie, limit połączeń |
| 450, 451 | tymczasowa odmowa | greylisting, limit szybkości, błąd serwera; nadawca ponawia |
| 452 | brak miejsca | skrzynka przepełniona |
| 500, 501, 502, 503 | błąd składni lub kolejności | zły adres w kopercie, polecenie bez poprzednika |
| 530 | wymagane uwierzytelnienie lub TLS | `MAIL` bez `AUTH`, `AUTH` bez `STARTTLS` |
| 535 | błędne dane logowania | hasło, mechanizm |
| 550 | trwała odmowa skrzynki | adresat nieznany, polityka |
| 552 | przekroczony rozmiar | limit `SIZE` |
| 553 | niedozwolona nazwa skrzynki | nadawca spoza domeny serwera |
| 554 | transakcja nieudana | odmowa przekazywania (relay), treść uznana za spam, polityka |

Rozszerzone kody `5.7.1`, `4.2.2` itd. (RFC 3463) doprecyzowują: pierwsza cyfra to klasa (4 tymczasowa, 5 trwała), druga temat (1 adres, 2 skrzynka, 3 system poczty, 7 bezpieczeństwo).

## Kody wyjścia swaksa

| Kod | Etap |
|---|---|
| 0 | wiadomość przyjęta |
| 1 | błąd opcji w wierszu poleceń |
| 2 | nie połączono z serwerem |
| 6 | serwer zamknął połączenie, a nie było bardziej szczegółowego kodu |
| 10 | brak modułu Perla wymaganego przez opcję |
| 21 | baner odrzucony |
| 22 | EHLO/HELO odrzucone |
| 23 | `MAIL FROM` odrzucony |
| 24 | żaden adresat nie przyjęty |
| 25 | `DATA` odrzucone |
| 26 | treść odrzucona po kropce kończącej |
| 27 | błąd po `QUIT` |
| 28 | `AUTH` nieudane |
| 29 | TLS nieudane |
| 32 | EHLO po TLS odrzucone |

Kod 24 oznacza, że ŻADEN adresat nie został przyjęty; przy kilku adresatach część może być przyjęta, a wiadomość i tak zostanie wysłana do nich z kodem 0. Skrypt `scripts/diagnoza-smtp.sh` tłumaczy kod na etap i pokazuje odpowiedź serwera.

## Rozmowa serwera próbnego

Adresaci i nadawcy z nazw: `nieznany@` 550, `pelna@` 452, `szara@` 451, `zablokowany@` 554, adresat spoza `example.test` i `localhost` 554 (relay), nadawca `spamer@` 553, treść z ciągiem `XSPAM` 554 po kropce, `SIZE` powyżej limitu 552.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/smtp-conversation.md`
