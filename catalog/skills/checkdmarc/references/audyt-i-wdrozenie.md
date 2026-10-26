---
skill: checkdmarc
danaco-id: danaco-id-0057
program: checkdmarc
plik: references/audyt-i-wdrozenie.md
temat: "Audyt domeny pocztowej klienta, kontrola przed kampanią, uzupełnienie o DKIM i STARTTLS, kolejność wdrażania ochrony"
---

# checkdmarc: audyt domeny i wdrażanie ochrony

## Kiedy czytać ten plik

Czytaj ten plik, gdy zlecenie dotyczy całej domeny pocztowej, a nie jednego pola wyniku: audyt domeny klienta
przed rozpoczęciem współpracy, kontrola przed kampanią e-mail wysyłaną w jego imieniu, diagnoza przypadku
`poczta trafia do spamu` albo plan wdrożenia SPF, DKIM, DMARC, MTA-STS i DNSSEC. Plik opisuje też, czego
`checkdmarc` nie widzi i jakim programem to uzupełnić.

## Spis treści

1. Audyt domeny klienta
2. Kontrola przed kampanią
3. Poczta trafia do spamu
4. Uzupełnienie: DKIM, STARTTLS, certyfikaty
5. Kolejność wdrażania ochrony domeny
6. Raport dla klienta
7. Granice zastosowania

## 1. Audyt domeny klienta

