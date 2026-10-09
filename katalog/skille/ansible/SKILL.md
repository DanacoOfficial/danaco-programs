---
name: ansible
description: "Ansible (ansible-core 2.21) — automatyzacja konfiguracji i wdrożeń na wielu hostach naraz przez SSH/WinRM, bez agenta instalowanego na celu — moduły ad-hoc, playbooki YAML z szablonami Jinja2, role, grupy i zmienne, szyfrowanie sekretów (Vault), tryb suchej próby (--check --diff). Sięgaj po ten skill, gdy trzeba przygotować/skonfigurować wiele serwerów lub komputerów klienta jednym opisem (playbook), sprawdzić co konkretnie zmieni się na hoście PRZED wykonaniem, zaszyfrować hasła/klucze w repozytorium konfiguracji, albo gdy w zadaniu pada „ansible”, „playbook”, „inwentarz hostów”, „automatyzacja serwerów”, „konfiguracja wielu maszyn”, „WinRM”. W piaskownicy run_program sprawdzasz playbooki lokalnie (connection=local); z sesji konta admin/agent działają też na serwerach Danaco przez aliasy SSH (audyt --check --diff, stan efektywny)."
license: Ansible / ansible-core — licencja GNU GPLv3 (silnik). Kolekcje dodatkowe (ansible.windows, community.general) — licencje GPLv3/BSD zależnie od modułu, sprawdź `ansible-galaxy collection list` i pliki LICENSE poszczególnych kolekcji. Użycie w projekcie klienta bez ograniczeń komercyjnych typowych dla GPL (dystrybucja jako usługa/konfiguracja, nie redystrybucja zmodyfikowanego kodu Ansible).
---

# ansible — automatyzacja konfiguracji i wdrożeń

## 1. Do czego służy i kiedy sięgać

Ansible opisuje pożądany stan wielu hostów (serwerów, komputerów, urządzeń sieciowych) w plikach
YAML i doprowadza je do tego stanu przez SSH (Linux) albo WinRM (Windows) — **bez instalowania
żadnego agenta na celu**, w przeciwieństwie do Puppet/Chef/SaltStack. Silnik łączy się, kopiuje
niewielki moduł Pythona, wykonuje go i sprząta po sobie. Wersja na serwerze: **ansible-core 2.21.4**
(`ansible --version`), Python 3.13.15, Jinja2 3.1.6, PyYAML 6.0.3.

**Mocne strony:**
- **Idempotencja** — playbook uruchomiony dwa razy nie robi nic za drugim razem, jeśli stan jest już
  osiągnięty (potwierdzone testem, przepis 6) — bezpieczne do uruchamiania cyklicznego/wielokrotnego
  bez obawy o efekty uboczne przy powtórzeniu.
- **Tryb suchej próby** `--check --diff` — pokazuje DOKŁADNIE co by się zmieniło, bez faktycznej
  zmiany (przepis 7) — kluczowe do bezpiecznego działania na hostach produkcyjnych klienta.
- **Bez agenta na celu** — tylko SSH/WinRM po stronie hosta docelowego, żadnej stałej usługi do
  utrzymania na maszynach klienta.
- **Szyfrowanie sekretów wbudowane** (`ansible-vault`) — hasła/klucze/tokeny API trzymane w
  repozytorium konfiguracji jako zaszyfrowany blok AES256, nie jawnym tekstem.
- **Gotowe kolekcje modułów** — na tym serwerze zainstalowane fabrycznie **`ansible.windows`
  3.8.0** i **`community.general` 13.4.0** (razem 717 modułów udokumentowanych, `ansible-doc -l`) —
  pokrywają zarówno Linux, jak i Windows przez WinRM bez doinstalowywania niczego.
- **Jeden opis, wiele środowisk** — ten sam playbook z innym plikiem inwentarza uruchamia się na
  hoście testowym, stagingu i produkcji klienta.

**Kiedy NIE używać i czym zastąpić:**
- **Jednorazowe polecenie na JEDNYM hoście, na którym już jesteś** (ta piaskownica/ns341156) — zwykły
  Bash jest prostszy; Ansible ma sens od momentu, gdy ta sama czynność ma się powtórzyć na więcej niż
  jednym hoście albo musi być odtwarzalna/udokumentowana jako kod.
