---
name: sops-age
description: "Paczka dwóch narzędzi do szyfrowania sekretów w repozytorium — age (proste, nowoczesne szyfrowanie plików kluczem publicznym albo hasłem) i sops (szyfruje POJEDYNCZE WARTOŚCI w plikach YAML/JSON/ENV/INI, zostawiając klucze/strukturę jawne, z age jako jednym z obsługiwanych backendów kluczy). Sięgaj po ten skill przy „jak bezpiecznie trzymać hasło/klucz API w repozytorium”, „zaszyfruj ten plik konfiguracyjny”, „odczytaj/zaktualizuj jeden sekret bez odszyfrowywania całego pliku” — standardowy wzorzec „sekrety jako szyfrowane pliki w git” bez zewnętrznego serwera sekretów (Vault itp.)."
---

# age + sops — szyfrowanie plików i sekretów konfiguracyjnych

## 1. Do czego służą i kiedy sięgać

Dwa narzędzia często używane razem, ale rozwiązujące różne problemy tego samego zagadnienia
„sekrety w repozytorium bez zewnętrznego serwera":

- **age** — nowoczesny, prosty następca GPG do szyfrowania **całych plików**: para kluczy
  X25519 (klucz publiczny do szyfrowania, prywatny do odszyfrowania) albo zwykłe hasło
  (`-p`, symetryczne, scrypt). Jeden plik wejściowy → jeden zaszyfrowany plik wyjściowy, bez
  struktury wewnętrznej — traktuje zawartość jako nieprzezroczysty blok bajtów.
- **sops** (Secrets OPerationS, Mozilla) — szyfruje **wybrane wartości wewnątrz** ustrukturyzowanego
  pliku (YAML/JSON/ENV/INI/dotenv), zostawiając **klucze i strukturę jawne** — dzięki temu
  zaszyfrowany plik nadal jest czytelny co do tego, *jakie* sekrety zawiera (nazwy pól), tylko nie
  *jakie mają wartości*; to ułatwia code review zmian w pliku sekretów (widać, że dodano nowe pole
  `klucz_stripe`, nawet nie znając jego wartości) i pozwala na **granularną** edycję pojedynczej
  wartości (`sops --set`) bez odszyfrowywania/ponownego szyfrowania całego pliku ręcznie. `sops`
  potrafi szyfrować względem wielu backendów kluczy (AWS KMS, GCP KMS, Azure Key Vault, PGP,
  **age**) — na serwerze bez dostępu do chmurowych KMS **age jest naturalnym, samodzielnym
  wyborem** (klucz lokalny, żadnej zależności od zewnętrznego dostawcy chmury).

**Mocne strony:**
- `age`: bardzo prosty format, krótki, czytelny kod źródłowy (łatwy do audytu bezpieczeństwa w
  porównaniu z GPG), szybkie generowanie kluczy, brak keyringu/bazy zaufania jak w GPG.
- `sops`: flaga `--set` i podkomenda `unset` (patrz pułapka w sekcji 5 — `--unset` jako **flaga**
  nie istnieje, mimo pozornej symetrii z `--set`) pozwalają zmieniać pojedyncze wartości
  **nieinteraktywnie** (ważne dla automatyzacji agenta — nie trzeba otwierać edytora); `-d`
  (decrypt) i `-e` (encrypt) jako
  osobne, jawne operacje; plik `.sops.yaml` z regułami pozwala **automatycznie** dobierać odbiorcę
  szyfrowania wg ścieżki pliku (np. inny klucz dla `produkcja/*.yaml`, inny dla `dev/*.yaml`).

**Kiedy NIE używać i czym zastąpić:**
- Sekrety dla dużej organizacji z rotacją, audytem dostępu, dynamicznym wydawaniem poświadczeń
  (bazy danych z krótkotrwałymi hasłami) → dedykowany serwer sekretów (HashiCorp Vault i
  podobne) — poza zakresem tych dwóch narzędzi, które są plikowe/statyczne.
- Szyfrowanie **komunikacji** (nie plików spoczynkowych) → TLS/SSH, nie age/sops.
- Podpisywanie commitów/tagów git → `gpg`/`git -S`, inny cel niż szyfrowanie wartości
  konfiguracyjnych.
