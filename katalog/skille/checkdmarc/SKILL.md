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

- Polecenie: `checkdmarc` w `/danaco-nexus/danaco-programs/bin/checkdmarc` (pakiet Pythona zainstalowany globalnie, jest w PATH).
- Wersja: `checkdmarc --version` zwraca `6.0.3`.
- Program wymaga DNS i sieci. Nie potrzebuje modeli ani karty graficznej.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco-nexus/danaco-programs` jest tylko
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

## Słownik pojęć

- **SPF:** rekord TXT w DNS domeny, który wymienia serwery uprawnione do wysyłania poczty w jej
  imieniu. Kończy się kwalifikatorem, np. `-all` (odrzuć resztę). Ocena SPF dopuszcza najwyżej 10
  zapytań DNS na jedną weryfikację.
- **DKIM:** podpis kryptograficzny wiadomości; klucz publiczny leży w DNS pod nazwą
  `selektor._domainkey.domena`. `checkdmarc` go nie sprawdza, bo nie zna selektora.
- **DMARC:** rekord TXT pod nazwą `_dmarc.domena`, który mówi, co zrobić z pocztą niezgodną z SPF i
  DKIM, i dokąd wysyłać raporty. Polityka `p=` przyjmuje `none`, `quarantine` albo `reject`.
- **`rua`:** adres, na który odbiorcy wysyłają zbiorcze raporty DMARC.
- **MX:** rekordy serwerów przyjmujących pocztę dla domeny.
- **STARTTLS:** rozszerzenie SMTP, które szyfruje połączenie między serwerami. Test włącza
  `--check-mx-tls`.
- **MTA-STS:** polityka wymuszająca szyfrowanie między serwerami pocztowymi; tryb `testing` tylko
  raportuje, tryb `enforce` wymusza.
- **DNSSEC:** podpisanie strefy DNS, które chroni przed podmianą odpowiedzi.
- **BIMI:** rekord pozwalający pokazać logo marki w skrzynce odbiorcy.
- **DoH:** zapytania DNS przez HTTPS. Na tym serwerze podawaj je przez `-n https://1.1.1.1/dns-query`.
- **Domena zaparkowana:** domena, która nie wysyła poczty; opcja `-p` zmienia oczekiwane rekordy.

## Jak zbudowany jest wynik

Wynik JSON jednej domeny to obiekt z polami, które opisują kolejne warstwy ochrony:

| Pole | Co opisuje | Co sprawdzić |
|---|---|---|
| `domain` | badana domena | zgodność z zadaniem |
| `base_domain` | domena bazowa | czy badana nazwa to subdomena |
| `dnssec` | stan DNSSEC (prawda lub fałsz) | czy strefa jest podpisana |
| `soa` | rekord początku autorytetu | dostępność strefy |
| `ns` | serwery nazw | liczba i rozproszenie |
| `mx` | serwery pocztowe | czy istnieją, czy mają STARTTLS po `--check-mx-tls` |
| `spf` | rekord SPF z oceną | obecność, `-all`, liczba zapytań DNS, ostrzeżenia |
| `dmarc` | rekord DMARC z oceną | obecność, polityka `p=`, adres `rua` |
| `bimi` | rekord BIMI | obecność, jeśli marka go potrzebuje |
| `mta_sts` | polityka MTA-STS | `.mta_sts.policy.mode` |

Dla wielu domen wynik jest listą takich obiektów. Kolejność w liście nie zawsze odpowiada
kolejności argumentów, więc dopasowuj po polu `domain`.

## Macierz ustaleń

Tablica pomaga zamienić wynik na zalecenia. Poziom ryzyka jest oceną pomocniczą audytora, nie
wartością zwracaną przez program.

| Ustalenie | Ryzyko | Zalecenie |
|---|---|---|
| brak rekordu SPF | wysokie | opublikować SPF z listą nadawców i `-all` |
| SPF z `+all` albo `?all` | wysokie | zastąpić `-all` lub `~all` po ustaleniu nadawców |
| SPF przekracza 10 zapytań DNS | średnie | uprościć `include`, usunąć nieużywane |
| brak rekordu DMARC | wysokie | opublikować DMARC najpierw z `p=none` i adresem `rua` |
| DMARC `p=none` | średnie | po analizie raportów podnieść do `quarantine`, potem `reject` |
| DMARC bez `rua` | niskie | dodać adres raportów, żeby widzieć nadawców |
| brak DNSSEC | niskie do średniego | rozważyć podpisanie strefy u operatora DNS |
| MTA-STS w trybie `testing` | niskie | po okresie próbnym przejść na `enforce` |
| brak STARTTLS na MX | średnie | włączyć szyfrowanie na serwerze pocztowym |
| brak BIMI | informacyjne | opcjonalne, zależy od polityki marki |

Brak `p=reject` nie jest błędem technicznym, ale zostawia domenę otwartą na podszywanie się. Opisz
to klientowi jako ryzyko, a nie jako usterkę.

