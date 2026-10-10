---
name: age
description: "Szyfruje i odszyfrowuje całe pliki (age 1.2.1, X25519, klucze SSH, format ASCII) oraz generuje pary kluczy poleceniem age-keygen. Używaj zawsze, gdy trzeba zaszyfrować plik, archiwum, zrzut bazy albo kopię dla konkretnego odbiorcy lub kilku odbiorców, przekazać plik klientowi w postaci zaszyfrowanej, przygotować klucz age dla SOPS albo odszyfrować plik .age — także gdy użytkownik mówi tylko „zaszyfruj to” bez nazwy programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0053
  program: age
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.2.1"
---

# age

Proste, nowoczesne szyfrowanie całych plików. Plik traktowany jest jako nieprzezroczysty ciąg bajtów:
jeden plik wejściowy daje jeden plik `.age`. Klucz publiczny (`age1…`) służy do szyfrowania, prywatny
(`AGE-SECRET-KEY-1…`) do odszyfrowania. Odbiorcą może być też klucz publiczny SSH (`ssh-ed25519`,
`ssh-rsa`), więc plik da się zaszyfrować dla osoby, która ma tylko klucz SSH.

## Kiedy age, a kiedy inny program

| Zadanie | Program |
|---|---|
| zaszyfrować plik, archiwum, zrzut bazy dla jednego lub kilku odbiorców | `age` |
| sekrety w YAML/JSON/ENV w repozytorium, z jawnymi kluczami i czytelnym diffem | `sops` (z kluczem age) |
| podpis cyfrowy, weryfikacja autora, podpisane commity i tagi | `gpg` (age nie podpisuje) |
| baza haseł z wpisami, generowanie haseł | `keepassxc-cli` |
| szyfrowanie ruchu sieciowego | TLS lub SSH, nie age |

age nie podpisuje i nie uwierzytelnia nadawcy: kto zna klucz publiczny odbiorcy, może podrzucić mu
zaszyfrowany plik. Gdy liczy się pochodzenie pliku, dołóż podpis (`gpg --detach-sign`) albo sumę
kontrolną przesłaną innym kanałem.

## Polecenia i opcje

| Polecenie | Znaczenie |
|---|---|
| `age-keygen -o klucz.txt` | nowa para kluczy; plik zawiera klucz prywatny, publiczny trafia na stderr |
| `age-keygen -y klucz.txt` | wylicza klucz publiczny z pliku klucza prywatnego |
| `age -r age1… -o wyj.age plik` | szyfrowanie dla odbiorcy (`-r` można powtarzać) |
| `age -R odbiorcy.txt` | odbiorcy z pliku: jeden klucz w wierszu, `#` to komentarz; działa też z `*.pub` SSH |
| `age -a` | wynik w ASCII (PEM, `-----BEGIN AGE ENCRYPTED FILE-----`) do wklejenia w tekst |
| `age -d -i klucz.txt plik.age` | odszyfrowanie; `-i` można powtarzać, nieużyte klucze są pomijane |
| `age -p` | szyfrowanie hasłem; wymaga terminala |

Wejście domyślnie ze standardowego wejścia, wyjście na standardowe wyjście, więc age wpina się w potok
(`tar … | age -r … > archiwum.tar.gz.age`). Istniejący plik `-o` jest nadpisywany bez pytania.

## Przepisy

### Przepis 1: para kluczy i klucz publiczny z pliku prywatnego

```bash przepis
age-keygen -o klucz.txt 2>/dev/null
chmod 600 klucz.txt
age-keygen -y klucz.txt | grep -c '^age1'
# oczekiwane: 1
```

### Przepis 2: szyfrowanie i odszyfrowanie pliku

```bash przepis
age-keygen -o klucz.txt 2>/dev/null
echo "haslo-bazy=tajne" > dane.txt
age -r "$(age-keygen -y klucz.txt)" -o dane.txt.age dane.txt
age -d -i klucz.txt dane.txt.age
# oczekiwane: haslo-bazy=tajne
```

### Przepis 3: archiwum katalogu dla kilku odbiorców z pliku

