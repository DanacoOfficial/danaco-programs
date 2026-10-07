---
name: checkdmarc
description: "checkdmarc: kontrola konfiguracji poczty domeny w DNS (wersja 6.0.3): SPF, DMARC, MX, STARTTLS, DNSSEC, MTA-STS i BIMI, wynik JSON albo CSV, wiele domen naraz, DNS-over-HTTPS. OBOWIĄZKOWO użyj, gdy trzeba sprawdzić, czy SPF i DMARC domeny są poprawne, dlaczego poczta trafia do spamu, przeprowadzić audyt domeny pocztowej klienta albo skontrolować domenę przed kampanią e-mail. Nie sprawdza DKIM, reputacji adresu IP ani treści wiadomości; audyt TLS serwera WWW to testssl.sh, makra w dokumentach Office to mraptor i olevba."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program checkdmarc: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0057
  program: checkdmarc
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "6.0.3"
---

# checkdmarc

## Do czego służy

`checkdmarc` waliduje i parsuje rekordy DNS związane z bezpieczeństwem poczty domeny: SPF (kto może wysyłać
pocztę w imieniu domeny), DMARC (polityka postępowania z pocztą niepowodzącą weryfikacji), MX (serwery
odbierające pocztę), MTA-STS, DNSSEC (podpisana strefa DNS) i BIMI (logo marki w skrzynce odbiorcy).
Opcjonalnie sprawdza STARTTLS serwerów MX. Jedno polecenie zwraca jeden wynik JSON albo CSV, więc program
szybko odpowiada na pytanie, czy domena jest poprawnie skonfigurowana pod kątem antyspoofingu. To częsta
kontrola przy audycie klienta i przed kampanią e-mail wysyłaną w jego imieniu.

Program sprawdza wyłącznie konfigurację w DNS. Nie widzi historii wysyłki, reputacji adresu IP, DKIM ani
treści wiadomości.

## Kiedy użyć, a kiedy innego programu

Użyj `checkdmarc`, gdy:

- trzeba sprawdzić, czy SPF i DMARC domeny są poprawne,
- poczta klienta trafia do spamu i trzeba wykluczyć błędy konfiguracji DNS,
- trzeba przeprowadzić audyt domeny pocztowej klienta albo kilku domen naraz,
- trzeba skontrolować domenę przed kampanią e-mail w imieniu klienta.

Wybierz inny program, gdy:

- chodzi o audyt TLS serwera WWW: `testssl.sh`,
- trzeba odczytać pojedynczy rekord DNS, na przykład klucz DKIM: `dig`,
- trzeba sprawdzić dokument Office pod kątem makr: `mraptor`, `olevba`, `oleid`,
- trzeba sprawdzić łącza DDE w dokumencie: `msodde`,
- chodzi o sekrety i podatności w kodzie: `gitleaks`, `opengrep`, `bandit`.

## Instalacja i ścieżki na serwerze

- Polecenie: `checkdmarc` w `/danaco/programy/bin/checkdmarc` (pakiet Pythona zainstalowany globalnie, jest w PATH).
- Wersja: `checkdmarc --version` zwraca `6.0.3`.
- Program wymaga DNS i sieci. Nie potrzebuje modeli ani karty graficznej.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco/programy` jest tylko
  do odczytu.
- Dostępność na innych serwerach: serwer MCP `danaco-programy`, narzędzie `uruchom`.

## Zasady uruchamiania

1. **Zawsze DNS-over-HTTPS.** Surowe zapytania DNS (port 53) nie przechodzą przez pośrednik HTTP i HTTPS
   piaskownicy produkcyjnej agenta. Podawaj `-n https://1.1.1.1/dns-query`, nawet jeśli na koncie z
   pełnym dostępem do sieci zwykłe zapytanie też działa.
2. **Opcje wielowartościowe z `=`.** Opcja `-o` (`--output`) przyjmuje wiele wartości i razem z argumentem
   `domena` daje błąd `the following arguments are required: domain`. Pisz `--output=plik.json`.
3. **Obie postaci wyniku.** Jedna domena daje obiekt JSON, kilka domen daje listę. Skrypty przetwarzające
   wynik muszą obsłużyć oba kształty.