Audyt zaczyna się od jednego wywołania z DNS-over-HTTPS i zapisu wyniku do pliku:

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwej domeny klienta w zmiennej DOMENA i dostępu do sieci
checkdmarc -n https://1.1.1.1/dns-query -f json "$DOMENA" > raport-domeny.json
jq -r '.dnssec' raport-domeny.json
```

Następnie przejdź po sekcjach wyniku w tej kolejności: `spf` (czy rekord istnieje, czy kończy się `-all`,
ile zapytań DNS zużywa), `dmarc` (polityka `p=`, adres `rua`), `mx` (hosty i adresy), `mta_sts` (tryb
polityki), `dnssec` i `bimi`. Każde ustalenie opisz według tabeli ryzyka w
`references/interpretacja-spf-dmarc.md`. Dla wielu domen klienta podaj je jako kolejne argumenty albo jako
plik z listą, a zbiorcze podsumowanie wydrukuje `scripts/raport-domen.sh`.

Audyt domeny Danaco z 1 października 2026 pokazał schemat typowych wyników: SPF z `-all` w obu domenach,
DMARC z `p=none` (monitorowanie bez egzekwowania), MTA-STS w trybie `testing`, DNSSEC tylko w jednej domenie.
Wniosek brzmiał: konfiguracja poprawna technicznie, a następny krok to egzekwowanie polityki.

## 2. Kontrola przed kampanią

Przed wysyłką e-mail w imieniu klienta, na przykład kampanii marketingowej z jego domeny, sprawdź SPF i DMARC.
Źle skonfigurowany SPF albo DMARC sprawia, że wiadomości wysyłane w jego imieniu, nawet przez legalne
narzędzie, mogą trafiać do spamu albo być odrzucane przez serwery odbiorców. Minimalna kontrola:

1. `checkdmarc` na domenie nadawcy: SPF istnieje, nie zawiera `+all`, a narzędzie wysyłkowe jest wymienione w
   `include:` albo adresach `ip4:`.
2. DMARC istnieje i ma adres `rua`, żeby po kampanii dostać raporty.
3. Zapytanie o DKIM wybranego nadawcy (sekcja 4), bo `checkdmarc` DKIM pomija.
4. Czas po zmianie rekordów: odczekaj TTL, zanim uruchomisz wysyłkę.

Jeżeli ustalenia są niskie lub średnie, kampanię można rozpocząć z uwagami dla klienta. Przy ustaleniach
wysokich i krytycznych (brak SPF, `+all`, brak DMARC) najpierw popraw DNS.

## 3. Poczta trafia do spamu

Kolejność diagnozy, gdy klient zgłasza, że jego poczta ląduje w spamie:

1. SPF: czy serwer, z którego idzie poczta, jest uprawniony; czy rekord nie przekracza 10 zapytań DNS.
2. DMARC: czy polityka nie jest zbyt agresywna dla nadawców, którzy nie przechodzą SPF i DKIM.
3. DKIM: czy wiadomości są podpisane i czy selektor w DNS istnieje (sekcja 4).
4. MX i STARTTLS: czy serwery odbierające są osiągalne i szyfrują połączenia.
5. Czynniki poza zakresem programu: reputacja adresu IP, listy RBL, treść wiadomości. `checkdmarc` ich nie
   ocenia, więc nie wyciągaj z niego wniosku, że problem nie istnieje.

## 4. Uzupełnienie: DKIM, STARTTLS, certyfikaty

`checkdmarc` nie zna selektora DKIM. Selektor odczytasz z nagłówka `DKIM-Signature` wysłanej wiadomości (pole
`s=`) i sprawdzisz rekord w DNS: `dig +short TXT SELEKTOR._domainkey.DOMENA`. Niepusty wynik z kluczem
publicznym potwierdza, że rekord istnieje.

Test STARTTLS na serwerze MX jest w `checkdmarc` domyślnie wyłączony (opcja `--check-mx-tls` go włącza,
a `--skip-tls` jest przestarzałe i bez efektu). Połączenie z serwerem sprawdzisz ręcznie:
`openssl s_client -starttls smtp -connect HOST:25` albo `testssl.sh --starttls smtp HOST:25`. Audyt TLS
serwera WWW to zadanie dla `testssl.sh`, nie dla `checkdmarc`.

## 5. Kolejność wdrażania ochrony domeny

1. SPF z `-all`, z wymienionymi wszystkimi nadawcami.
2. DKIM na wszystkich nadawcach.
3. DMARC `p=none` z adresem `rua`, przez 2 do 4 tygodni zbierania raportów.
4. `p=quarantine`, po przeglądzie raportów (parametr `pct` jest oznaczony jako przestarzały w DMARCbis).
5. `p=reject`.
6. MTA-STS w trybie `enforce` (po okresie w `testing`).
7. DNSSEC u rejestratora domeny.

Każdą zmianę DNS przygotuj w `dnscontrol` z podglądem różnicy między stanem obecnym a docelowym. Po każdej
zmianie odczekaj TTL i powtórz `checkdmarc`, żeby potwierdzić nowy stan. Nie przeskakuj kroków: `p=reject`
przed sprawdzeniem raportów `rua` odrzuci legalną pocztę nadawców, o których nie wiedziałeś.

## 6. Raport dla klienta

Raport dla klienta nieznającego terminologii ułatwia opcja `-d`, która dołącza opisy tagów SPF i DMARC do
wyniku JSON. W raporcie podaj: stan (rekord jest, nie ma, jest błędny), ryzyko (według tabeli),
zalecenie i kolejność działań. Brak `p=reject` opisz jako ryzyko podszywania, nie jako awarię. Dołącz
plik wynikowy JSON jako dowód stanu z daty audytu: wyniki zależą od aktualnych rekordów DNS i pamięci
podręcznej resolvera.

## 7. Granice zastosowania

- Konfiguracja DNS poczty tak, ale audyt TLS serwera WWW: `testssl.sh`.
- Konfiguracja tak, ale reputacja nadawcy, listy RBL i historia wysyłki: nie.
- Konfiguracja tak, ale treść wiadomości, phishing i linki: nie, potrzebny osobny klasyfikator treści.
- Kod źródłowy i sekrety w repozytorium: `gitleaks`, `opengrep`, `bandit`.
- Dokumenty Office od klienta: programy z rodziny oletools (`mraptor`, `msodde`, `olevba`, `oleid`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkdmarc` · danaco-id-0057 · plik `references/audyt-i-wdrozenie.md`
