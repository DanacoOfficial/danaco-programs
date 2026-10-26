---
skill: keepassxc-cli
danaco-id: danaco-id-0069
program: keepassxc-cli
plik: references/sekrety-kdf-i-sila-hasel.md
temat: "Obchodzenie się z sekretami, wyprowadzanie klucza (KDF) i czas otwarcia bazy, ocena siły haseł, polityka haseł dla klienta"
---

# Sekrety, KDF i siła haseł

**Kiedy czytać ten plik.** Sięgnij po niego, gdy tworzysz bazę, którą otrzyma klient, dobierasz politykę haseł, interpretujesz wynik `estimate` albo zastanawiasz się, jak przekazać hasło główne bez ujawniania go w argumentach i na ekranie. Pomiary wykonano 01.10.2026 w KeePassXC 2.7.10.

## Zasady obchodzenia się z sekretami

1. **Hasło główne podawaj z pliku o prawach 0600 przez przekierowanie** (`< glowne`), nigdy jako argument. Argumenty widać w `ps`.
2. **`db-create` i `import` pytają o hasło dwa razy**, więc plik z hasłem ma dwa wiersze (`glowne2`).
3. **Sekret czytaj przez `$(< plik)` lub `< plik`.** Polecenie `cat` na pliku z hasłem blokuje straż sekretów powłoki.
4. **Odczytane hasła nigdy nie trafiają na ekran ani do odpowiedzi.** `show -s -a Password` stosuj tylko w podstawieniu `$(…)` do kolejnego polecenia.
5. **`export -f csv` i `show -s` ujawniają hasła jawnym tekstem.** Używaj ich tylko na wyraźne polecenie, a wynik kieruj do pliku 0600.
6. **Jawne pliki z hasłami (CSV klienta, eksport) twórz jak najrzadziej.** Konwersję rób w potoku (przepis o migracji w `references/migracja-audyt-i-scalanie.md`).
7. **`rm` na tym serwerze przenosi do kosza** `/danaco-nexus/danaco-trash`, opróżnianego po dobie. Jawny plik z hasłami poleży tam; zgłoś właścicielowi, jeśli trzeba go usunąć od razu.
8. **Bazę dla klienta i hasło główne przekazuj różnymi kanałami.**

Przygotowanie plików z hasłem:

```
umask 077
printf '%s\n' "$HASLO" > glowne
printf '%s\n%s\n' "$HASLO" "$HASLO" > glowne2
```

## Wyprowadzenie klucza (KDF)

Pomiar czasu otwarcia bazy zależnie od sposobu utworzenia:

| Tworzenie | KDF w `db-info` | Czas otwarcia |
|---|---|---|
| `db-create -p` (domyślnie) | AES, 1 000 000 rund | 0,05 s |
| `db-create -p -t 1000` | AES, 63 829 788 rund | 0,79 s |
| `import -p -t 1000` | AES, 81 081 080 rund | około 0,8 s |

Jak to czytać:

- Czas otwarcia równa się kosztowi każdej próby zgadnięcia hasła głównego.
- Domyślne 0,05 s jest około 16 razy słabsze niż cel około 1 s, który ustawia graficzny KeePassXC.
- Przy bazach oddawanych klientowi zawsze używaj `-t 1000` (cel w milisekundach).
- CLI nie przełącza na Argon2. Jeśli klient chce Argon2id, zmieni to w KeePassXC (Baza danych, Ustawienia, Bezpieczeństwo).
- W CLI zostaje AES-KDF z dużą liczbą rund.

Koszt takiego ustawienia: każde polecenie na bazie otwiera ją od nowa (około 0,8 s). Pętla stu poleceń `add` trwa ponad minutę, więc masowe wpisy rób importem XML.

## Siła haseł: jak czytać `estimate`

Polecenie `estimate -a` używa zxcvbn ze słownikami angielskimi. Zmierzone wartości:

| Hasło | Długość | Entropia wg `estimate` | Ocena realna |
|---|---|---|---|
| `Haslo123!` | 9 | 27,8 bit | słabe: wzorzec słowo, cyfry, znak |
| `Wiosna2026` | 10 | 29,0 bit | słabe: pora roku i rok |
| `Tr0ub4dor&3` | 11 | 46,7 bit | słabe: podmiany liter znane łamaczom |
| `zazolcgeslajazn` | 15 | 67,6 bit | zawyżone: polskie słowa są dla zxcvbn losowe |
| `generate -L 16 -l -U -n -s --every-group` | 16 | 105,1 bit | mocne |
| `diceware -W 4` | około 33 | 91,8 bit | zawyżone: faktycznie 4 razy 12,9 = 51,7 bit |
| `diceware -W 6` | około 40 | 123,0 bit | faktycznie 6 razy 12,9 = 77,5 bit, mocne |

Wnioski:

- Dla haseł wygenerowanych licz entropię teoretycznie: długość razy log2(alfabet).
- Szesnaście znaków z około 90 symboli daje około 104 bit.
- Dla diceware: liczba słów razy 12,9 bit (lista EFF, 7776 słów).
- Wynik `estimate` traktuj jako górną granicę i sygnał ostrzegawczy dla haseł wymyślonych przez ludzi.
- Polskie hasła `estimate` ocenia za wysoko.

## Polityka haseł do zaproponowania klientowi

| Przeznaczenie | Polecenie lub zasada | Uzasadnienie |
|---|---|---|
| hasła do systemów, których nikt nie przepisuje | `generate -L 20 -l -U -n -s --every-group` | co najmniej 120 bit |
| hasła przepisywane ręcznie lub dyktowane | `--exclude-similar` albo diceware | brak mylonych znaków `0/O`, `1/l/I` |
| hasło główne bazy | diceware, co najmniej 6 słów | co najmniej 77 bit, da się zapamiętać |
| wszystkie konta | osobne hasło dla każdego | audyt pokazuje „Powtarzalne hasła: 0” |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `keepassxc-cli` · danaco-id-0069 · plik `references/sekrety-kdf-i-sila-hasel.md`