```bash przepis
age-keygen -o a.txt 2>/dev/null; age-keygen -o b.txt 2>/dev/null
mkdir -p projekt && echo raport > projekt/raport.txt
{ echo "# zespół"; age-keygen -y a.txt; age-keygen -y b.txt; } > odbiorcy.txt
tar -czf - projekt | age -R odbiorcy.txt > projekt.tar.gz.age
age -d -i b.txt projekt.tar.gz.age | tar -tzf -
# oczekiwane: projekt/raport.txt
```

### Przepis 4: odbiorca z kluczem SSH i format ASCII

```bash przepis
ssh-keygen -q -t ed25519 -N '' -f id_klient
echo "umowa" > umowa.txt
age -R id_klient.pub -a -o umowa.txt.age umowa.txt
head -1 umowa.txt.age
age -d -i id_klient umowa.txt.age
# oczekiwane: -----BEGIN AGE ENCRYPTED FILE-----
# oczekiwane: umowa
```

### Przepis 5: zły klucz kończy się błędem, a nie pustym plikiem

```bash przepis
age-keygen -o dobry.txt 2>/dev/null; age-keygen -o obcy.txt 2>/dev/null
echo x | age -r "$(age-keygen -y dobry.txt)" > x.age
age -d -i obcy.txt x.age 2>&1 || echo "kod=$?"
# oczekiwane: no identity matched any of the recipients
# oczekiwane: kod=1
```

### Przepis 6: szyfrowanie hasłem

```bash przepis-bez-uruchomienia
# powód: age -p czyta hasło wyłącznie z terminala (/dev/tty); w zadaniu bez terminala kończy się błędem
age -p -o dla-klienta.zip.age dla-klienta.zip
```

## Klucze na tym serwerze

- Katalog domowy jest zamknięty do zapisu, a domyślne miejsca narzędzi (`~/.config/sops/age/keys.txt`)
  nie istnieją. Klucz konta trzymaj w `/danaco-nexus/danaco-cache/konta/<konto>/klucze/` z prawami 600,
  a klucz projektu klienta poza repozytorium projektu.
- Nie wypisuj klucza prywatnego na ekran ani do dziennika. Do pokazania tożsamości używaj
  `age-keygen -y`, które wypisuje tylko klucz publiczny.
- Utrata klucza prywatnego oznacza utratę danych. Klucz do kopii długoterminowych przechowuj w dwóch
  miejscach uzgodnionych z właścicielem (np. w bazie `keepassxc-cli`).

## Pułapki

1. **`age -p` w skrypcie.** Hasło jest czytane tylko z terminala; zmiennej `AGE_PASSPHRASE` age nie zna.
   Bez terminala program kończy się błędem `standard input is not a terminal`. W automatyzacji używaj kluczy.
2. **`-o` nadpisuje bez pytania**, a `age-keygen -o` odwrotnie: nie nadpisuje istniejącego pliku klucza.
3. **Brak podpisu.** age zapewnia poufność, nie autentyczność nadawcy.
4. **Klucz SSH z hasłem** jako `-i` wymaga terminala do wpisania hasła klucza.
5. **Zła para kluczy** daje kod 1 i komunikat `no identity matched any of the recipients`; porównaj
   `age-keygen -y klucz.txt` z kluczem, którym szyfrowano.
6. **Odszyfrowanie na dysk** zostawia jawną kopię. Gdy dane mają tylko przejść do innego programu,
   użyj potoku (`age -d -i k.txt plik.age | psql …`).

## Weryfikacja

- `age -d -i klucz.txt plik.age | sha256sum` porównane z `sha256sum` oryginału.
- Kod wyjścia 0 przy odszyfrowaniu oznacza poprawny klucz i nienaruszony plik (format ma uwierzytelnione
  szyfrowanie, zmieniony bajt kończy się błędem).

## Powiązane programy

`sops` (sekrety w plikach konfiguracyjnych, backend age), `gpg` (podpisy), `keepassxc-cli` (przechowanie
kluczy i haseł), `tar` (archiwum przed szyfrowaniem).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `age` · danaco-id-0053 · plik `SKILL.md`
