---
skill: mitmdump
danaco-id: danaco-id-0071
program: mitmdump
plik: references/tryby-i-certyfikaty.md
temat: "Tryby pośrednika (regular, reverse, upstream), zaufanie certyfikatowi CA po obu stronach, diagnoza braku ruchu"
---

# Tryby pośrednika i certyfikaty

## Kiedy czytać ten plik

Czytaj go, gdy klient nie przechodzi przez `mitmdump` albo kończy się błędem certyfikatu (kod 60 w
`curl`, odpowiedź 502), gdy wybierasz tryb (`regular` czy `reverse`) albo gdy trzeba zdecydować, komu i
jak ufać przy przechwytywaniu HTTPS.

## Dwa zaufania przy HTTPS

Sprawdzone na lokalnym celu z certyfikatem samopodpisanym:

1. **Klient wobec `mitmdump`.** `mitmdump` podaje klientowi certyfikat wystawiony przez własne CA. Klient
   musi temu CA ufać.
   - `curl --cacert $K/mitmproxy-ca-cert.pem`,
   - Python: zmienne `REQUESTS_CA_BUNDLE` lub `SSL_CERT_FILE`,
   - Node: `NODE_EXTRA_CA_CERTS`.
   Bez zaufania `curl` kończy się kodem 60 (certyfikat niezaufany). To zachowanie poprawne: tak wygląda
   wykrycie podsłuchu.
2. **`mitmdump` wobec celu.** `mitmdump` weryfikuje certyfikat serwera docelowego. Cel z certyfikatem
   samopodpisanym daje `Certificate verify failed: self-signed certificate`, a klient dostaje 502.
   Poprawne rozwiązanie: wskaż CA celu opcją `--set ssl_verify_upstream_trusted_ca=cel.crt` (wynik 200).
   Opcja `--ssl-insecure` wyłącza weryfikację i jest dopuszczalna tylko dla własnych celów testowych.

Aplikacje z przypinaniem certyfikatu (pinning) odrzucą CA `mitmdump` niezależnie od zaufania systemowego.
To nie jest błąd konfiguracji.

## Katalog CA

| Element | Wartość |
|---|---|
| nakładka | ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy` |
| domyślny `~/.mitmproxy` | niezapisywalny w tej instalacji |
| własny katalog w zadaniu | `--set confdir=KATALOG` |
| `mitmproxy-ca-cert.pem` | certyfikat CA, który ma zaufać klient |
| `mitmproxy-ca.pem` | klucz prywatny CA, nigdy nie kopiuj poza zadanie |

Pliki CA powstają przy pierwszym starcie. Nie instaluj tego CA jako zaufanego w systemie: klucz pozwala
podszyć się pod dowolną stronę wobec klienta, który mu ufa.

## Tryby

| Tryb | Klient łączy się z | Kiedy |
|---|---|---|
| `regular` (domyślny) | pośrednikiem (`curl -x`, `HTTPS_PROXY`) | klient obsługuje ustawienie proxy |
| `reverse:https://cel:port` | `mitmdump` jak z serwerem | klient nie obsługuje proxy; zmiana adresu bazowego API |
| `upstream:http://proxy:port` | pośrednikiem, który przekazuje do kolejnego proxy | łańcuch pośredników |
| `socks5`, `transparent` | | przypadki specjalne; `transparent` wymaga reguł sieci systemu |

W trybie `reverse` ten sam port przyjmuje HTTP i HTTPS (sprawdzone: oba dają 200). W aplikacji zmieniasz
tylko adres bazowy API na adres `mitmdump`. Dla pracy dłuższej niż jednorazowa diagnoza pamiętaj, że
pośrednik jest dodatkowym punktem awarii między klientem a serwerem.

## Dlaczego klient nie widzi ruchu przez pośrednika

1. Klient nie ma jawnie ustawionego `-x http://127.0.0.1:PORT`. Poza trybem `transparent` `mitmdump`
   nie przechwytuje automatycznie ruchu systemowego.
2. Port nasłuchu jest zajęty. Sprawdź przed startem: `ss -ltn | grep PORT`.
3. Klient odrzuca połączenie z powodu niezaufanego CA, zamiast pokazać „brak ruchu”. Sprawdź kod 60.
4. Aplikacja używa przypinania certyfikatu.

## Bezpieczna praca

- Nasłuch tylko na `127.0.0.1` (`--listen-host 127.0.0.1`). Domyślnie `mitmdump` nasłuchuje na wszystkich
  interfejsach, a otwarty pośrednik to furtka.
- Ruch tylko własny i cele lokalne. Przechwytywanie cudzego ruchu bez zgody jest niedopuszczalne.
- Każdy uruchomiony proces zatrzymaj po PID (`ss -ltnp | grep :PORT` wskaże proces).
- Nie zostawiaj `mitmdump` uruchomionego na stałe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmdump` · danaco-id-0071 · plik `references/tryby-i-certyfikaty.md`