- **Budowanie obrazu kontenera/maszyny wirtualnej od zera** → `docker build`/Dockerfile są bardziej
  naturalne niż Ansible do budowy obrazów (Ansible dobrze konfiguruje JUŻ istniejące, żywe hosty).
- **Orkiestracja kontenerów w czasie rzeczywistym (skalowanie, self-healing)** → to rola
  Kubernetes/Docker Swarm, nie Ansible (Ansible może je konfigurować, ale nie zastępuje).
- **Pojedyncze zdalne polecenie diagnostyczne bez potrzeby playbooka** → zwykłe `ssh host polecenie`
  jest szybsze niż zestawianie inwentarza dla jednego sprawdzenia.
- **W piaskownicy agenta Nexusa nie ma żadnego prawdziwego hosta klienta do połączenia przez SSH** —
  agent PRZYGOTOWUJE i WALIDUJE playbooki/role lokalnie (connection=local, patrz sekcja 2), a
  faktyczne uruchomienie na hostach klienta wymaga realnych danych dostępowych spoza tej piaskownicy
  (dostarczonych przez użytkownika w zadaniu, z siecią wyłącznie przez pośrednika — patrz pułapka
  sieciowa w sekcji 5).

**Zamienniki na serwerze:** `bash`/skrypty powłoki (jednorazowe zadania na jednym hoście), `docker`
(budowa i uruchamianie kontenerów), `rclone`/`lftp`/`rsync` (samo kopiowanie plików bez pełnej
konfiguracji systemu).

## 2. Uruchamianie na serwerze Nexusa

Siedem poleceń jednego ekosystemu (ansible-core), wszystkie w PATH:
```
ansible --version
# ansible [core 2.21.4]
#   ansible python module location = /danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/lib/python3.13/site-packages/ansible
#   ansible collection location = /danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/kolekcje
#   executable location = /danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/bin/ansible
```
`ansible`, `ansible-config`, `ansible-doc`, `ansible-galaxy`, `ansible-inventory`,
`ansible-playbook`, `ansible-vault` — wszystkie dostarczane przez środowisko Pythona
**`python-przegladarka`** (`/danaco-nexus/danaco-programs/bin/python-przegladarka`), razem ze Scrapy/Crawl4AI —
to instalacyjny szczegół (ansible-core trafił do tego samego wirtualnego środowiska co narzędzia do
scrapowania), nie oznacza żadnego funkcjonalnego związku między automatyzacją hostów a scrapowaniem
stron; polecenia w PATH (`/danaco-nexus/danaco-programs/bin/ansible*`) działają niezależnie od kontekstu.

**Warunki piaskownicy agenta:** katalog roboczy zadania widoczny i zapisywalny, `/danaco-nexus/danaco-programs`,
`/usr`, `/etc` tylko do odczytu, praca bez ekranu (Ansible nigdy nie potrzebuje GUI), tylko CPU
(nieistotne dla Ansible — nie liczy nic ciężkiego), limity `run_program` (600 s domyślnie — playbook
lokalny na kilku zadaniach mieści się w tym z ogromnym zapasem, patrz czasy w przepisach). **Sieć**:
połączenie do realnego hosta klienta przez SSH/WinRM to ruch POZA portami 80/443 objętymi
pośrednikiem `127.0.0.1:3128` — w typowej piaskownicy agenta **nie da się połączyć z rzeczywistym
zdalnym hostem klienta przez SSH**, chyba że zadanie wprost dostarcza inny mechanizm dostępu. Dlatego
codzienna praca agenta z Ansible w tej piaskownicy to: **pisanie, walidacja i próbne uruchomienie
lokalne** (`ansible_connection=local`, patrz przepis 1) playbooków/ról, które użytkownik/Operator
później odpali z miejsca mającego realny dostęp sieciowy do hostów klienta. `ansible-galaxy` do
pobrania NOWEJ kolekcji z Galaxy łączy się przez HTTPS (port 443) — to POWINNO przejść przez
pośrednika, jeśli w piaskownicy ustawisz `HTTPS_PROXY=http://127.0.0.1:3128` przed wywołaniem;
zwykle to zbędne, bo **kolekcje `ansible.windows` i `community.general` są już zainstalowane
fabrycznie** (przepis 5) i pokrywają zdecydowaną większość praktycznych zadań bez żadnego pobierania.