- Bardzo proste, jednorazowe zaszyfrowanie pojedynczego pliku do przesłania e-mailem bez potrzeby
  struktury → samo `age -p` (hasło) wystarczy, `sops` byłby zbędną komplikacją dla pliku bez
  struktury klucz-wartość.

## 2. Uruchamianie na serwerze Nexusa

```
$ age --version
(brak jawnego numeru w prostym --version w tej instalacji; potwierdzone działanie przez age-keygen
i age -e/-d, patrz przepisy)
$ sops --version
sops 3.13.3 (latest)
```

Oba to pakiety systemowe (`/danaco-nexus/danaco-programs/bin/age`, `age-keygen`, `/danaco-nexus/danaco-programs/bin/sops`), praca w pełni
bezokienna, tylko CPU, operacje na małych plikach tekstowych są natychmiastowe. Zero modeli, zero
zależności sieciowych przy pracy z lokalnym kluczem age (w przeciwieństwie do backendów chmurowych
KMS, których `sops` **nie** potrzebuje, gdy jedynym skonfigurowanym odbiorcą jest klucz age).

**Zmienna `SOPS_AGE_KEY_FILE`** wskazuje plik z kluczem prywatnym age używanym przez `sops` do
odszyfrowania — ustaw ją **w tym samym** wywołaniu/skrypcie, który jej używa (zgodnie z ogólną
zasadą tego serwera: zmienne środowiskowe nie przenoszą się między osobnymi sesjami/wywołaniami
SSH). Plik z kluczem prywatnym **nigdy nie trafia do repozytorium** — trzymaj go poza katalogiem
roboczym zadania albo, w produkcji Nexusa, w miejscu wskazanym zmienną `<NAZWA>_FILE` lub
`/etc/danaco/klucze/<nazwa>` zgodnie z ogólną zasadą programów z kluczem (agent nigdy nie wypisuje
zawartości klucza w logu/odpowiedzi).

## 3. Przegląd opcji istotnych w praktyce

### age / age-keygen

| Polecenie/opcja | Znaczenie |
|---|---|
| `age-keygen -o klucz.txt` | generuje nową parę kluczy X25519, zapisuje **prywatny** klucz do pliku (z kluczem publicznym jako komentarz w tym samym pliku) |
| `age -r ODBIORCA -o wyjscie.age plik` | szyfruje `plik` względem klucza publicznego `ODBIORCA` (`age1...`) |
| `age -R plik_z_odbiorcami -o wyjscie.age plik` | szyfruje względem **wielu** odbiorców naraz (każdy może niezależnie odszyfrować) — plik z listą kluczy publicznych, jeden na wiersz |
| `age -d -i klucz_prywatny.txt plik.age` | odszyfrowuje, wynik na stdout (przekieruj `>` do pliku) |
| `age -p -o wyjscie.age plik` | szyfrowanie **symetryczne hasłem** (bez pary kluczy) — pyta o hasło interaktywnie, albo `AGE_PASSPHRASE` przy automatyzacji (mniej bezpieczne, tylko dla mniej krytycznych przypadków) |
| `age --armor` | wyjście w formacie ASCII (czytelne w edytorze tekstu / do wklejenia w plik YAML), zamiast surowych bajtów binarnych |

### sops