## Scenariusze zleceń

### A. Audyt jednej domeny klienta

1. Uruchom `checkdmarc -n https://1.1.1.1/dns-query -f json -d domena > raport-domeny.json`.
2. Z `jq` wyciągnij pola z tabeli wyżej i porównaj z macierzą ustaleń.
3. Dla ważnych ustaleń potwierdź rekord poleceniem `dig +short TXT domena` oraz
   `dig +short TXT _dmarc.domena`.
4. Jeśli klient wysyła pocztę przez zewnętrzny system, poproś o selektor DKIM i sprawdź go `dig`em.
5. Zapisz plik JSON w katalogu projektu jako dowód stanu z daty audytu.

### B. Kontrola przed kampanią e-mail

1. Sprawdź domenę nadawczą klienta (SPF, DMARC, MX, DNSSEC).
2. Upewnij się, że system wysyłkowy jest ujęty w SPF i że ma podpis DKIM.
3. Zgłoś klientowi, jeśli DMARC jest `p=none` lub go brak: poczta kampanii łatwiej trafi do spamu.
4. Ocenę kończysz zaleceniem „można wysyłać”, „wysyłać po poprawkach” albo „nie wysyłać”.

### C. Poczta klienta trafia do spamu

1. Wykonaj kontrolę z scenariusza A i wyklucz błędy konfiguracji DNS.
2. Jeśli DNS jest poprawny, przyczyna leży poza zakresem tego programu: reputacja adresu IP,
   treść wiadomości albo klucz DKIM. Zaznacz to w raporcie.
3. Nie sugeruj przyczyn, których `checkdmarc` nie bada.

### D. Przegląd wielu domen

1. Zapisz domeny w pliku, jedna w wierszu, i przekaż plik jako argument.
2. Użyj `scripts/raport-domen.sh`, żeby dostać wiersz podsumowania na domenę.
3. Wynik traktuj jako listę obiektów i dopasowuj po polu `domain`.
4. Domeny z ustaleniami wysokiego ryzyka wyciągnij do osobnego zestawienia.

### E. Plan wdrożenia ochrony od zera

Kolejność ma znaczenie, bo każdy krok opiera się na poprzednim:

1. SPF z listą rzeczywistych nadawców i `~all`, potem `-all` po weryfikacji.
2. DKIM w systemach wysyłkowych.
3. DMARC z `p=none` i adresem `rua`, obserwacja raportów.
4. DMARC `p=quarantine`, a po stabilizacji `p=reject`.
5. MTA-STS w trybie `testing`, potem `enforce`.
6. DNSSEC u operatora DNS.

Szczegółowy plan: `references/audyt-i-wdrozenie.md`.

## Ilustracje wywołań

Poniższe bloki są ilustracjami i nie są uruchamiane przez test paczki.

Wybór pól do zestawienia z pliku JSON jednej domeny:

```bash
jq -r '[.domain, .dnssec, (.dmarc.record // "brak"), (.spf.record // "brak")] | @tsv' raport-domeny.json
```

Wyciągnięcie z listy tylko domen z polityką DMARC innego niż `reject`:

```bash
jq -r '.[] | select(.dmarc.tags.p.value != "reject") | .domain' raport-wielu-domen.json
```

Kontrola z włączonym testem STARTTLS serwerów MX i opisami tagów:

```bash
checkdmarc -n https://1.1.1.1/dns-query --check-mx-tls -d -f json domena.example > raport-tls.json
```

Nazwy pól w ilustracjach zależą od struktury JSON wersji 6.0.3; przed użyciem w skrypcie obejrzyj
kształt wyniku poleceniem `jq 'keys'` na własnym pliku.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the following arguments are required: domain` | opcja `-o` połknęła nazwę domeny | użyj `--output=plik` |
| timeouty DNS lub brak odpowiedzi | zapytania DNS na porcie 53 nie przechodzą przez piaskownicę | dodaj `-n https://1.1.1.1/dns-query` |
| ostrzeżenie `--skip-tls is deprecated` | opcja przestarzała | usuń ją; TLS włącza `--check-mx-tls` |
| wynik raz obiekt, raz lista | liczba domen w wywołaniu | obsłuż oba kształty w skrypcie |
| zmiana rekordu niewidoczna | pamięć podręczna resolvera | poczekaj na TTL rekordu |
| brak informacji o DKIM | program nie zna selektora | sprawdź `dig +short TXT selektor._domainkey.domena` |
| ostrzeżenie o `ptr mechanism` | cudzy `include` | informacyjne, nie jest błędem domeny |
| sekcja `dmarc` pusta | brak rekordu `_dmarc` | zapisz to jako ustalenie audytu |
| wolny przebieg dla wielu domen | limit czasu i ponowień | dostosuj `-t`, `--retries`, `-w` |

## Lista kontrolna przed uruchomieniem

