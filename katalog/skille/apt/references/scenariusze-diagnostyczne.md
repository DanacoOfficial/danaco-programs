---
skill: apt
danaco-id: danaco-id-1215
program: apt
plik: references/scenariusze-diagnostyczne.md
temat: "Diagnoza krok po kroku z apt: przegląd aktualizacji na dwóch serwerach, poprawki bezpieczeństwa, pakiet, który się nie aktualizuje, historia zmian, porównanie wersji między serwerami"
---

# Scenariusze diagnostyczne z apt

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy prowadzisz diagnozę pakietów od pytania właściciela do raportu: przegląd
aktualizacji na danaco-nexus i danaco-server, ocena poprawek bezpieczeństwa, pakiet, który uparcie
zostaje na liście, ustalenie, co i kiedy zmieniło się w systemie, albo porównanie wersji między
serwerami. Wszystkie kroki są odczytem bez `sudo`, chyba że zaznaczono inaczej.

## 1. Przegląd aktualizacji na obu serwerach

1. Wiek list: `ls -l --time-style=long-iso /var/lib/apt/periodic/update-success-stamp` (lokalnie i przez SSH).
2. Symulacja z podsumowaniem:

   ```bash
   LC_ALL=C apt-get -s upgrade | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
   ssh -o BatchMode=yes danaco-server 'LC_ALL=C apt-get -s upgrade' | bash $SKILL_DIR/scripts/podsumuj-symulacje.sh
   ```

3. Liczniki Ubuntu dla porównania: `/usr/lib/update-notifier/apt-check` (stderr `wszystkie;bezpieczeństwa`).
4. Dla odroczonych i wstrzymanych — przyczyna z `apt-cache policy` (sekcja 3).
5. Po ostatniej aktualizacji — `needrestart` (osobny skill).
6. Raport: tabela serwer / do aktualizacji / bezpieczeństwo / odroczone / wstrzymane / wiek list.

## 2. „Czy są poprawki bezpieczeństwa?”

1. `LC_ALL=C apt-get -s upgrade | grep '^Inst' | grep -- '-security'` — pakiety ze źródłem `-security`.
2. `/usr/lib/update-notifier/apt-check` — druga liczba to poprawki bezpieczeństwa.
3. Gdy lista jest niepusta po porannym przebiegu automatu: z `sudo` przejrzyj
   `/var/log/unattended-upgrades/unattended-upgrades.log` (ostatnie wiersze `INFO`, `WARNING`, `ERROR`)
   i `sudo journalctl -u unattended-upgrades -b`.
4. Pakiet bezpieczeństwa odroczony przez phasing: w `apt-cache policy` widać `(phased N%)` przy wersji
   z `-updates`, a wersja z `-security` jest już zainstalowana — wtedy luka jest załatana, a nowsza
   wersja to zwykła aktualizacja.

## 3. „Dlaczego ten pakiet się nie aktualizuje?”

| Objaw w `LC_ALL=C apt-cache policy PAKIET` | Przyczyna | Co dalej |
|---|---|---|
| `(phased 20%)` przy kandydacie | stopniowe udostępnianie | czekać; automat dołączy pakiet |
| kandydat równy zainstalowanej | brak nowszej wersji w źródłach | sprawdzić wiek list |
| priorytet `-1` albo nietypowy (`990`, `1001`) | pinning w `/etc/apt/preferences.d/` | pokazać plik właścicielowi |
| pakiet w `apt-mark showhold` | ręczne wstrzymanie | decyzja właściciela (`apt-mark unhold`) |
| w symulacji `kept back` | `upgrade` wymagałby nowych zależności | `apt-get -s dist-upgrade` pokaże, co doszłoby |

Przykład z 09.10.2026: `openssh-server` — zainstalowana `1:10.2p1-2ubuntu3.6` (z `resolute-security`),
kandydat `1:10.2p1-2ubuntu3.7 500 (phased 20%)`; odroczony razem z `openssh-client` i
`openssh-sftp-server`.

## 4. „Co zmieniło się w systemie i kiedy?”

1. Ostatnie transakcje: `apt history-list 2>/dev/null | tail -n 10`.
2. Szczegóły: `apt history-info ID 2>/dev/null` (pełne polecenie, konto `Requested by`, lista zmian).
3. Jeden pakiet w całej historii: `bash $SKILL_DIR/scripts/historia-pakietu.sh PAKIET`.
4. Zestaw z incydentem: czas transakcji porównaj z czasem pierwszego błędu w `journalctl`.
5. Pełny zapis terminala dpkg (pytania, ostrzeżenia postinst): `sudo less /var/log/apt/term.log`.

Na danaco-nexus historia zaczyna się 28.09.2026 (transakcja 0: `apt-get install --no-...` przy
instalacji serwera); 09.10.2026 było 126 transakcji (ID 0–125), z czego 33 wykonał `unattended-upgrade`,
a 93 to wywołania `apt-get` (instalacje i aktualizacje zlecone poza automatem).

## 5. Porównanie wersji między serwerami

```bash
for p in openssh-server openssl caddy; do
  l=$(dpkg-query -W -f='${Version}' "$p" 2>/dev/null || echo brak)
  z=$(ssh -o BatchMode=yes danaco-server "dpkg-query -W -f='\${Version}' $p 2>/dev/null || echo brak")
  printf '%-20s danaco-nexus=%-28s danaco-server=%s\n' "$p" "$l" "$z"
done
```

Różne wersje tego samego pakietu na dwóch serwerach zwykle wynikają z phasing (serwery losują fazy
niezależnie) albo z innego dnia ostatniego przebiegu automatu.

## 6. „Zainstaluj pakiet X”

1. Czy X nie ma już jako programu Danaco (`mcp__danaco-programy__szukaj`, `/danaco-nexus/danaco-programs/bin`).
2. Czy X jest zainstalowany (`apt list --installed X`).
3. Symulacja instalacji (`LC_ALL=C apt-get -s install X`) — lista nowych pakietów.
4. Raport dla właściciela z poleceniem `sudo danaco-zatwierdz-pakiet X` i uzasadnieniem.
5. Instalacji nie wykonujesz; po zatwierdzeniu i poleceniu właściciela instalację prowadzi on albo
   wskazane przez niego konto.

## 7. Sprzątanie zbędnych pakietów

`LC_ALL=C apt-get -s autoremove` pokazuje pakiety do usunięcia (09.10.2026 na danaco-nexus:
`libebml5`, `libmatroska7`). Usunięcie to zmiana systemu; asystent podaje listę i skutki, decyzja należy
do właściciela.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apt` · danaco-id-1215 · plik `references/scenariusze-diagnostyczne.md`
