---
skill: checkdmarc
danaco-id: danaco-id-0057
program: checkdmarc
plik: references/opcje-i-skladnia.md
temat: "Opcje checkdmarc 6.0.3: formaty wyjścia, serwery DNS i DNS-over-HTTPS, listy domen, zapis do pliku, pułapki składni"
---

# checkdmarc: opcje i składnia

## Kiedy czytać ten plik

Czytaj ten plik, gdy układasz wywołanie `checkdmarc` poza pojedynczą domeną: gdy sprawdzasz wiele domen
naraz, zapisujesz wynik do pliku, ustawiasz serwer DNS, limity czasu albo format CSV, gdy program zgłasza
błąd argumentów albo ostrzeżenie o przestarzałej opcji, i gdy uruchamiasz go z piaskownicy agenta, w której
zwykłe zapytania DNS nie przechodzą. Wszystkie opcje pochodzą z wersji 6.0.3 zainstalowanej na serwerze
danaco-nexus i zostały potwierdzone próbami na serwerze.

## Składnia ogólna

Wywołanie ma postać `checkdmarc [opcje] domena [domena ...]`. Argument pozycyjny `domena` przyjmuje jedną
lub więcej nazw domen albo jedną ścieżkę do pliku z listą domen (jedna domena w wierszu). Osobnej opcji
`-i` ani `--input` nie ma: plik podaje się dokładnie tak samo jak nazwę domeny. Wersję pokazuje
`checkdmarc --version` i na serwerze jest to `6.0.3`. Program jest pakietem Pythona zainstalowanym
globalnie i dostępnym jako `/danaco-nexus/danaco-programs/bin/checkdmarc`. Do działania wymaga sieci i DNS, nie
potrzebuje modeli ani karty graficznej.

## Tabela opcji

| Opcja | Znaczenie |
|---|---|
| `-f`, `--format json` albo `csv` | format wyjścia; domyślnie `json` |
| `-n`, `--nameserver ADRES [ADRES ...]` | serwery DNS do zapytań: adres IP, adres URL `https://` (DNS-over-HTTPS) albo `tls://ip[:port]` (DNS-over-TLS); domyślnie resolvery systemowe |
| `-t`, `--timeout SEKUNDY` | limit czasu odpowiedzi DNS; domyślnie 2,0 s |
| `--retries N` | liczba ponowień przy błędzie albo przekroczeniu czasu; domyślnie 0 |
| `-p`, `--parked` | oznacza domenę jako zaparkowaną i zmienia zestaw oczekiwanych rekordów |
| `--check-mx-tls` | włącza test STARTTLS i TLS serwerów MX; domyślnie wyłączony |
| `--skip-tls` | opcja przestarzała i bez efektu; patrz sekcja o ostrzeżeniu |
| `-o`, `--output PLIK [PLIK ...]` | zapis wyniku do plików zamiast na ekran; rozszerzenie `.json` albo `.csv` wskazuje format |
| `-w`, `--wait SEKUNDY` | przerwa między kolejnymi domenami; domyślnie 0 |
| `-d`, `--descriptions` | dołącza do wyniku JSON opisy tagów SPF i DMARC |

## Formaty wyjścia

Domyślny wynik JSON dla jednej domeny to pojedynczy obiekt z sekcjami `domain`, `base_domain`, `dnssec`,
`soa`, `ns`, `mx`, a dalej `spf`, `dmarc`, `bimi` i `mta_sts`. W próbie dla `google.com` pole `dnssec`
miało wartość `false`, a sekcja `mx` zawierała hosty z adresami IPv4 i IPv6. Dla wielu domen wynik jest
listą obiektów, w których kolejność może różnić się od kolejności argumentów (w próbie dla `google.com` i
`example.com` pierwszy był `example.com`). Skrypt, który przetwarza wynik, musi więc obsługiwać oba
kształty: obiekt dla jednej domeny i listę dla kilku. Dopasowanie do domeny rób po polu `domain`, a nie po
pozycji.

Wynik CSV jest płaski: nagłówek `domain,base_domain,dnssec,spf_valid,dmarc_valid,dmarc_adkim,...` i jeden
wiersz na domenę, na przykład dla `google.com`: `google.com,google.com,False,True,True,r,r,0,reject,mailto:...`.
CSV nadaje się do wczytania arkuszem kalkulacyjnym albo narzędziem `qsv` i `sqlite-utils` bez dodatkowego
przetwarzania.

Opcja `-d` dołącza do JSON opisy tagów, co ułatwia raport dla klienta, który nie zna terminologii SPF i
DMARC.

## DNS-over-HTTPS w piaskownicy agenta

Domyślnie `checkdmarc` wysyła surowe zapytania DNS na port 53. Pośrednik HTTP i HTTPS na portach 80 i 443,
przez który wychodzi sieć produkcyjnej piaskownicy agenta, tych zapytań nie przepuszcza. Rozwiązaniem jest
serwer DNS podany jako adres URL DNS-over-HTTPS, który idzie zwykłym połączeniem HTTPS na porcie 443:

```bash
checkdmarc -n https://1.1.1.1/dns-query -f json google.com
```