| Opcja | Znaczenie |
|---|---|
| `sops -e PLIK` | szyfruje `PLIK` (wynik na stdout — przekieruj `>` do nowego pliku), wg reguł z `.sops.yaml` albo flag `--age`/`--pgp`/`--kms` |
| `sops -d PLIK` | odszyfrowuje, pełna zawartość (odszyfrowane wartości) na stdout |
| `sops PLIK` (bez `-e`/`-d`) | tryb **interaktywny**: odszyfrowuje do pliku tymczasowego, otwiera `$EDITOR`, po zapisaniu ponownie szyfruje — **niescriptowalne**, nie używaj w automatyzacji agenta |
| `sops --set '["ścieżka"]["klucza"] wartość' PLIK` | zmiana **pojedynczej** wartości nieinteraktywnie — kluczowe narzędzie dla automatyzacji |
| `sops unset PLIK '["ścieżka"]'` | usunięcie pojedynczego klucza — **podkomenda, nie flaga** `--unset` (której nie ma — patrz sekcja 5) |
| `sops -d --extract '["klucz"]' PLIK` | wyciągnięcie **jednej** odszyfrowanej wartości (bez całego pliku) — przydatne do wstrzyknięcia jednego sekretu do zmiennej środowiskowej w skrypcie |
| `.sops.yaml` (`creation_rules`) | reguły automatycznego doboru odbiorców szyfrowania wg ścieżki pliku (`path_regex`) — bez tego trzeba podawać `--age`/klucz jawnie przy każdym `-e` |
| `sops exec-env PLIK -- POLECENIE` | odszyfrowuje plik i uruchamia polecenie z sekretami wstrzykniętymi jako zmienne środowiskowe, bez zapisywania jawnej wersji na dysk |
| `SOPS_AGE_KEY_FILE` | zmienna wskazująca plik(i) z kluczem(-ami) prywatnym(i) age do odszyfrowania |
| `SOPS_AGE_RECIPIENTS` | zmienna z listą kluczy publicznych do szyfrowania (alternatywa dla `.sops.yaml`) |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `sops-age/proby/`.

### Przepis 1 — age: generowanie pary kluczy

```
age-keygen -o klucz.txt
cat klucz.txt
```
**Wynik potwierdzony testem:**
```
Public key: age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k
```
plik `klucz.txt` zawiera komentarz `# public key: age1...` i w kolejnej linii sam klucz prywatny
(`AGE-SECRET-KEY-1...`). **Uprawnienia pliku z kluczem prywatnym** — od razu po wygenerowaniu
ustaw `chmod 600 klucz.txt`, żeby ograniczyć odczyt do właściciela.

### Przepis 2 — age: szyfrowanie i odszyfrowanie pojedynczego pliku

```
echo "sekret: wartosc-tajna-danaco" > dane.txt
age -r age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k -o dane.txt.age dane.txt
age -d -i klucz.txt dane.txt.age
```
**Wynik potwierdzony testem:** plik `dane.txt.age` (229 B, format binarny), odszyfrowanie zwróciło
dokładnie oryginalną treść `sekret: wartosc-tajna-danaco`. To najprostszy, kompletny cykl
szyfrowania/odszyfrowania — podstawa, na której buduje `sops` przy backendzie `age`.

### Przepis 3 — sops: pierwsza konfiguracja z age jako backendem

```
export SOPS_AGE_KEY_FILE="$PWD/klucz.txt"
cat > sekrety.yaml <<EOF
haslo_bazy: supertajne123
klucz_api: abc-def-ghi
zwykla_wartosc: to nie jest sekret
EOF
cat > .sops.yaml <<EOF
creation_rules:
  - age: age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k
EOF
sops -e sekrety.yaml > sekrety.enc.yaml
cat sekrety.enc.yaml
```
**Wynik potwierdzony testem:** plik `sekrety.enc.yaml` z **każdą wartością** zamienioną na
`ENC[AES256_GCM,data:...,iv:...,tag:...,type:str]`, ale **klucze pozostały jawne**
(`haslo_bazy:`, `klucz_api:`, `zwykla_wartosc:` — czytelne w diff/code review), plus dodana sekcja
`sops:` na końcu pliku z metadanymi (klucz age odbiorcy w formie zaszyfrowanego klucza sesji,
`lastmodified`, `mac` — suma kontrolna integralności całego dokumentu, `version`).

### Przepis 4 — sops: odszyfrowanie pełnego pliku

```
sops -d sekrety.enc.yaml
```
**Wynik potwierdzony testem:**
```
haslo_bazy: supertajne123
klucz_api: abc-def-ghi
zwykla_wartosc: to nie jest sekret
```
— dokładnie oryginalna treść, sekcja `sops:` z metadanymi usunięta z widoku (wraca tylko przy
`-e` ponownie).