4. **Po zmianie DNS czekaj na TTL.** Wynik zależy od pamięci podręcznej resolvera.
5. **`--skip-tls` jest przestarzałe.** Nie dodawaj go; test TLS jest domyślnie wyłączony, a włącza go
   `--check-mx-tls`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-n ADRES` | serwer DNS: IP, `https://...` (DoH) albo `tls://ip[:port]` (DoT) |
| `-f json` albo `csv` | format wyjścia; domyślnie `json` |
| `--output=PLIK` | zapis wyniku do pliku |
| `-d` | opisy tagów SPF i DMARC w JSON, przydatne w raporcie dla klienta |
| `-t SEKUNDY`, `--retries N` | limit czasu DNS (2,0 s) i liczba ponowień (0) |
| `-w SEKUNDY` | przerwa między domenami |
| `--check-mx-tls` | włącza test STARTTLS i TLS serwerów MX |
| `-p` | oznacza domenę jako zaparkowaną (zmienia oczekiwane rekordy) |

Pełny opis opcji, formatów wyjścia i pułapek składni: `references/opcje-i-skladnia.md`.

## Przepisy sprawdzalne

Przepisy uruchamiane wymagają dostępu do sieci i używają DNS-over-HTTPS. Wyniki dotyczą stabilnych
rekordów domen `google.com` i `example.com`.

Wersja programu:

```bash przepis
checkdmarc --version
# oczekiwane: 6.0.3
```

Pełna kontrola domeny, nazwa domeny z wyniku JSON:

```bash przepis
checkdmarc -n https://1.1.1.1/dns-query -f json google.com | jq -r '.domain'
# oczekiwane: google.com
```

Format CSV, nagłówek płaskiego wyniku:

```bash przepis
checkdmarc -n https://1.1.1.1/dns-query -f csv google.com | sed -n 1p
# oczekiwane: domain,base_domain,dnssec
```

Przestarzała opcja `--skip-tls` wypisuje ostrzeżenie i nie zmienia wyniku:

```bash przepis
checkdmarc -n https://1.1.1.1/dns-query --skip-tls google.com 2>&1 | grep -m1 "is deprecated"
# oczekiwane: --skip-tls is deprecated
```

Zapis wyniku do pliku składnią z `=`:

```bash przepis
checkdmarc -n https://1.1.1.1/dns-query --output=raport.json google.com
test -s raport.json && echo raport-zapisany
# oczekiwane: raport-zapisany
```

Dwie domeny jako kolejne argumenty dają listę dwóch obiektów:

```bash przepis
checkdmarc -n https://1.1.1.1/dns-query -f json google.com example.com | jq 'length'
# oczekiwane: 2
```

Lista domen z pliku zamiast nazw (jedna domena w wierszu):

```bash przepis
printf 'google.com\nexample.com\n' > domeny.txt
checkdmarc -n https://1.1.1.1/dns-query -f json domeny.txt | jq 'length'
# oczekiwane: 2
```

Podsumowanie jednym wierszem na domenę skryptem z paczki:

```bash przepis
bash "$SKILL_DIR/scripts/raport-domen.sh" google.com
# oczekiwane: google.com SPF:true
```

Kontrola domen Danaco (stan zmienia się wraz z rekordami DNS):

```bash przepis-bez-uruchomienia
# powód: wynik zależy od aktualnych rekordów DNS domen Danaco, więc nie ma stałej oczekiwanej wartości
bash "$SKILL_DIR/scripts/raport-domen.sh" danacogroup.com.pl danaco-nexus.pl
```

