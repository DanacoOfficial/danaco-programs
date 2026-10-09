# Przykład 01: zestaw testów kontraktu REST API (logowanie, CRUD, lista, pliki)

**Zadanie.** API klientów (`serwer.py`, sama biblioteka standardowa Pythona): logowanie tokenem,
CRUD `/api/klienci` z walidacją (422 `application/problem+json`), ETag/304, stronicowanie, przesyłanie
załącznika, przekierowanie. Napisać testy kontraktu jako bramkę i sprawdzić, że łapią usterki.

**Pliki.** `testy/01-logowanie.hurl` (4 wpisy), `02-klienci-crud.hurl` (8), `03-kontrakt-listy.hurl` (5),
`04-zalacznik-i-przekierowanie.hurl` (5), `srodowisko-lokalne.env` (baza, login, suma SHA-256 pliku),
`dane/faktura.txt` (35 B). Hasło tylko jako sekret (`--secret`/`--secrets-file`), token z `redact`.

**Polecenia (sprawdzone 01.10.2026, hurl 8.0.1).**
```bash
H=/danaco-nexus/danaco-programs/katalog/skille/hurl; E=$H/examples/01-api-klienci
cd $TMPDIR && printf 'haslo=Tajne-Haslo-1\n' > sekrety.env && chmod 600 sekrety.env
$H/scripts/bramka-api.sh $E/testy --env $E/srodowisko-lokalne.env --sekrety sekrety.env \
  --root $E/dane --serwer "python3 $E/serwer.py 19010" --zdrowie http://127.0.0.1:19010/zdrowie
# to samo z dwiema usterkami w serwerze:
$H/scripts/bramka-api.sh $E/testy --env $E/srodowisko-lokalne.env --sekrety sekrety.env \
  --root $E/dane --serwer "env BLAD_ROZMIAR=1 BLAD_UPLOAD=1 python3 $E/serwer.py 19010" \
  --zdrowie http://127.0.0.1:19010/zdrowie
```

**Wynik – serwer poprawny (kod 0, 0,24 s z uruchomieniem serwera):**
```
BRAMKA API: pliki=4 zielone=4 czerwone=0 żądania=22 kod_hurl=0
```
**Wynik – z usterkami (kod 4):**
```
BRAMKA API: pliki=4 zielone=2 czerwone=2 żądania=19 kod_hurl=4
  [Assert failure] 04-zalacznik-i-przekierowanie.hurl:16  jsonpath "$.bajty" == 35
      otrzymano integer <34> | oczekiwano integer <35>
  [Assert failure] 04-zalacznik-i-przekierowanie.hurl:17  jsonpath "$.sha256" == "{{sha_faktury}}"
      otrzymano string <a6658b88…> | oczekiwano string <3816d5dc…>
  [Assert failure] 03-kontrakt-listy.hurl:33  jsonpath "$.rozmiar" == 2
      otrzymano integer <10> | oczekiwano integer <2>
  [Assert failure] 03-kontrakt-listy.hurl:34  jsonpath "$.dane" count <= 2
      otrzymano integer <4> | oczekiwano less or equal than integer <2>
```
Usterka przesyłania (serwer obcinał końcowy `\n` pliku) wyszła **przypadkiem przy pierwszej wersji
serwera** – test `sha256` złapał ją zanim ktokolwiek zauważył; teraz jest odtwarzalna flagą `BLAD_UPLOAD=1`.

**Bezpieczeństwo raportów.** `grep -r Tajne-Haslo-1 wyniki/` → 0 trafień (log, JUnit, HTML, JSON);
w komunikatach błędu `Authorization: Bearer ***`.

**Na co zwrócić uwagę.** Pliki idą równolegle (`--jobs 4`), więc każdy loguje się sam, tworzy własne
dane i asertuje relacje (`count <= 2`, `razem >= 3`), nie globalne liczby. `[Captures]` przed
`[Asserts]` (kanon `hurlfmt`). `jsonpath "$.errors.*" count == 3` – `count` nie działa na obiekcie.