Katalog roboczy zadania nie ma pliku `ansible.cfg` ani `~/.ansible.cfg` domyślnie — `ansible --version`
raportuje `config file = None`, więc każde wywołanie polega na inwentarzu podanym jawnie `-i` i
zmiennych środowiskowych/domyślnych — dobra praktyka w piaskownicy: zawsze `-i inventory.ini` jawnie,
nie polegaj na domyślnym `/etc/ansible/hosts` (tylko do odczytu i nie Twój).

## 3. Przegląd poleceń i opcji istotnych w praktyce

| Polecenie | Rola |
|---|---|
| `ansible HOSTY -m MODUL -a "ARGUMENTY" -i inwentarz` | wykonanie **jednego modułu** ad-hoc na grupie/hoście — szybka diagnostyka/jednorazowa zmiana bez pisania playbooka |
| `ansible-playbook -i inwentarz plik.yml [--check --diff] [--limit HOST] [-v]` | wykonanie pełnego playbooka (sekwencja zadań, handlery, szablony); `--check --diff` = sucha próba z pokazaniem różnic; `--limit` zawęża do podzbioru inwentarza; `-v`/`-vv`/`-vvv` zwiększa szczegółowość |
| `ansible-inventory -i inwentarz --list\|--graph` | `--list` = pełny JSON (hosty, grupy, zmienne) do przetworzenia programowego; `--graph` = czytelne drzewo grup/hostów do szybkiego przeglądu |
| `ansible-config list\|dump\|--view` | `list` = wszystkie dostępne ustawienia z opisem; `dump --only-changed` = tylko to, co odbiega od domyślnych — szybka diagnoza „dlaczego to się tak zachowuje” |
| `ansible-doc -l\|MODUL\|-s MODUL` | `-l` = lista wszystkich dostępnych modułów (717 na tym serwerze); bez `-l` = pełny opis modułu z przykładami; `-s` = skrócona składnia (snippet) do wklejenia w playbook |
| `ansible-galaxy collection list\|install ŹRÓDŁO` | `list` = co już zainstalowane (offline, natychmiastowe); `install` = pobranie nowej kolekcji z Galaxy (wymaga sieci — patrz sekcja 2) |
| `ansible-vault encrypt\|decrypt\|view\|encrypt_string\|edit PLIK` | `encrypt`/`decrypt` = szyfruje/odszyfrowuje CAŁY plik YAML w miejscu; `view` = odszyfrowuje do podglądu bez zapisu; `encrypt_string` = szyfruje POJEDYNCZĄ wartość do wklejenia jako zmienna; `edit` = edycja zaszyfrowanego pliku w edytorze (mało praktyczne bez terminala interaktywnego w piaskownicy — używaj `encrypt`/`decrypt`/`view` zamiast tego) |

**Kluczowe pojęcia w playbookach:** `hosts:` (grupa/host z inwentarza, do której odnosi się play),
`vars:` (zmienne playbooka), `vars_files:` (zmienne z osobnego pliku, może być zaszyfrowany),
`group_vars/<grupa>.yml` i `host_vars/<host>.yml` (zmienne automatycznie dociągane wg nazwy pliku,
bez jawnego `vars_files`), `tasks:` (kolejne kroki, każdy woła jeden moduł), `handlers:` +
`notify:` (akcja uruchamiana TYLKO gdy poprzedzające zadanie faktycznie coś zmieniło — wzorzec
„przeładuj usługę tylko jeśli config się zmienił”), `register:` (przechwycenie wyniku zadania do
zmiennej użytej dalej), `{{ zmienna }}` (interpolacja Jinja2 — działa też w `content:` modułu
`copy`, choć oficjalna dokumentacja poleca do tego `template:` przy większych plikach).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/ansible/`, inwentarz lokalny (`ansible_connection=local` —
**bez jakiejkolwiek sieci/SSH**, moduły wykonują się jako zwykłe procesy lokalne, dokładnie tak jak
będzie to wyglądać w piaskownicy agenta przy przygotowywaniu/testowaniu playbooka przed realnym
wdrożeniem na hostach klienta).

**1. Inwentarz lokalny z grupami (bez sieci)**
```ini
[web]
serwer1 ansible_connection=local ansible_python_interpreter=auto_silent

[baza]
serwer2 ansible_connection=local ansible_python_interpreter=auto_silent

