---
skill: curl
danaco-id: danaco-id-0261
program: curl
plik: references/siec-i-bezpieczenstwo.md
temat: "Sieć curl na serwerze Danaco: pośrednik w run_program, porty, adresy niepubliczne, zapis plików, poświadczenia, TLS"
---

# Sieć i bezpieczeństwo curl na serwerze Danaco

## Kiedy czytać ten plik

Czytaj go, gdy `curl` w `run_program` nie łączy się z adresem, gdy trzeba ustalić, co przechodzi przez pośrednika sieci
Danaco, gdzie zapisywać pobrane pliki, jak przekazywać token bez ujawniania go w liście procesów albo gdy ktoś
proponuje `-k` jako szybkie obejście błędu certyfikatu. Wnioski pochodzą z testów na serwerze z 1 października 2026.

## Spis treści

1. Pośrednik sieci w run_program
2. Co przechodzi, a co jest odrzucane
3. Zapis plików i katalog roboczy
4. Poświadczenia
5. Weryfikacja TLS
6. Ciasteczka
7. Typowe błędy sieciowe

## 1. Pośrednik sieci w run_program

`run_program` uruchamia programy bez bezpośredniej sieci (piaskownica bez dzielenia sieci). Cały ruch HTTP(S) idzie
przez pośrednika na `127.0.0.1:3128`, wystawionego przez zmienne środowiskowe `HTTP_PROXY`, `HTTPS_PROXY`,
`http_proxy` i `https_proxy`. Zmienne ustawia `run_program` automatycznie, więc agent nie podaje ich ręcznie w
`argumenty`. `curl` honoruje je natywnie, bez flagi `--proxy`.

Pośrednik akceptuje `CONNECT` (HTTPS) i zwykłe żądania `http://`. Dwa testy:

1. Z pośrednikiem (`HTTPS_PROXY=http://127.0.0.1:PORT`, pośrednik testowy imitujący mechanizm Danaco):
   `curl -sS https://example.com` zwróciło kod 200 w 0,14 s, bez żadnej dodatkowej flagi.
2. Bez pośrednika i bez sieci (piaskownica `bwrap --unshare-all`): `curl -sS https://example.com` zwróciło
   `curl: (6) Could not resolve host: example.com`. Poza pośrednikiem DNS w ogóle nie działa, więc to jedyna droga do
   internetu.

## 2. Co przechodzi, a co jest odrzucane

| Cel | Wynik |
|---|---|
| publiczny adres, port 80 lub 443 | działa |
| usługi serwera (baza, Qdrant, Valkey, API Danaco), localhost, sieci prywatne | odmowa 403 |
| porty niestandardowe, SSH (port 22) | zablokowane |
| metadane chmury | odmowa |

Odmowa dla adresów niepublicznych to zamierzona granica piaskownicy, a nie błąd do naprawienia zmianą adresu na
`127.0.0.1` albo nazwę wewnętrzną. Do zewnętrznych API po HTTPS `curl` jest właściwy; do zdalnego shella i `rsync`
przez SSH nie (skille `ssh` i `rsync`). Poza `run_program`, na serwerze z sieci lokalnej, można odpytywać serwer
testowy na `127.0.0.1` ze zmienną `NO_PROXY=127.0.0.1` (skrypt `scripts/serwer-testowy.sh` ustawia ją sam).

## 3. Zapis plików i katalog roboczy

- Pobrane pliki i zrzuty odpowiedzi zapisuj w `$TMPDIR` (`-o "$TMPDIR/…"`) albo kieruj do potoku (`| jq`); nigdy do
  katalogu domowego (prawa 0750).
- Opcja `-O` zapisuje plik pod nazwą z URL w bieżącym katalogu, więc uruchamiaj ją z `$TMPDIR` lub katalogu projektu,
  nie z `~` ani `/danaco-nexus/danaco-programs`.
- Po pobraniu sprawdź plik: `file`, rozmiar niezerowy, `magick identify` lub `mediainfo` zależnie od typu. Dotyczy to
  zwłaszcza adresów od użytkownika, a nie z zaufanego źródła.

## 4. Poświadczenia

- Nie umieszczaj tokenu ani hasła w URL: trafia do historii i logów.
- Podawaj przez nagłówek ze zmiennej środowiska: `-H "Authorization: Bearer $TOKEN"`. Argumenty polecenia są jednak
  widoczne w liście procesów, więc w skryptach czytaj nagłówek z pliku z prawami 0600: `-H @naglowki.txt`.
- Alternatywą jest `-u` (hasło też widać w `ps`), a najlepiej `--netrc`.
- Nie wypisuj tokenów na ekran ani do logów.

## 5. Weryfikacja TLS

Opcja `-k` (`--insecure`) wyłącza weryfikację certyfikatu: żądanie przechodzi nawet przy nieważnym lub fałszywym
certyfikacie, co otwiera drogę atakowi pośrednika (MITM). Używaj jej wyłącznie do świadomej diagnostyki własnej
infrastruktury testowej ze znanym certyfikatem samopodpisanym, nigdy jako obejścia błędu `curl: (60) SSL certificate
problem` na zasobie, którego tożsamości nie możesz zweryfikować. Właściwa naprawa to poprawny certyfikat albo
zaufany urząd certyfikacji.

## 6. Ciasteczka

`curl` jest bezstanowy: nie ma pamięci podręcznej, a każde żądanie idzie do sieci. Sesję utrzymasz plikiem ciasteczek:
`-c cookies.txt` zapisuje je po odpowiedzi, a `-b cookies.txt` odsyła w kolejnym żądaniu. Plik trzymaj w `$TMPDIR`.

## 7. Typowe błędy sieciowe

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `curl: (6) Could not resolve host` | brak pośrednika w sesji bez sieci | uruchom przez `run_program` albo ustaw zmienne pośrednika |
| odmowa 403 od pośrednika | adres niepubliczny | zamierzona granica; użyj adresu publicznego |
| połączenie odrzucone na porcie innym niż 80 i 443 | pośrednik przepuszcza tylko te porty | użyj HTTPS na porcie 443 |
| `curl: (28) Operation timed out` | brak `--max-time` lub za mały limit | ustaw `--max-time` mniejszy niż limit zadania |
| `curl: (60) SSL certificate problem` | zły lub samopodpisany certyfikat | napraw certyfikat; `-k` tylko do testu lokalnego |

Zawsze ustawiaj `--max-time` i `--connect-timeout` mniejsze niż limit czasu zadania w `run_program`. Bez nich
zawieszone żądanie zjada cały budżet, a komunikat błędu pochodzi z narzędzia, a nie z `curl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `curl` · danaco-id-0261 · plik `references/siec-i-bezpieczenstwo.md`