Kontrola domeny klienta przed kampanią:

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwej domeny klienta w zmiennej DOMENA
checkdmarc -n https://1.1.1.1/dns-query -f json -d "$DOMENA" > raport-domeny.json
jq -r '.dnssec' raport-domeny.json
```

Sprawdzenie klucza DKIM nadawcy (selektor z nagłówka `DKIM-Signature`):

```bash przepis-bez-uruchomienia
# powód: wymaga selektora DKIM i domeny z prawdziwej wiadomości w zmiennych SELEKTOR i DOMENA
dig +short TXT "$SELEKTOR._domainkey.$DOMENA"
```

## Jak czytać wynik

Wynik JSON ma sekcje `domain`, `base_domain`, `dnssec`, `soa`, `ns`, `mx`, `spf`, `dmarc`, `bimi` i
`mta_sts`. Najważniejsze pytania audytu:

- SPF: czy rekord istnieje, czy kończy się `-all`, ile zapytań DNS zużywa (limit 10),
- DMARC: czy rekord istnieje, jaka jest polityka `p=` (`none`, `quarantine`, `reject`), czy jest adres `rua`,
- MTA-STS: tryb polityki (`testing` albo `enforce`) w `.mta_sts.policy.mode`,
- DNSSEC: pole logiczne `dnssec`.

Brak DMARC `p=reject` nie jest błędem technicznym, ale ryzykiem podszywania; opisz to klientowi jako
ryzyko. Tabela ustaleń z poziomem ryzyka i zaleceniami oraz przykład domen Danaco:
`references/interpretacja-spf-dmarc.md`.

## Najczęstsze pułapki

- **Zapytania DNS bez DoH w piaskownicy** nie przechodzą. Używaj `-n https://1.1.1.1/dns-query`.
- **`-o plik domena`** kończy się błędem o brakującym argumencie `domain`. Użyj `--output=plik`.
- **Obiekt albo lista.** Jedna domena daje obiekt, kilka daje listę o kolejności niezależnej od argumentów.
- **`--skip-tls` nic nie robi.** TLS włącza dopiero `--check-mx-tls`.
- **Pamięć podręczna resolvera.** Po zmianie rekordu odczekaj TTL.
- **Brak DKIM w wyniku.** Program nie zna selektora; sprawdź go przez `dig`.
- **`valid: false` to nie wszystko.** MTA-STS czytaj po `.mta_sts.policy.mode`.
- **Ostrzeżenia z cudzych `include`** (na przykład `ptr mechanism should not be used`) są informacyjne.

## Weryfikacja wyniku

1. Sprawdź, że wynik zawiera sekcje `spf` i `dmarc`. Pusta lub brakująca sekcja `dmarc` oznacza brak rekordu
   DMARC, co samo w sobie jest ustaleniem audytu.
2. Sprawdź pole `dnssec` i liczbę domen w wyniku (`jq length` dla listy).
3. Dopasowuj domeny po polu `domain`, nie po pozycji w liście.
4. Dla ważnych ustaleń powtórz `dig +short TXT domena` i `dig +short TXT _dmarc.domena`, żeby potwierdzić rekord.
5. Zachowaj plik JSON jako dowód stanu z daty audytu.

## Łączenie z innymi programami

`checkdmarc` daje stan konfiguracji, a `dig` pozwala sprawdzić pojedyncze rekordy i klucz DKIM. Szyfrowanie
poczty między serwerami sprawdza `openssl s_client -starttls smtp` albo `testssl.sh --starttls smtp`. Zmiany DNS
przygotuj w `dnscontrol` z podglądem różnicy. Dla wielu domen użyj `scripts/raport-domen.sh` i `jq`.
Szczegóły audytu i kolejności wdrażania ochrony: `references/audyt-i-wdrozenie.md`.

## Pliki paczki

- `references/opcje-i-skladnia.md`: sięgnij po nią, gdy układasz wywołanie z wieloma domenami, zapisem do
  pliku, formatem CSV albo własnym serwerem DNS, i gdy program zgłasza błąd argumentów.
- `references/interpretacja-spf-dmarc.md`: sięgnij po nią, gdy masz wynik i musisz ocenić ryzyko, odczytać
  pola JSON albo wskazać zalecenie dla klienta.
- `references/audyt-i-wdrozenie.md`: sięgnij po nią przy audycie domeny klienta, kontroli przed kampanią,
  diagnozie spamu i planie wdrożenia SPF, DKIM, DMARC, MTA-STS i DNSSEC.
- `scripts/raport-domen.sh`: uruchom go, żeby dostać jeden wiersz podsumowania na domenę i listę
  ostrzeżeń, dla jednej domeny albo wielu.

## Licencja programu

`checkdmarc` jest wydany na licencji MIT; użycie komercyjne jest dozwolone bez ograniczeń. Licencja `jq` i `dig`
jest odrębna i nie dotyczy tego skilla.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `checkdmarc` · danaco-id-0057 · plik `SKILL.md`