[wszystkie:children]
web
baza
```
Wynik potwierdzony testem — `ansible_connection=local` sprawia, że Ansible wykonuje moduły jako
lokalny proces zamiast łączyć się przez SSH; `ansible_python_interpreter=auto_silent` wyłącza
ostrzeżenie o automatycznym wykryciu interpretera Pythona na celu. To jedyny sensowny tryb testowania
playbooków w piaskownicy bez realnych hostów.

**2. `ansible-inventory` — podgląd i weryfikacja inwentarza**
```
ansible-inventory -i inventory.ini --list
ansible-inventory -i inventory.ini --graph
```
Wynik potwierdzony testem: `--list` zwrócił pełny JSON z `_meta.hostvars` (zmienne per host) i
strukturą grup `web`/`baza`/`wszystkie`; `--graph` narysował czytelne drzewo
`@all → @wszystkie → @web/@baza → serwer1/serwer2`. Zawsze uruchom `--graph` PRZED pierwszym
`ansible-playbook` na nowym inwentarzu — najszybszy sposób złapania błędu w grupowaniu.

**3. Ad-hoc: sprawdzenie łączności (`ping`)**
```
ansible -i inventory.ini wszystkie -m ping
```
Wynik potwierdzony testem: `serwer1 | SUCCESS => {"ping": "pong", "changed": false}` i to samo dla
`serwer2` — moduł `ping` (nazwa myląca — to NIE jest ICMP, tylko test, że Ansible potrafi uruchomić
moduł Pythona na celu) to pierwszy krok diagnostyczny przed jakimkolwiek playbookiem.

**4. Ad-hoc: pojedyncze polecenie (`command`)**
```
ansible -i inventory.ini serwer1 -m command -a "echo dziala-agent-nexus"
```
Wynik potwierdzony testem: `serwer1 | CHANGED | rc=0 >> dziala-agent-nexus`. Moduł `command` zawsze
raportuje `CHANGED` (nie wie, czy polecenie faktycznie coś zmieniło) — do operacji, gdzie ma znaczenie
idempotencja, używaj wyspecjalizowanego modułu (`copy`, `file`, `service`...), nie generycznego
`command`/`shell`.

**5. Kolekcje modułów już zainstalowane — sprawdzenie bez sieci**
```
ansible-galaxy collection list
```
Wynik potwierdzony testem:
```
Collection                               Version
---------------------------------------- -------
ansible.windows                          3.8.0
community.general                        13.4.0
community.library_inventory_filtering_v1 1.1.5
```
Zero ruchu sieciowego (dane lokalne) — potwierdza, że moduły do Windows (WinRM, `win_shell`,
`win_copy`...) i setki dodatkowych modułów `community.general` są dostępne od ręki. Sprawdź moduł
przed założeniem, że trzeba go instalować: `ansible-doc -l | grep -i słowo-kluczowe`.

**6. Playbook z szablonem Jinja2 i sprawdzenie idempotencji**
```yaml
- name: Przygotuj plik konfiguracyjny z szablonu
  hosts: web
  vars:
    nazwa_klienta: "Danaco"
    port_aplikacji: 8080
  tasks:
    - name: Zapisz plik z szablonu
      copy:
        content: "Klient={{ nazwa_klienta }} Port={{ port_aplikacji }}\n"
        dest: "{{ playbook_dir }}/wynik-szablonu.txt"
```
```
ansible-playbook -i inventory.ini playbook1.yml
ansible-playbook -i inventory.ini playbook1.yml   # drugie uruchomienie
```
Wynik potwierdzony testem: pierwsze uruchomienie — `ok=3 changed=1` i plik zawiera
`Klient=Danaco Port=8080`; **drugie uruchomienie tego samego playbooka bez żadnej zmiany danych —
`ok=3 changed=0`** — idempotencja potwierdzona bezpośrednim testem: Ansible sam rozpoznał, że
docelowa treść pliku już jest zgodna z żądaną i nic nie zmienił.

**7. Tryb suchej próby z pokazaniem różnic (`--check --diff`)**
```
echo "zmieniona-recznie" > wynik-szablonu.txt
ansible-playbook -i inventory.ini playbook1.yml --check --diff
```
Wynik potwierdzony testem — Ansible pokazał dokładny diff BEZ zapisania zmiany:
```
--- before: .../wynik-szablonu.txt
+++ after: .../wynik-szablonu.txt
@@ -1 +1 @@
-zmieniona-recznie
+Klient=Danaco Port=8080
changed: [serwer1]
```
plik na dysku pozostał z zawartością `zmieniona-recznie` (nadpisanie NIE nastąpiło — potwierdzone
odczytem pliku po próbie). To podstawowa bramka bezpieczeństwa przed uruchomieniem playbooka na
hoście produkcyjnym klienta: zawsze `--check --diff` jako pierwszy krok, przegląd różnic, dopiero
potem uruchomienie właściwe.

**8. Handler uruchamiany tylko przy faktycznej zmianie**
```yaml
tasks:
  - name: Zmien plik
    copy: {content: "wersja-2\n", dest: "{{ playbook_dir }}/plik-handler.txt"}
    notify: Powiadom o zmianie