### Przepis 5 — sops: nieinteraktywna zmiana pojedynczej wartości

```
sops --set '["nowe_pole"] "nowa-wartosc"' sekrety.enc.yaml
sops -d sekrety.enc.yaml | grep nowe_pole
```
**Wynik potwierdzony testem:** `nowe_pole: nowa-wartosc` pojawiło się w odszyfrowanym wyniku —
`--set` zmodyfikował plik `sekrety.enc.yaml` **w miejscu**, dodając nowe zaszyfrowane pole, bez
potrzeby ręcznego odszyfrowania całości, edycji i ponownego szyfrowania. To kluczowy wzorzec dla
automatyzacji: agent może zaktualizować pojedynczy sekret (np. obrócony klucz API) jednym
poleceniem, bez interaktywnego edytora.

### Przepis 6 — sops: wyciągnięcie jednej wartości bez całego pliku

```
sops -d --extract '["haslo_bazy"]' sekrety.enc.yaml
```
**Wynik potwierdzony testem:** `supertajne123` — sama wartość pola `haslo_bazy`, bez
cudzysłowów/struktury YAML wokół niej — przydatne do bezpośredniego wstrzyknięcia do zmiennej
środowiskowej w skrypcie uruchomieniowym: `export HASLO=$(sops -d --extract '["haslo_bazy"]'
sekrety.enc.yaml)`.

### Przepis 7 — age: szyfrowanie plikiem odbiorców (wielu adresatów)

```
echo "age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k" > odbiorcy.txt
age -R odbiorcy.txt -o wielu-odbiorcow.age dane.txt
age -d -i klucz.txt wielu-odbiorcow.age
```
**Wynik potwierdzony testem:** `sekret: wartosc-tajna-danaco` — poprawne odszyfrowanie pliku
zaszyfrowanego przez listę odbiorców (`-R`) tym samym kluczem prywatnym, który pasuje do jednego z
wpisów listy. Każdy klucz publiczny wymieniony w `odbiorcy.txt` (jeden na wiersz) może niezależnie
odszyfrować ten sam plik swoim własnym kluczem prywatnym — wzorzec przydatny, gdy kilka osób/usług
potrzebuje dostępu do tego samego sekretu bez współdzielenia jednego klucza prywatnego.

### Przepis 8 — sops: format ENV zamiast YAML (z potwierdzonym szczegółem formatu wynikowego)

```
cat > sekrety.env <<EOF
HASLO_BAZY=supertajne123
KLUCZ_API=abc-def-ghi
EOF
sops -e --input-type dotenv --output-type dotenv sekrety.env > sekrety.enc.env
cat sekrety.enc.env
sops -d sekrety.enc.env
```
**Wynik potwierdzony testem:** zaszyfrowane pola (`HASLO_BAZY=ENC[AES256_GCM,data:...]`) **plus**
kilka dodatkowych wierszy z metadanymi w tym samym płaskim formacie `KLUCZ=WARTOŚĆ`, spłaszczonych
z prefiksem `sops_` (`sops_age__list_0__map_enc=...`, `sops_lastmodified=...`, `sops_mac=...`,
`sops_version=...`) — w przeciwieństwie do YAML/JSON, format dotenv nie ma zagnieżdżonej struktury
na osobną sekcję `sops:`, więc metadane trafiają do tych samych, płaskich par klucz-wartość co
same dane, tylko z rozpoznawalnym prefiksem. Odszyfrowanie (`sops -d`) poprawnie zwraca **tylko**
oryginalne dwie linie (`HASLO_BAZY=supertajne123`, `KLUCZ_API=abc-def-ghi`), bez metadanych —
przydatne, gdy docelowy system (np. Docker Compose, `dotenv`
biblioteka) oczekuje formatu `KLUCZ=wartość`, a nie YAML/JSON.

## 4a. Zespół, rotacja i odebranie dostępu (sprawdzone 01.10.2026, sops 3.13.3, age 1.2.1)

### Przepis 13 — `.sops.yaml` z regułą ścieżki i szyfrowaniem tylko wartości tajnych

