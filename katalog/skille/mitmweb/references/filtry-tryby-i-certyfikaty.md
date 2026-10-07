---
skill: mitmweb
danaco-id: danaco-id-0073
program: mitmweb
plik: references/filtry-tryby-i-certyfikaty.md
temat: "Język filtrów, tryby pośrednika, zaufanie certyfikatowi CA po obu stronach, diagnoza braku ruchu"
---

# Filtry, tryby i certyfikaty

## Kiedy czytać ten plik

Czytaj go, gdy w panelu `mitmweb` trzeba wybrać przepływy filtrem, gdy klient nie przechodzi przez
pośrednika albo kończy się błędem certyfikatu (kod 60 w `curl`, odpowiedź 502), gdy wybierasz tryb `regular`
albo `reverse` oraz gdy trzeba zdecydować, komu i jak ufać przy HTTPS.

## Język filtrów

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

W wierszu poleceń filtr podajesz jako ostatni argument pozycyjny. Flagi `--filter` i `--view-filter` nie istnieją
w tej wersji.

## Dwa zaufania przy HTTPS

Sprawdzone na lokalnym celu z certyfikatem samopodpisanym:

1. **Klient wobec `mitmweb`.** Pośrednik podaje klientowi certyfikat wystawiony przez własne CA, więc klient
   musi temu CA ufać.
   - `curl --cacert $K/mitmproxy-ca-cert.pem`,
   - Python: zmienne `REQUESTS_CA_BUNDLE` lub `SSL_CERT_FILE`,
   - Node: `NODE_EXTRA_CA_CERTS`.
   Bez zaufania `curl` kończy się kodem 60.
2. **Pośrednik wobec celu.** Cel z certyfikatem samopodpisanym daje `Certificate verify failed: self-signed
   certificate`, a klient dostaje 502. Poprawne rozwiązanie: wskaż CA celu opcją
   `--set ssl_verify_upstream_trusted_ca=cel.crt`. Opcja `--ssl-insecure` wyłącza weryfikację i jest
   dopuszczalna tylko dla własnych celów testowych.

Aplikacje z przypinaniem certyfikatu (pinning) odrzucą CA pośrednika niezależnie od zaufania systemowego.

## Katalog CA

| Element | Wartość |
|---|---|
| nakładka | ustawia `--set confdir=$XDG_CONFIG_HOME/mitmproxy` |
| domyślny `~/.mitmproxy` | niezapisywalny w tej instalacji |
| własny katalog w zadaniu | `--set confdir=KATALOG` |
| `mitmproxy-ca-cert.pem` | certyfikat CA, który ma zaufać klient |
| `mitmproxy-ca.pem` | klucz prywatny CA, nigdy nie kopiuj poza zadanie |

## Tryby

| Tryb | Klient łączy się z | Kiedy |
|---|---|---|
| `regular` (domyślny) | pośrednikiem (`curl -x`, `HTTPS_PROXY`) | klient obsługuje ustawienie proxy |
| `reverse:https://cel:port` | `mitmweb` jak z serwerem | klient nie obsługuje proxy; zmiana adresu bazowego API |
| `upstream:http://proxy:port` | pośrednikiem, który przekazuje do kolejnego proxy | łańcuch pośredników |
| `socks5`, `transparent` | | przypadki specjalne; `transparent` wymaga reguł sieci systemu |

W trybie `reverse` ten sam port przyjmuje HTTP i HTTPS (sprawdzone: oba dają 200). Diagnoza zapytań
frontendu przez odwrotne proxy jest głównym zastosowaniem `mitmweb` z panelem.

## Dlaczego klient nie widzi ruchu przez pośrednika

1. Klient nie ma jawnie ustawionego `-x http://127.0.0.1:PORT`.
2. Port nasłuchu jest zajęty: `ss -ltn | grep PORT`.
3. Klient odrzuca połączenie z powodu niezaufanego CA.
4. Aplikacja używa przypinania certyfikatu.
5. Klient łączy się z portem panelu zamiast z portem pośrednika.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmweb` · danaco-id-0073 · plik `references/filtry-tryby-i-certyfikaty.md`