handlers:
  - name: Powiadom o zmianie
    debug: {msg: "Handler odpalony - plik zmieniony"}
```
Wynik potwierdzony testem: `changed: [serwer1]` na zadaniu `Zmien plik`, natychmiast po nim
`RUNNING HANDLER [Powiadom o zmianie]` z wypisanym komunikatem — handler uruchomił się DOKŁADNIE
dlatego, że zadanie zgłosiło zmianę; przy kolejnym uruchomieniu bez zmiany danych handler w ogóle by
się nie wykonał (wzorzec „przeładuj nginx/systemd tylko jeśli plik configu faktycznie się zmienił”).

**9. Zmienne per grupa (`group_vars`)**
```
mkdir -p group_vars
echo 'rola: "serwer-danych"' > group_vars/baza.yml
```
```yaml
- hosts: baza
  tasks:
    - debug: {msg: "Rola hosta: {{ rola }}"}
```
Wynik potwierdzony testem: `"msg": "Rola hosta: serwer-danych"` na `serwer2` — zmienna z
`group_vars/baza.yml` została dociągnięta AUTOMATYCZNIE (po nazwie pliku odpowiadającej grupie),
bez żadnego jawnego `vars_files` w playbooku. Ten sam mechanizm dla `host_vars/<nazwa-hosta>.yml`
do zmiennych specyficznych dla jednego hosta.

**10. `ansible-vault encrypt_string` — szyfrowanie pojedynczej wartości**
```
ansible-vault encrypt_string --vault-password-file .vaultpass 'sekretna-wartosc' --name 'zmienna_tajna' > zaszyfrowana-zmienna.yml
```
Wynik potwierdzony testem — plik zawiera blok `$ANSIBLE_VAULT;1.1;AES256` z szesnastkowo zakodowaną
zawartością, gotowy do wklejenia bezpośrednio do repozytorium jako zwykła zmienna YAML (klucz
`zmienna_tajna:` jawny, wartość zaszyfrowana). Hasło do sejfu ZAWSZE z pliku/zmiennej środowiskowej
(`--vault-password-file`), nigdy nie wpisuj go w treść playbooka ani nie wypisuj na wyjściu.

**11. `ansible-vault encrypt`/`view` — cały plik**
```
ansible-vault encrypt --vault-password-file .vaultpass sekrety.yml
ansible-vault view --vault-password-file .vaultpass sekrety.yml
```
Wynik potwierdzony testem: plik `sekrety.yml` po `encrypt` zaczyna się od
`$ANSIBLE_VAULT;1.1;AES256` (nieczytelny bez hasła), `view` poprawnie odszyfrował i wypisał
oryginalną treść `tajny_klucz_klienta: ABC-123-XYZ` **bez trwałego odszyfrowania pliku na dysku**
(plik pozostaje zaszyfrowany po `view`) — bezpieczny sposób podejrzenia zawartości.

**12. Playbook korzystający z zaszyfrowanej zmiennej**
```yaml
vars_files: [zaszyfrowana-zmienna.yml]
tasks:
  - debug: {msg: "dlugosc sekretu: {{ zmienna_tajna | length }}"}
