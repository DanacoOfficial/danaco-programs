---
skill: ufw
danaco-id: danaco-id-1207
program: ufw
plik: references/zmiany-i-ryzyko-ssh.md
temat: "Polecenia zmieniające zaporę ufw opisywane jako zalecenie: skutki, ryzyko odcięcia SSH, podgląd --dry-run i kolejność bezpiecznego wprowadzania zmian przez Właściciela"
---

# Zmiany zapory i ryzyko odcięcia SSH

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy diagnoza kończy się zaleceniem zmiany zapory (otwarcie lub zamknięcie portu,
blokada adresu, zmiana polityki, włączenie albo wyłączenie zapory) i trzeba w raporcie opisać skutek,
ryzyko odcięcia dostępu SSH oraz bezpieczną kolejność. Asystent diagnostyki tych zmian nie wykonuje.

## 1. Zasada

Serwery Danaco są administrowane wyłącznie zdalnie przez SSH (port 22/tcp). Zmiana zapory, która
zablokuje ten port, odcina dostęp do serwera — jedyną drogą powrotu jest wtedy konsola zdalna
dostawcy (KVM/IPMI). Dlatego:

- zmiany zapory wykonuje Właściciel albo konto z jego wyraźnym poleceniem,
- każde zalecenie zawiera ocenę ryzyka SSH (`scripts/sprawdz-ssh.sh`),
- podgląd skutku robi się `sudo ufw --dry-run …`, który niczego nie zapisuje.

## 2. Polecenia i ich skutki

| Polecenie | Co robi | Ryzyko dla SSH | Odwracalność |
|---|---|---|---|
| `ufw allow 8443/tcp` | dodaje regułę ALLOW dla IPv4 i IPv6 | brak | `ufw delete allow 8443/tcp` |
| `ufw allow from 192.0.2.0/24 to any port 5432 proto tcp` | otwiera port tylko dla podsieci | brak | `delete` tej samej reguły |
| `ufw deny 22/tcp` | blokuje SSH | **odcięcie** | tylko z konsoli dostawcy |
| `ufw deny from 198.51.100.23` | blokuje adres (dopisana na końcu listy) | brak, ale nie działa, jeśli wcześniejsza reguła ALLOW pasuje | `delete` |
| `ufw insert 1 deny from 198.51.100.23` | blokada przed wszystkimi regułami | odcięcie, jeśli to adres administratora | `delete` |
| `ufw limit 22/tcp` | SSH z ograniczeniem 6 połączeń w 30 s | narzędzia otwierające wiele sesji mogą zostać zablokowane | `delete limit 22/tcp` i `allow 22/tcp` |
| `ufw delete NUM` | usuwa regułę o numerze | numer zmienia się po każdej zmianie — można usunąć 22/tcp | tylko ponowne dodanie |
| `ufw default deny incoming` | polityka przychodzących | odcięcie, jeśli brak reguły 22/tcp | `default allow incoming` |
| `ufw enable` | włącza zaporę, zapisuje `ENABLED=yes` | ostrzega „may disrupt existing ssh connections”; bez reguły 22/tcp odcięcie | `ufw disable` z konsoli |
| `ufw disable` | wyłącza zaporę | brak, ale wszystkie porty otwarte | `ufw enable` |
| `ufw reload` | ładuje reguły z plików | wchodzą w życie ręczne zmiany `before.rules` | zależnie od zmian |
| `ufw reset` | usuwa wszystkie reguły, wyłącza zaporę, robi kopie plików z datą | utrata całej konfiguracji | odtworzenie z kopii plików |
| `ufw logging medium` | zwiększa objętość dziennika | brak | `ufw logging low` |

## 3. Podgląd skutku bez zmiany

```bash
sudo ufw --dry-run allow 8443/tcp
sudo ufw --dry-run deny from 198.51.100.23
```

`--dry-run` wypisuje plik reguł, który powstałby po zmianie (format `iptables-restore`), i niczego nie
zapisuje — sprawdzone 09.10.2026: po `sudo ufw --dry-run deny 2222/tcp` reguła nie pojawiła się w
`ufw status`. Opcja wymaga roota tak samo jak zwykła zmiana.

## 4. Ocena ryzyka przed zaleceniem

1. `sudo ufw status verbose | bash $SKILL_DIR/scripts/sprawdz-ssh.sh` — czy jest reguła ALLOW/LIMIT
   dla portu SSH ze wszystkich adresów albo z adresu administratora.
2. Ustal port SSH: `sudo sshd -T | grep -i '^port'` (domyślnie 22).
3. Ustal adres, z którego łączy się administrator (`who`, zmienna `SSH_CONNECTION` sesji) — reguły
   `from` muszą go obejmować.
4. Sprawdź, czy zalecana reguła nie pasuje do ruchu SSH (`deny from` całej podsieci, `insert 1`).
5. Opisz w raporcie: polecenie, skutek, wynik `sprawdz-ssh.sh` przed i po (na wyniku `--dry-run` nie da
   się go uruchomić — oceń treść reguły), drogę wycofania.

## 5. Bezpieczna kolejność dla Właściciela

Zalecenie dla Właściciela przy zmianie wpływającej na dostęp:

1. Otworzyć drugą sesję SSH i nie zamykać jej do końca zmian.
2. Najpierw dodać regułę dopuszczającą SSH (jeśli zmiana dotyczy polityki lub portu 22), potem
   wprowadzić zmianę ograniczającą.
3. Po zmianie otworzyć trzecią, nową sesję SSH i sprawdzić logowanie.
4. Dopiero po udanym logowaniu zamknąć sesje zapasowe.
5. Przy zmianach ryzykownych zaplanować automatyczne wycofanie (np. zadanie `at` za 5 minut
   wykonujące `ufw disable`), odwołane po udanym teście.

## 6. Szczególny przypadek: porty kontenerów

Reguła `ufw deny 8080/tcp` nie zamknie portu opublikowanego przez docker z adresem `0.0.0.0`, bo ruch
do kontenera przechodzi przez `PREROUTING` (DNAT) i łańcuch `FORWARD`, a nie `INPUT`. Zalecenie dla
takiego portu dotyczy pliku Compose (adres `127.0.0.1:` w `ports:`) albo reguły w łańcuchu
`DOCKER-USER`, a nie ufw. Na serwerach Danaco demon ma `"ip": "127.0.0.1"`, więc porty bez adresu w
pliku Compose i tak słuchają tylko lokalnie.

## 7. Przykładowy wpis zalecenia w raporcie

```text
Zalecenie (do decyzji Właściciela, niewykonane):
  sudo ufw insert 1 deny from 198.51.100.23 comment 'skaner, 1681 blokad 09.10'
Skutek: wszystkie pakiety z adresu odrzucane przed regułami ALLOW.
Ryzyko SSH: brak — adres spoza sieci administratora; reguła 22/tcp ALLOW Anywhere pozostaje.
Wycofanie: sudo ufw delete deny from 198.51.100.23
Uwaga: adres i tak jest blokowany polityką domyślną; reguła ma sens tylko dla portów otwartych.
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ufw` · danaco-id-1207 · plik `references/zmiany-i-ryzyko-ssh.md`