```yaml
creation_rules:
  - path_regex: sekrety/.*\.yaml$
    encrypted_regex: '^(haslo|token|klucz_.*)$'
    age: age1…(klucz zespołu),age1…(klucz serwera CI)
```

`sops encrypt -i sekrety/app.yaml` zostawiło `host: db.local` i `port: 5432` jawnie, a `haslo` i
`token` zamieniło w `ENC[AES256_GCM,…]`. Decyzja: konfiguracja z jawnymi polami nietajnymi daje
czytelne diffy w przeglądzie kodu (widać, że zmienił się port, a nie „cały plik”); szyfruj wszystko
(bez `encrypted_regex`), gdy nawet nazwy hostów są poufne. Reguły dopasowuje się po ścieżce
podanej w wywołaniu — szyfruj z katalogu głównego repozytorium.

### Przepis 14 — dodanie odbiorcy (`updatekeys`)

Klucz `k2` przed zmianą: `sops decrypt` → kod 128 (brak dostępu). Po dopisaniu jego klucza
publicznego do `.sops.yaml`:

```bash
SOPS_AGE_KEY_FILE=k1.txt sops updatekeys -y sekrety/app.yaml   # „synced with new keys”
SOPS_AGE_KEY_FILE=k2.txt sops decrypt --extract '["haslo"]' sekrety/app.yaml   # kod 0
```

`updatekeys` musi wykonać ktoś, kto już ma dostęp (odszyfrowuje klucz danych i szyfruje go dla
nowego odbiorcy); same wartości się nie zmieniają.

### Przepis 15 — odebranie dostępu: `updatekeys` + `rotate` + zmiana sekretów

```bash
# usuń klucz z .sops.yaml, potem:
sops updatekeys -y sekrety/app.yaml     # k1 → decrypt kod 128
sops rotate -i sekrety/app.yaml         # nowy klucz danych: zmieniona cała zawartość ENC[…]
```

Sprawdzone: po `updatekeys` usunięty klucz nie odszyfruje nowej wersji pliku (kod 128), ale
**klucz danych jest ten sam** — kto zachował go albo starą wersję pliku z historii git, odczyta
wartości. `sops rotate` generuje nowy klucz danych (skrót pliku zmienił się w całości, odczyt dla
pozostałych odbiorców działa). Pełne odebranie dostępu = `updatekeys` → `rotate` → **zmiana samych
haseł i tokenów** u ich wystawców (stare wartości zostały w historii repozytorium na zawsze).

### Gdzie trzymać klucz prywatny age na tym serwerze

Domyślna ścieżka `~/.config/sops/age/keys.txt` nie istnieje, a `~` jest zamknięty do zapisu. Klucz
konta: `/danaco-nexus/danaco-cache/konta/<konto>/…/keys.txt` z prawami 600 (albo `~/.sekrety`, jeśli właściciel
tak ustalił) i `export SOPS_AGE_KEY_FILE=…` w skrypcie. Klucza prywatnego nie wypisuj na ekran
(`age-keygen -y plik` wypisuje tylko publiczny) i nie kopiuj do katalogu projektu.

## 5. Jakość, wydajność, limity, typowe błędy

- **`sops` bez `.sops.yaml` ani jawnej flagi `--age`/`--pgp`/`--kms` nie wie, względem jakiego
  klucza szyfrować** — pierwszy `sops -e` na nowym pliku bez reguł kończy się błędem o braku
  skonfigurowanego odbiorcy; zawsze przygotuj `.sops.yaml` w katalogu nadrzędnym **przed**
  pierwszym szyfrowaniem, albo podaj `--age KLUCZ_PUBLICZNY` jawnie przy każdym wywołaniu.
- **Tryb interaktywny `sops PLIK`** (bez `-e`/`-d`) otwiera edytor — **niescriptowalny**, agent
  powinien zawsze używać jawnych `-e`/`-d`/`--set`/`unset`, nigdy formy bez flagi w automatyzacji.