```
```
ansible-playbook -i inventory.ini playbook3.yml --vault-password-file .vaultpass
```
Wynik potwierdzony testem: `"msg": "dlugosc sekretu: 16"` — playbook użył wartości z Vaulta do
obliczenia, **nie wypisując samej wartości** na wyjściu logu (wzorzec bezpiecznego debugowania:
sprawdzaj długość/hash sekretu, nie jego treść, w komunikatach które mogą trafić do dziennika).

**13. `ansible-doc` — dokumentacja modułu bez wychodzenia z terminala**
```
ansible-doc -l | wc -l
ansible-doc copy
```
Wynik potwierdzony testem: `717` dostępnych modułów, pełny opis modułu `copy` z parametrami i
odsyłaczami do modułów pokrewnych (`stat`, `file`, `template`, `fetch`) — szybsze niż szukanie w
przeglądarce, i działa w pełni offline.

**14. `ansible-config` — diagnoza aktywnej konfiguracji**
```
ansible-config dump --only-changed
```
Wynik potwierdzony testem (z ustawionym `ANSIBLE_HOST_KEY_CHECKING=False`):
```
COLLECTIONS_PATHS(env: ANSIBLE_COLLECTIONS_PATH) = ['.../python-przegladarka/srodowisko/kolekcje']
HOST_KEY_CHECKING(env: ANSIBLE_HOST_KEY_CHECKING) = False
```
`--only-changed` pokazuje WYŁĄCZNIE ustawienia odbiegające od domyślnych — pierwszy krok przy
„dlaczego Ansible zachowuje się inaczej niż się spodziewam”, zamiast przeglądać całą (bardzo długą)
listę z `ansible-config list`.

**15. Ograniczenie wykonania do części inwentarza (`--limit`)**
```
ansible-playbook -i inventory.ini playbook1.yml --limit serwer1
```
Wynik potwierdzony testem: play wykonał się WYŁĄCZNIE na `serwer1`, mimo że playbook celuje w grupę
`web` (do której serwer1 należy) — `--limit` zawęża zbiór hostów z `hosts:` bez modyfikowania samego
playbooka; przydatne do bezpiecznego przetestowania zmiany na jednym hoście z większej grupy przed
uruchomieniem na wszystkich.

**16. Ad-hoc moduł `copy` — szybka zmiana bez pisania playbooka**
```
ansible -i inventory.ini serwer1 -m copy -a "content='wpis testowy\n' dest=/sciezka/z-copy.txt"
```
Wynik potwierdzony testem: `"changed": true`, plik zapisany z poprawnymi metadanymi (`mode`,
`owner`, `checksum` w wyniku JSON) — moduł `copy` (w przeciwieństwie do `command`, przepis 4) jest
idempotentny i raportuje `changed` tylko przy faktycznej zmianie treści/uprawnień.

## 4a. Prawdziwe hosty: serwery Danaco z sesji konta (sprawdzone 01.10.2026)

Ograniczenie z sekcji 2 dotyczy piaskownicy `run_program`. Z sesji konta `admin`/`agent` Ansible
łączy się z serwerami przez aliasy z `~/.ssh/config` (skill `ssh`, sekcja 4a) — inwentarz podaje
same aliasy, klucz i użytkownika bierze z konfiguracji SSH. Przed użyciem wczytaj zmienne
(`. /etc/profile.d/51-danaco-cache.sh` — m.in. `ANSIBLE_HOME` w `/danaco-nexus/danaco-cache`).

```ini
[serwery]
danaco-server
danaco-system
danaco-web
danaco-data
[serwery:vars]
ansible_python_interpreter=auto_silent
```

### Przepis 17. Łączność i fakty

```bash
ansible -i inv.ini serwery -m ping                       # 4 × SUCCESS w ~2 s
ansible -i inv.ini serwery -m setup -a 'filter=ansible_distribution*'
```

Flaga `-o` (jedna linia na host) jest w 2.21 przestarzała (`DEPRECATION WARNING … removed from
ansible-core 2.23`) — nie używaj jej w nowych skryptach; `ANSIBLE_DEPRECATION_WARNINGS=False`
wycisza ostrzeżenia w automatyzacji.

### Przepis 18. Audyt zgodności w trybie `--check --diff` — i pułapka „plik kontra stan”

```yaml
- name: Audyt konfiguracji SSH (tryb --check, niczego nie zmienia)
  hosts: serwery
  gather_facts: false
  become: true
  tasks:
    - name: Logowanie hasłem wyłączone
      ansible.builtin.lineinfile:
        path: /etc/ssh/sshd_config
        regexp: '^#?\s*PasswordAuthentication\s'
        line: 'PasswordAuthentication no'
    - name: Wersja jądra
      ansible.builtin.command: uname -r
      register: jadro
      changed_when: false
      check_mode: false          # odczyt wykonuje się także w trybie --check
    - ansible.builtin.debug:
        msg: "{{ inventory_hostname }}: {{ jadro.stdout }}"
