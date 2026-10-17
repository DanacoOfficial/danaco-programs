---
skill: xfreerdp3
danaco-id: danaco-id-0371
program: xfreerdp3
plik: references/diagnostyka.md
temat: "Diagnoza połączeń RDP: kody wyjścia zaobserwowane na serwerze, kolejność kontroli, certyfikaty, dziennik"
---

# xfreerdp3: diagnoza połączenia

Kiedy czytać ten plik: gdy logowanie albo sesja RDP się nie udaje i trzeba ustalić, czy winna jest
sieć, usługa pod portem, zabezpieczenia, certyfikat czy dane logowania.

## Kody wyjścia zaobserwowane 10.10.2026

| Kod | Komunikat w dzienniku | Znaczenie |
|---|---|---|
| 0 | — | logowanie (`+auth-only`) albo sesja zakończone poprawnie |
| 22 | `can not be used in combination with other arguments` | `/args-from` razem z innym argumentem |
| 24 | pomoc `xfreerdp3 /?` | `/from-stdin:force` z pustym wejściem |
| 133 | `ERRCONNECT_SECURITY_NEGO_CONNECT_FAILED` | TCP działa, uzgodnienie zabezpieczeń nie — usługa nie jest RDP albo inny tryb `/sec` |
| 136 | `failed to open display`, `ERRCONNECT_PRE_CONNECT_FAILED` | pełna sesja bez ekranu |
| 136 | `auth-only, but no password set` | `+auth-only` bez hasła |
| 141 | `ERRCONNECT_CONNECT_FAILED` | brak połączenia TCP (port zamknięty, zła nazwa, zapora); z `/timeout:3000` na adresie bez odpowiedzi po ok. 4 s |

Błędne hasło i zablokowane konto dają inne kody — na serwerze nie było serwera RDP, by je sprawdzić.
Odczytuj wtedy wiersze `ERRCONNECT_…` i `freerdp_…` z dziennika (`/log-level:INFO` albo `DEBUG`):
`ERRCONNECT_LOGON_FAILURE`, `ERRCONNECT_ACCOUNT_LOCKED_OUT`, `ERRCONNECT_PASSWORD_EXPIRED`.

## Kolejność kontroli

1. Nazwa i port: `getent hosts serwer`, `nc -vz -w3 serwer 3389` (albo `+auth-only /timeout:3000`) —
   kod 141 kończy diagnozę na sieci.
2. Usługa pod portem: kod 133 — pod portem nie ma RDP, pośrednik przecina ruch albo serwer chce
   `/sec:tls`; spróbuj `/sec:tls`, potem `/sec:rdp`.
3. Certyfikat: zmieniony odcisk przy `/cert:tofu` zatrzymuje połączenie — upewnij się u klienta, że
   serwer zmienił certyfikat, zanim usuniesz zapisany wpis w `~/.config/freerdp`.
4. Logowanie: `scripts/rdp-logowanie.sh` z `RDP_DZIENNIK=plik` — komunikat o haśle lub koncie.
5. Sesja: dopiero gdy `+auth-only` daje 0, otwieraj pełną sesję na Xvfb.

## Tunel do serwera w sieci klienta

```bash
ssh -N -L 13389:serwer-rdp.lan:3389 posrednik-klienta & TUNEL=$!
RDP_HASLO_PLIK=haslo.txt bash "$SKILL_DIR/scripts/rdp-logowanie.sh" 127.0.0.1:13389 jan FIRMA
kill "$TUNEL"
```

Port lokalny bierz z `scripts/wolny-port.py`, gdy 13389 jest zajęty przez innego agenta.

## Dziennik

FreeRDP pisze na stderr wiersze `[czas] [pid:wątek] [POZIOM][moduł] - [funkcja]: treść`. Najważniejsze
moduły: `com.freerdp.core` (połączenie, uzgodnienie), `com.freerdp.core.nla` (logowanie),
`com.freerdp.crypto` (certyfikat), `com.freerdp.client.x11` (ekran). Hasło nie trafia do dziennika,
ale `/p:` trafia do listy procesów — dlatego `/args-from`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xfreerdp3` · danaco-id-0371 · plik `references/diagnostyka.md`