- **Potwierdzona pułapka: `--unset` jako flaga NIE ISTNIEJE**, mimo że `--set` istnieje i działa
  (test: `sops --unset '["klucz"]' plik` → `Incorrect Usage. flag provided but not defined:
  -unset`, z pełnym wypisem pomocy). Poprawna forma to **podkomenda** `unset` (widoczna w `sops
  --help` pod `COMMANDS`, nie pod `GLOBAL OPTIONS`): `sops unset PLIK '["klucz"]'` — potwierdzone
  testem jako działające (patrz przepis 10). Ta niesymetryczność `--set` (flaga) / `unset`
  (podkomenda, bez `--`) jest nieoczywista i warta zapamiętania.
- **Klucz prywatny age nigdy nie powinien trafić do repozytorium/katalogu roboczego zadania
  współdzielonego** — trzymaj go poza zakresem synchronizowanym z klientem/w repo; w produkcji
  Nexusa zgodnie z ogólną zasadą kluczy API: zmienna środowiskowa, `<NAZWA>_FILE`, albo
  `/etc/danaco/klucze/<nazwa>` (agent nigdy nie wypisuje jego zawartości).
- **`age -p` (szyfrowanie hasłem) w automatyzacji wymaga `AGE_PASSPHRASE`** ustawionej zmiennej
  środowiskowej, inaczej program czeka na interaktywne wprowadzenie hasła i **zawiesi** proces w
  skrypcie bezobsługowym — dla automatyzacji preferuj parę kluczy (`-r`/`-i`), nie `-p`.
- **Pole `mac` w metadanych `sops`** to suma kontrolna **całego** dokumentu (wszystkich wartości
  razem) — ręczna edycja zaszyfrowanego pliku tekstowo (np. `sed` na polu `ENC[...]`) zepsuje
  weryfikację integralności przy następnym `-d`; zawsze modyfikuj przez `sops --set`/`sops unset`,
  nigdy edytorem tekstu wprost na zaszyfrowanym pliku.
- **Wydajność:** oba narzędzia operują na małych plikach konfiguracyjnych — czas działania
  pomijalny (pojedyncze dziesiątki-setki milisekund na operację, głównie narzut startu procesu
  Go/uruchomienia kryptografii, nie rozmiar danych).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Łańcuch bezpiecznej konfiguracji wdrożenia**: deweloper trzyma `sekrety.enc.yaml` w
  repozytorium git (bezpieczne, bo wartości zaszyfrowane) → `gitleaks git .` jako dodatkowa bramka
  potwierdzająca, że **żaden** sekret nie trafił do repo jawnym tekstem poza tym jednym,
  kontrolowanym plikiem → w skrypcie startowym usługi: `sops exec-env sekrety.enc.yaml --
  ./uruchom-usluge.sh` (sekrety trafiają do środowiska procesu, nigdy nie są zapisywane jawnie na
  dysku).
- **Rotacja klucza age** (np. po odejściu osoby z zespołu, która miała dostęp): `age-keygen -o
  nowy-klucz.txt` → zaktualizuj `.sops.yaml` z nowym kluczem publicznym → `sops updatekeys
  sekrety.enc.yaml` (ponownie szyfruje **klucze sesji** dla nowego zestawu odbiorców, bez zmiany
  samych zaszyfrowanych wartości) → stary klucz prywatny można bezpiecznie zniszczyć.
- **Weryfikacja wyniku bez GUI:**
  - `sops -d PLIK > /dev/null && echo OK` — bramka „czy plik faktycznie odszyfrowuje się
    posiadanym kluczem" (kod wyjścia różny od 0 przy złym/brakującym kluczu).
  - `grep -c "ENC\[" PLIK.enc.yaml` — policz, ile wartości faktycznie zostało zaszyfrowanych;
    liczba powinna odpowiadać liczbie pól sekretnych w oryginale (pola, które **nie** powinny być
    szyfrowane, np. nazwy środowisk, można wykluczyć regułą `encrypted_regex`/`unencrypted_regex`
    w `.sops.yaml`).
  - `age -d -i klucz.txt plik.age | sha256sum` porównane z `sha256sum` oryginału przed
    zaszyfrowaniem — pełna weryfikacja integralności cyklu szyfruj→odszyfruj.

### Przepis 9 — sops: usunięcie pola podkomendą `unset` (nie flagą `--unset`)

