---
skill: mitmproxy
danaco-id: danaco-id-0072
program: mitmproxy
plik: references/filtry-tryby-i-certyfikaty.md
temat: "Język filtrów, tryby pośrednika, zaufanie certyfikatowi CA po obu stronach, diagnoza braku ruchu"
---

# Filtry, tryby i certyfikaty

## Kiedy czytać ten plik

Czytaj go, gdy w interfejsie `mitmproxy` albo w wierszu poleceń trzeba wybrać przepływy filtrem, gdy
klient nie przechodzi przez pośrednika albo kończy się błędem certyfikatu (kod 60 w `curl`, odpowiedź 502),
gdy wybierasz tryb `regular` albo `reverse` oraz gdy trzeba zdecydować, komu i jak ufać przy HTTPS.

## Język filtrów

Filtr służy do wyboru przepływów w widoku i w zapisie. W wierszu poleceń podajesz go jako ostatni argument
pozycyjny. Flagi `--filter` i `--view-filter` nie istnieją w tej wersji, mimo podpowiedzi w komunikacie błędu.

| Operator | Dopasowuje |
|---|---|
| `~u wzorzec` | adres URL (wyrażenie regularne) |
| `~d domena` | domena docelowa |
| `~m metoda` | metoda HTTP |
| `~c kod` | kod odpowiedzi |
| `~h`, `~hq`, `~hs` | nagłówki: wszystkie, żądania, odpowiedzi |
| `~b`, `~bq`, `~bs` | treść: wszystkie, żądania, odpowiedzi |
| `~t wzorzec` | typ treści |
| `~q` | żądanie bez odpowiedzi |
| `~s` | odpowiedź |
| `~a` | zasób |
| `~e` | błąd |
| `~all` | wszystkie przepływy |

Łączenie: `&` (i), `|` (lub), `!` (negacja), nawiasy do grupowania.

```text
"~m POST & ~c 500"
"~u api/klienci & ~m GET | ~u api/produkty & ~m GET"
```

## Dwa zaufania przy HTTPS

Sprawdzone na lokalnym celu z certyfikatem samopodpisanym:

1. **Klient wobec `mitmproxy`.** Pośrednik podaje klientowi certyfikat wystawiony przez własne CA, więc klient
   musi temu CA ufać.
   - `curl --cacert $K/mitmproxy-ca-cert.pem`,
   - Python: zmienne `REQUESTS_CA_BUNDLE` lub `SSL_CERT_FILE`,
   - Node: `NODE_EXTRA_CA_CERTS`.
   Bez zaufania `curl` kończy się kodem 60. To zachowanie poprawne: tak wygląda wykrycie podsłuchu.
2. **Pośrednik wobec celu.** Cel z certyfikatem samopodpisanym daje `Certificate verify failed: self-signed
   certificate`, a klient dostaje 502. Poprawne rozwiązanie: wskaż CA celu opcją
   `--set ssl_verify_upstream_trusted_ca=cel.crt`. Opcja `--ssl-insecure` wyłącza weryfikację i jest
   dopuszczalna tylko dla własnych celów testowych.

Aplikacje z przypinaniem certyfikatu (pinning) odrzucą CA pośrednika niezależnie od zaufania systemowego.
To nie jest błąd konfiguracji.

## Katalog CA

| Element | Wartość |
|---|---|
| certyfikat CA w konfiguracji konta | `~/.config/mitmproxy` (według opisu w rejestrze) |
| nakładka | ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy` |
| domyślny `~/.mitmproxy` | niezapisywalny w tej instalacji |
| własny katalog w zadaniu | `--set confdir=KATALOG` |
| `mitmproxy-ca-cert.pem` | certyfikat CA, który ma zaufać klient |
| `mitmproxy-ca.pem` | klucz prywatny CA, nigdy nie kopiuj poza zadanie |

Klucz pozwala podszyć się pod dowolną stronę wobec klienta, który ufa temu CA. Nie instaluj tego CA jako
zaufanego w systemie.

## Tryby

| Tryb | Klient łączy się z | Kiedy |
|---|---|---|
| `regular` (domyślny) | pośrednikiem (`curl -x`, `HTTPS_PROXY`) | klient obsługuje ustawienie proxy |
| `reverse:https://cel:port` | `mitmproxy` jak z serwerem | klient nie obsługuje proxy; zmiana adresu bazowego API |
| `upstream:http://proxy:port` | pośrednikiem, który przekazuje do kolejnego proxy | łańcuch pośredników |
| `socks5`, `transparent` | | przypadki specjalne; `transparent` wymaga reguł sieci systemu |

W trybie `reverse` ten sam port przyjmuje HTTP i HTTPS (sprawdzone: oba dają 200). Przykład z rejestru:
`mitmproxy --mode reverse:http://127.0.0.1:3000 -p 8080 -w ruch.mitm`.

## Dlaczego klient nie widzi ruchu przez pośrednika

1. Klient nie ma jawnie ustawionego `-x http://127.0.0.1:PORT`. Poza trybem `transparent` pośrednik nie
   przechwytuje ruchu systemowego.
2. Port nasłuchu jest zajęty. Sprawdź przed startem: `ss -ltn | grep PORT`.
3. Klient odrzuca połączenie z powodu niezaufanego CA, zamiast pokazać „brak ruchu”. Sprawdź kod 60.
4. Aplikacja używa przypinania certyfikatu.

## Bezpieczna praca

- Nasłuch tylko na `127.0.0.1` (`--listen-host 127.0.0.1`).
- Ruch tylko własny i cele lokalne.
- Nagrania zawierają dane logowania. Chroń pliki i usuń je po pracy.
- Każdy uruchomiony proces zatrzymaj po PID.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmproxy` · danaco-id-0072 · plik `references/filtry-tryby-i-certyfikaty.md`