```

```bash
ansible-playbook --syntax-check -i inv.ini audyt.yml 2>&1 | tail -1
ansible-playbook -i inv.ini audyt.yml --check --diff     # 3 s na 4 serwery
```

Wynik: na trzech serwerach `changed` z diffem `-#PasswordAuthentication yes` /
`+PasswordAuthentication no`, jądra `7.0.0-31` (server, web, data) i `7.0.0-34` (system). Wygląda
na lukę — ale stan faktyczny:

```bash
ansible -i inv.ini serwery -b -m command -a 'sshd -T' | grep -E '^danaco|^passwordauthentication'
# passwordauthentication no   (na wszystkich czterech)
```

Logowanie hasłem jest wyłączone plikiem w `/etc/ssh/sshd_config.d/`, a w głównym pliku stoi
zakomentowany domyślny wpis. **Wniosek:** audyt sprawdza stan efektywny (`sshd -T`, `systemctl
show`, `sysctl -n`, `nginx -T`), a tekst pliku tylko wtedy, gdy plik jest jedynym źródłem.
Gdyby ten playbook uruchomić bez `--check`, dopisałby wpis duplikujący konfigurację z
`sshd_config.d` — nieszkodliwy tu, ale to przykład, dlaczego `--check --diff` i przegląd różnic
idą przed każdym uruchomieniem na produkcji.

**Pułapka powłoki:** `ansible-playbook … | tail` bez `2>&1` skończyło się `ERROR: Ansible requires
blocking IO on stdin/stdout/stderr. Non-blocking file handles detected: <stderr>` — w potokach z
sesji Claude przekierowuj stderr (`2>&1`) albo zapisuj do pliku.

### Kryteria jakości playbooka dla klienta

Idempotencja (drugie uruchomienie `changed=0`), `--check --diff` bez niespodzianek, nazwy zadań
opisowe, odczyty z `changed_when: false` i `check_mode: false`, sekrety w Vault (przepisy 10–12),
moduły zamiast `command`/`shell`, zmiany usług przez handlery, `--limit` na jeden host przed resztą,
zmiany na produkcji sekwencyjnie (`serial: 1`) z warunkiem przerwania (`max_fail_percentage: 0`).

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny wdrożenia:** playbooki dla klienta pisz z jawnym `hosts:` (nigdy `all` bez
  zastanowienia), zawsze z `--check --diff` jako krokiem weryfikacyjnym PRZED realnym uruchomieniem
  na hoście produkcyjnym, i z `name:` opisowym na każdym zadaniu (czytelny log wykonania — brak
  `name:` sprawia, że log pokazuje samą sygnaturę modułu, trudną do zinterpretowania przez człowieka
  przeglądającego wynik).
- **Wydajność:** wszystkie testowane playbooki (kilka zadań, `connection=local`) wykonały się w
  pojedyncze sekundy, głównie na etapie `Gathering Facts` (zbieranie informacji o hoście) — przy
  wielu hostach/playbookach bez potrzeby faktów systemowych dodaj `gather_facts: false` w playbooku,
  żeby pominąć ten krok i przyspieszyć wykonanie.
- **Pułapka sieciowa w piaskownicy `run_program`** (sekcja 2; z sesji konta hosty są osiągalne — sekcja 4a) — realne SSH/WinRM do hosta klienta nie przejdzie
  przez pośrednik ograniczony do portów 80/443; agent przygotowuje/testuje lokalnie
  (`ansible_connection=local`), a faktyczne uruchomienie na hostach klienta wymaga środowiska z
  dostępem sieciowym do tych hostów (poza tą piaskownicą).
- **Pułapka `command`/`shell` nie są idempotentne** (przepis 4) — zawsze raportują `changed`,
  niezależnie od faktycznego efektu; do zadań, gdzie liczy się wykrywanie braku zmiany (i poprawne
  działanie handlerów przy powtórnym uruchomieniu), używaj modułów wyspecjalizowanych (`copy`,
  `template`, `file`, `lineinfile`, `service`...), nie generycznych.
- **Pułapka `content:` z interpolacją Jinja2** — działa (przepis 6), ale oficjalna dokumentacja
  modułu `copy` (przepis 13) explicite zaleca `template:` do plików z podstawianiem zmiennych,
  zostawiając `copy`+`content` do prostych, stałych treści — `template:` dodatkowo obsługuje pełny
  język Jinja2 (pętle, warunki), czego `copy`+`content` nie robi w ogóle poza podstawową interpolacją.