Próba potwierdziła, że wynik jest identyczny z wynikiem na zwykłym DNS. Konto administratora, na którym
powstawały próby, ma pełny dostęp do sieci, więc zwykłe zapytanie też tam działało, ale w skryptach
agenta produkcyjnego zawsze używaj formy z `-n https://...`. Opcja `-n` przyjmuje też adres w postaci
`tls://ip[:port]` dla DNS-over-TLS oraz zwykły adres IP serwera nazw.

## Lista domen i wiele domen

Kilka domen podaje się jako kolejne argumenty pozycyjne, bez żadnej dodatkowej opcji:

```bash
checkdmarc -n https://1.1.1.1/dns-query -f json google.com example.com
```

Wynik to lista dwóch obiektów. Tak samo działa pojedyncza ścieżka do pliku tekstowego z listą domen
podana zamiast nazwy domeny. Przy dłuższych listach ustaw `-w SEKUNDY`, żeby rozłożyć zapytania w czasie, i
`--retries`, jeśli resolver gubi odpowiedzi. Czas pracy jest krótki: sprawdzenie dwóch domen zajęło około
10 s przy zapytaniach wprost, a pojedyncza domena mieści się zwykle w niecałych 2 s.

## Zapis do pliku i pułapka składni

Opcja `-o` (`--output`) przyjmuje jedną lub więcej wartości. W połączeniu z również wieloargumentowym
argumentem `domena` parser nie potrafi rozdzielić, gdzie kończy się lista plików, a zaczyna lista domen.
Skutek jest taki:

```bash przepis-bez-uruchomienia
# powód: ilustracja błędnej składni, która kończy się komunikatem o brakującym argumencie domena
checkdmarc -n https://1.1.1.1/dns-query -o raport.json google.com
```

Program odpowiada `checkdmarc: error: the following arguments are required: domain`, niezależnie od tego, czy
`-o` stoi przed nazwą domeny, czy po niej. Poprawna składnia używa znaku równości, który jednoznacznie
wiąże wartość z opcją:

```bash
checkdmarc -n https://1.1.1.1/dns-query --output=raport.json google.com
```

Próba utworzyła plik `raport.json` o rozmiarze 4950 B z kodem wyjścia 0. Zasada ogólna: przy każdej opcji
z wieloma wartościami (w pomocy widoczna jako `[WARTOŚĆ ...]`), użytej razem z wieloargumentowym
argumentem pozycyjnym na końcu wiersza, stosuj formę `--opcja=wartość`. To dotyczy także `-n`, więc przy
niejednoznacznym wywołaniu zapisuj `--nameserver=https://1.1.1.1/dns-query`.

## Ostrzeżenie o opcji --skip-tls

Wywołanie z `--skip-tls` wypisuje przed wynikiem ostrzeżenie:
`WARNING: --skip-tls is deprecated and has no effect; TLS testing is off unless --check-mx-tls is given`.
Opcja jest nadal akceptowana i nie powoduje błędu, ale niczego nie zmienia: test TLS i STARTTLS serwerów MX
jest w tej wersji domyślnie wyłączony. Włącza się go przeciwną opcją `--check-mx-tls`. Wcześniejsza
dokumentacja sugerowała dodawanie `--skip-tls`, żeby pominąć test; w wersji 6.0.3 nic dodawać nie trzeba.
Przykład wywołania we wpisie rejestru zawiera `--skip-tls`; traktuj tę opcję jako zbędny dodatek.

Test STARTTLS wbudowany w `checkdmarc` włączony opcją `--check-mx-tls` wydłuża pracę, bo łączy się z
każdym serwerem MX. Gdy potrzebny jest szczegółowy audyt szyfrowania poczty, użyj dedykowanych narzędzi
opisanych w `references/audyt-i-wdrozenie.md`.

## Domeny zaparkowane

Opcja `-p` (`--parked`) zmienia zestaw oczekiwanych rekordów: domena zaparkowana, która nie wysyła poczty,
powinna mieć politykę SPF odrzucającą wszystko, a nie politykę wskazującą nadawców. Używaj jej tylko dla
domen, o których wiesz, że nie wysyłają poczty. Dla domeny produkcyjnej z włączonym `-p` otrzymasz
ustalenia niezgodne z jej rzeczywistym przeznaczeniem.

## Czego program nie sprawdza

- Nie sprawdza DKIM: nie zna selektora. Selektor odczytasz z nagłówka `DKIM-Signature` wysłanej wiadomości
  (pole `s=`) i sprawdzisz poleceniem `dig`.
- Nie ocenia reputacji adresów IP ani domeny nadawcy (listy RBL) i nie bada historii wysyłki.
- Nie analizuje treści wiadomości e-mail (phishing w tekście, linki).
- Domyślnie nie testuje STARTTLS serwerów MX (włącza to `--check-mx-tls`).
- Wyniki zależą od pamięci podręcznej resolvera: po świeżej zmianie rekordu odczekaj TTL, zanim uznasz
  wynik za aktualny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkdmarc` · danaco-id-0057 · plik `references/opcje-i-skladnia.md`