- [ ] Znana jest dokładna nazwa domeny (bez adresu e-mail, bez `https://`).
- [ ] Wywołanie ma `-n https://1.1.1.1/dns-query`.
- [ ] Zapis do pliku idzie przez `--output=plik`.
- [ ] Wiadomo, czy wynik ma być JSON, czy CSV.
- [ ] Przy wielu domenach skrypt obsługuje listę obiektów.
- [ ] Wynik trafi do katalogu projektu lub `$TMPDIR`.

## Lista kontrolna po audycie

- [ ] W wyniku jest sekcja `spf` i `dmarc` (albo odnotowano ich brak).
- [ ] Pole `dnssec` odczytane.
- [ ] Ważne ustalenia potwierdzone przez `dig`.
- [ ] DKIM sprawdzony osobno, jeśli podano selektor.
- [ ] Plik JSON zachowany jako dowód.
- [ ] Ryzyko opisano językiem zrozumiałym dla klienta, bez żargonu.

## Wzór raportu dla klienta

Raport ma być krótki i oparty na faktach z pliku JSON. Elementy:

1. Domena i data audytu.
2. Wynik w trzech zdaniach: co jest dobrze, co jest ryzykiem, co zrobić najpierw.
3. Tabela ustaleń: ustalenie, ryzyko, zalecenie (z macierzy powyżej).
4. Zakres kontroli: SPF, DMARC, MX, DNSSEC, MTA-STS, BIMI i, jeśli włączono, STARTTLS.
5. Czego nie sprawdzono: DKIM bez selektora, reputacja adresu IP, treść wiadomości.
6. Zalecany plan wdrożenia w kolejności z scenariusza E.

## Przykłady odczytu rekordów

Przykłady pokazują, jak zamienić surowy rekord na zdanie w raporcie. Rekordy są wzorcowe, a nie
pochodzą z żadnego klienta.

| Rekord | Odczyt |
|---|---|
| `v=spf1 include:_spf.google.com -all` | poczta może wychodzić tylko przez wskazanego operatora, reszta jest odrzucana |
| `v=spf1 include:_spf.google.com ~all` | jak wyżej, ale reszta jest tylko oznaczana jako podejrzana (miękka odmowa) |
| `v=spf1 ?all` | domena nie stawia żadnych wymagań; ochrona praktycznie nie działa |
| `v=DMARC1; p=none; rua=mailto:raporty@domena` | tryb obserwacji: raporty płyną, poczta niezgodna nie jest blokowana |
| `v=DMARC1; p=quarantine; rua=mailto:raporty@domena` | poczta niezgodna trafia do spamu |
| `v=DMARC1; p=reject; rua=mailto:raporty@domena` | poczta niezgodna jest odrzucana; pełna ochrona przed podszywaniem |

Zalecenia opisuj zawsze razem z konsekwencją dla klienta. Podniesienie `p=none` do `p=reject`
bez analizy raportów może zablokować prawdziwą pocztę z zapomnianego systemu wysyłkowego, dlatego
przejście robi się etapami i po sprawdzeniu raportów pod adresem `rua`.

## Najczęstsze pytania

**Czy `checkdmarc` sprawdzi, czy konkretna wiadomość dojdzie?**
Nie. Sprawdza konfigurację domeny w DNS, a nie dostarczalność ani treść wiadomości.

**Czy wynik jest ważny dla subdomen?**
Polityka DMARC domeny bazowej obejmuje subdomeny, o ile nie ustawiono osobnej. Pole `base_domain` w
wyniku pokazuje, od której domeny program liczy wynik.

**Jak często powtarzać kontrolę?**
Po każdej zmianie DNS (po odczekaniu TTL) i przed każdą dużą kampanią. Plik JSON z daty audytu
służy do porównania stanów.

**Czy mogę użyć innego serwera DNS niż 1.1.1.1?**
Tak, opcja `-n` przyjmuje IP, adres `https://...` (DoH) albo `tls://ip[:port]` (DoT). Na tym
serwerze wybieraj DoH, bo zwykłe zapytania DNS nie przechodzą przez piaskownicę.

**Dlaczego dla jednej domeny dostaję obiekt, a nie listę?**
Taki jest kształt wyniku dla jednej domeny. Skrypt ma obsłużyć oba kształty.

**Co zrobić, gdy domena jest zaparkowana?**
Użyj `-p`, żeby program oczekiwał rekordów właściwych domenie bez poczty, i zapisz w raporcie, że
domena jest zaparkowana.

## Granice zastosowania

Program odczytuje DNS. Nie testuje dostarczalności poczty, nie widzi nagłówków wiadomości, nie
sprawdza reputacji listy nadawców i nie ocenia treści. Gdy zlecenie dotyczy któregoś z tych
obszarów, powiedz zamawiającemu, że `checkdmarc` wyklucza tylko błędy konfiguracji DNS, a dalszą
diagnozę trzeba prowadzić innymi środkami.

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