- **Pułapka `ansible-vault edit`** — otwiera edytor interaktywny (`$EDITOR`), co nie ma zastosowania
  w piaskownicy bez terminala interaktywnego; do zmiany zawartości zaszyfrowanego pliku w skrypcie
  używaj `decrypt` → edycja programowa pliku jawnego → `encrypt` z powrotem, albo `encrypt_string`
  dla pojedynczych wartości (przepis 10).
- **Pułapka braku `ansible.cfg`** — bez pliku konfiguracyjnego (`config file = None`, sekcja 2)
  każde wywołanie musi dostać `-i inwentarz` jawnie; w projekcie dla klienta zawsze załóż
  `ansible.cfg` w katalogu projektu (`[defaults] inventory = ./inventory.ini`), żeby nie polegać na
  pamiętaniu flagi przy każdym wywołaniu.
- **Limit realnych testów w piaskownicy:** wszystko powyżej testuje MECHANIKĘ Ansible poprawnie i
  w pełni wiarygodnie (te same moduły, te same playbooki działają identycznie na prawdziwym hoście
  przez SSH), ale nie zastępuje testu na rzeczywistym systemie docelowym klienta (inna dystrybucja,
  inne wersje pakietów, realne uprawnienia sudo na tamtej maszynie) — traktuj wynik lokalny jako
  weryfikację składni i logiki playbooka, nie jako gwarancję identycznego zachowania na hoście
  klienta.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie projektu dla Operatora/klienta**: agent pisze i lokalnie testuje playbook +
  inwentarz WZORCOWY (z komentarzem, które pola zmienić na realne adresy/dane logowania) — Operator
  albo użytkownik z dostępem sieciowym do hostów klienta podmienia inwentarz i uruchamia bez zmian
  w samym playbooku.
- **`git`** — playbooki/role trzymaj w repozytorium jak zwykły kod; zaszyfrowane przez
  `ansible-vault` pliki (przepis 11) są bezpieczne do commitowania (zawartość nieczytelna bez hasła).
- **`sshpass`/klucze SSH** — poza zakresem tego skilla (zarządzanie kluczami), ale typowy sposób
  uwierzytelnienia Ansible do realnych hostów Linux; do Windows — WinRM z modułów `ansible.windows`
  (już zainstalowane, przepis 5).
- **`osv-scanner`/`gitleaks`** — przed commitem repozytorium z playbookami sprawdź, czy przypadkiem
  jawny sekret nie trafił do pliku OMINIĘTY przez Vault (błąd ludzki: zapomniane `ansible-vault
  encrypt` na nowym pliku z hasłem).
- **Weryfikacja wyniku bez zdalnego hosta**: `ansible-playbook --syntax-check plik.yml` (composycja
  YAML/Jinja2 poprawna, bez wykonania), `ansible-playbook --check --diff` (przepis 7, symulacja
  efektu), `ansible-inventory --graph` (przepis 2, poprawność struktury inwentarza) — trzy bramki
  jakości możliwe do uruchomienia w pełni lokalnie, bez żadnego realnego hosta klienta.
- **Kod wyjścia**: `ansible-playbook` zwraca `0` przy pełnym sukcesie, wartość niezerową przy
  jakimkolwiek `failed`/`unreachable` w `PLAY RECAP` — zawsze sprawdzaj `$?` w skryptach
  wywołujących playbook automatycznie, nie tylko treść logu.

## 7. Licencja

Ansible / ansible-core: **GNU General Public License v3.0** — silnik jest wolnym oprogramowaniem;
użycie do automatyzacji własnej infrastruktury i infrastruktury klienta (jako usługa/konfiguracja,
nie redystrybucja zmodyfikowanego kodu Ansible) nie podlega ograniczeniom typowym dla GPL w tym
zastosowaniu. Kolekcje dodatkowe zainstalowane fabrycznie — `ansible.windows` (BSD-2-Clause typowo
dla modułów Microsoftu) i `community.general` (GNU GPLv3, zbiór modułów społeczności) — sprawdź
`ansible-galaxy collection list` i plik `LICENSE`/`README` konkretnej kolekcji w katalogu
`/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko/kolekcje/ansible_collections/` przed
wykorzystaniem konkretnego modułu w kontekście wymagającym pewności licencyjnej.