```
sops unset sekrety.enc.yaml '["nowe_pole"]'
sops -d sekrety.enc.yaml
```
**Wynik potwierdzony testem:** kod wyjścia 0, pole `nowe_pole` (dodane w przepisie 5) zniknęło z
odszyfrowanego wyniku, pozostałe trzy pola (`haslo_bazy`, `klucz_api`, `zwykla_wartosc`) bez zmian.
**Potwierdzona pułapka: `sops --unset '["nowe_pole"]' PLIK` (forma z podwójnym myślnikiem, przez
analogię do działającego `--set`) kończy się błędem** `Incorrect Usage. flag provided but not
defined: -unset` — `unset`, w odróżnieniu od `set`, jest w tej wersji **wyłącznie podkomendą**
(`sops unset PLIK '["klucz"]'`, plik przed specyfikacją klucza), nie globalną flagą.

### Przepis 10 — age-keygen: odtworzenie klucza publicznego z pliku klucza prywatnego

```
age-keygen -y klucz.txt
```
**Wynik potwierdzony testem:** `age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k` —
dokładnie ten sam klucz publiczny, jaki `age-keygen -o` wypisał przy tworzeniu pary w przepisie 1.
Przydatne, gdy zgubiono/nie zapisano osobno klucza publicznego, a ma się tylko plik z kluczem
prywatnym — `-y` odczytuje go i wylicza odpowiadający klucz publiczny bez generowania nowej pary.

### Przepis 11 — sops exec-env: wstrzyknięcie sekretów do środowiska procesu potomnego

```
sops exec-env sekrety.enc.yaml -- env
```
**Wynik potwierdzony testem:** pełne środowisko procesu `env` zawiera m.in. `haslo_bazy=
supertajne123` i `klucz_api=abc-def-ghi` — dokładnie nazwy pól z YAML (małymi literami, tak jak w
źródle), wstrzyknięte jako zmienne środowiskowe **tylko** do procesu potomnego (`env` w tym
przykładzie), nigdy nie zapisane jawnym tekstem na dysku. To zalecany wzorzec uruchamiania usługi
z sekretami (patrz sekcja 6) — zamiast eksportować sekret do zmiennej powłoki ręcznie
(`export HASLO=$(sops -d --extract ...)`, widoczne potem w historii/`ps`), `exec-env` przekazuje je
wyłącznie do jednego, konkretnego wywołania.

### Przepis 12 — age: format ASCII (armor) do wklejenia w inny dokument tekstowy

```
age -r age1u34cknjsvqustl54z0vrsn0t7yvlyyqalt9c3uvleepc27nusqfshvs07k --armor -o dane.txt.asc dane.txt
head -3 dane.txt.asc
age -d -i klucz.txt dane.txt.asc
```
Wariant `--armor` daje wynik w czytelnym ASCII (nagłówek `-----BEGIN AGE ENCRYPTED FILE-----`,
dalej Base64) zamiast surowych bajtów binarnych — przydatne, gdy zaszyfrowana wartość ma trafić do
pliku tekstowego, który nie obsługuje dowolnych bajtów binarnych (np. wklejona wprost jako
wieloliniowa wartość YAML, wiadomość e-mail, komentarz w systemie ticketowym), albo gdy trzeba ją
bezpiecznie skopiować przez terminal bez ryzyka uszkodzenia przez kodowanie znaków. Format binarny
(domyślny, bez `--armor`) jest nieco krótszy i wystarczający, gdy zaszyfrowany plik jest po prostu
plikiem na dysku, nie fragmentem osadzonym w innym dokumencie tekstowym.

## 7. Licencja

`age`: **BSD 3-Clause** — w pełni wolne, użycie komercyjne bez ograniczeń. `sops`: **Mozilla Public
License 2.0** — wolna licencja typu weak copyleft (dotyczy tylko modyfikacji plików źródłowych
samego `sops`, nie wpływa na pliki sekretów przetwarzane przez program ani na projekty korzystające
z niego jako zewnętrznego narzędzia) — użycie komercyjne w procesach Danaco bez ograniczeń.
