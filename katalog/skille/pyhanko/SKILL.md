---
name: pyhanko
description: "Podpisuje PDF podpisem PAdES (B-B, B-T ze znacznikiem czasu, B-LT, B-LTA) kluczem z pliku PKCS#12, PEM albo karty PKCS#11, dodaje widoczne pola podpisu i kolejne podpisy, podpisuje dowolny plik podpisem odłączonym CMS i waliduje podpisy z oceną zmian po podpisaniu (pyHanko 0.37). Używaj zawsze, gdy trzeba podpisać umowę albo ofertę PDF, sprawdzić, czy podpis w PDF jest ważny i czy dokumentu nie zmieniono, dodać znacznik czasu, zaszyfrować PDF hasłem, także gdy użytkownik nie wymienia pyHanko. Ocena podpisu kwalifikowanego według list zaufania UE to dss-webapp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0434
  program: pyhanko
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.37.0"
---

# pyhanko

Podpis chroni bajty pliku. Wszystkie zmiany (numeracja stron, znak wodny, kompresja, PDF/A) rób
przed podpisem; po podpisie wolno już tylko dopisywać przyrostowo kolejne podpisy i znaczniki.
Każde przepisanie pliku (`qpdf`, `gs`, `pdfcpu`, „zapisz jako”) unieważnia podpis.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pyhanko` → nakładka w `/danaco-nexus/danaco-programs/bin` |
| wersja | `pyHanko, version 0.37.0 (CLI 0.5.0)` |
| polecenia | `sign addsig`, `sign validate`, `sign list`, `sign addfields`, `sign timestamp`, `sign ltvfix`, `sign ltaupdate`, `encrypt`, `decrypt`, `stamp` |
| klucze | `addsig … pkcs12` (plik .p12), `pemder` (PEM/DER), `pkcs11` (karta, token) |
| czas | podpis 1,2 s; ze znacznikiem DigiCert 2,3 s |

## Przepisy

### Podpis PAdES z widocznym polem i walidacja

```bash przepis
# opcja-spoza-pomocy: --use-pades — pomoc podpolecenia; # opcja-spoza-pomocy: --field — pomoc podpolecenia; # opcja-spoza-pomocy: --name — pomoc podpolecenia; # opcja-spoza-pomocy: --reason — pomoc podpolecenia; # opcja-spoza-pomocy: --location — pomoc podpolecenia; # opcja-spoza-pomocy: --passfile — pomoc podpolecenia; # opcja-spoza-pomocy: --pretty-print — pomoc podpolecenia; # opcja-spoza-pomocy: --trust — pomoc podpolecenia; # opcja-spoza-pomocy: --trust-replace — pomoc podpolecenia
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
printf '= Umowa\nTreść umowy.\n' > u.typ && typst compile --ignore-system-fonts u.typ umowa.pdf
pyhanko sign addsig --use-pades --field 1/400,40,560,90/PodpisWykonawcy --name "Jan Testowy" \
  --reason "Akceptacja umowy" --location "Warszawa" pkcs12 --passfile haslo.txt umowa.pdf podp.pdf podpis.p12
pyhanko sign validate --pretty-print --trust cert.pem --trust-replace podp.pdf | grep -E 'covers|judged'
# oczekiwane: The signature covers the entire file.
# oczekiwane: The signature is judged VALID.
```

`--field STRONA/X1,Y1,X2,Y2/NAZWA` tworzy widoczne pole (punkty od lewego dolnego rogu, A4 to
595×842); sama nazwa bez współrzędnych daje podpis niewidoczny. Hasło PKCS#12 zawsze z pliku
`--passfile` z prawami 600 — bez niego program pyta na terminalu, a bez terminala kończy się błędem.

### Zmiana pliku po podpisie: INVALID i kod 1

```bash przepis
# opcja-spoza-pomocy: --use-pades — pomoc podpolecenia; # opcja-spoza-pomocy: --field — pomoc podpolecenia; # opcja-spoza-pomocy: --passfile — pomoc podpolecenia; # opcja-spoza-pomocy: --executive-summary — pomoc podpolecenia; # opcja-spoza-pomocy: --trust — pomoc podpolecenia; # opcja-spoza-pomocy: --trust-replace — pomoc podpolecenia
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
printf '= Umowa\nTreść umowy.\n' > u.typ && typst compile --ignore-system-fonts u.typ umowa.pdf
pyhanko sign addsig --use-pades --field Podpis1 pkcs12 --passfile haslo.txt umowa.pdf podp.pdf podpis.p12
python3 -c "d=bytearray(open('podp.pdf','rb').read()); d[d.find(b'stream')+20]^=1; open('zmieniony.pdf','wb').write(d)"
pyhanko sign validate --executive-summary --trust cert.pem --trust-replace podp.pdf
pyhanko sign validate --executive-summary --trust cert.pem --trust-replace zmieniony.pdf || echo "kod=$?"
# oczekiwane: Podpis1:
# oczekiwane: :VALID
# oczekiwane: :INVALID
# oczekiwane: kod=1
```

`--executive-summary` daje wiersz `pole:odcisk SHA-256:VALID|INVALID`, a kod wyjścia 1 przy
nieważnym podpisie — gotowa kontrola w skrypcie.

### Drugi podpis w nowym polu, zajęte pole odrzucone

```bash przepis
# opcja-spoza-pomocy: --use-pades — pomoc podpolecenia; # opcja-spoza-pomocy: --field — pomoc podpolecenia; # opcja-spoza-pomocy: --passfile — pomoc podpolecenia; # opcja-spoza-pomocy: --executive-summary — pomoc podpolecenia; # opcja-spoza-pomocy: --trust — pomoc podpolecenia; # opcja-spoza-pomocy: --trust-replace — pomoc podpolecenia
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
printf '= Umowa\nTreść.\n' > u.typ && typst compile --ignore-system-fonts u.typ umowa.pdf
pyhanko sign addsig --use-pades --field 1/400,40,560,90/PodpisWykonawcy pkcs12 --passfile haslo.txt umowa.pdf w1.pdf podpis.p12
pyhanko sign addsig --use-pades --field 1/40,40,200,90/PodpisZamawiajacego pkcs12 --passfile haslo.txt w1.pdf w2.pdf podpis.p12
pyhanko sign list w2.pdf
pyhanko sign validate --executive-summary --trust cert.pem --trust-replace w2.pdf | grep -c VALID
pyhanko sign addsig --field PodpisWykonawcy pkcs12 --passfile haslo.txt w2.pdf w3.pdf podpis.p12 2>&1 | tail -1 || true
# oczekiwane: PodpisZamawiajacego:FILLED
# oczekiwane: 2
# oczekiwane: appears to be filled already
```

Kolejne podpisy dopisują się przyrostowo i nie unieważniają poprzednich. `--certify` przy pierwszym
podpisie (DocMDP) określa, jakie zmiany są później dopuszczalne.

### Podpis odłączony dowolnego pliku (XML, ZIP)

```bash przepis
# opcja-spoza-pomocy: --detach — pomoc podpolecenia; # opcja-spoza-pomocy: --passfile — pomoc podpolecenia; # opcja-spoza-pomocy: --detached — pomoc podpolecenia; # opcja-spoza-pomocy: --executive-summary — pomoc podpolecenia; # opcja-spoza-pomocy: --trust — pomoc podpolecenia; # opcja-spoza-pomocy: --trust-replace — pomoc podpolecenia
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
printf '<faktura>1</faktura>\n' > f.xml
pyhanko sign addsig --detach pkcs12 --passfile haslo.txt f.xml f.xml.p7s podpis.p12
pyhanko sign validate --detached f.xml.p7s --executive-summary --trust cert.pem --trust-replace f.xml
printf '<faktura>2</faktura>\n' > f.xml
pyhanko sign validate --detached f.xml.p7s --executive-summary --trust cert.pem --trust-replace f.xml 2>&1 || true
# oczekiwane: VALID
# oczekiwane: Error: INVALID
```

To podpis CMS (`.p7s`), nie XAdES — e-faktura i JPK wymagają podpisu XML (signxml w `python-formaty`).

### Znacznik czasu (PAdES B-T)

```bash przepis-bez-uruchomienia
# opcja-spoza-pomocy: --use-pades — pomoc podpolecenia; # opcja-spoza-pomocy: --timestamp-url — pomoc podpolecenia; # opcja-spoza-pomocy: --field — pomoc podpolecenia; # opcja-spoza-pomocy: --passfile — pomoc podpolecenia; # opcja-spoza-pomocy: --pretty-print — pomoc podpolecenia; # opcja-spoza-pomocy: --trust — pomoc podpolecenia
# powód: wymaga sieci do serwera znaczników czasu; sprawdzone ręcznie 10.10.2026 z DigiCert (2,3 s)
pyhanko sign addsig --use-pades --timestamp-url http://timestamp.digicert.com --field Podpis1 \
  pkcs12 --passfile haslo.txt umowa.pdf umowa-bt.pdf podpis.p12
pyhanko sign validate --pretty-print --trust cert.pem umowa-bt.pdf
```

Z `--trust-replace` łańcuch TSA nie ma zaufanego korzenia i wynik to INVALID z ostrzeżeniem
`Failed to build path for … Timestamp Responder`. Waliduj bez `--trust-replace` (podany certyfikat
łączy się z magazynem systemu, ostrzeżenie o przestarzałym zachowaniu jest oczekiwane) albo dodaj
korzeń TSA kolejnym `--trust`.

## Raport walidacji

`--pretty-print` ma cztery sekcje: **Signer info** (kto, czy certyfikat zaufany), **Integrity**
(`cryptographically sound`), **Modifications**, **Bottom line**. Sprawdzone skutki zmian:

| Zmiana po podpisie | Modifications | Wynik |
|---|---|---|
| brak | `The signature covers the entire file.` | VALID |
| przyrostowy komentarz na stronie | `Some modifications may be illegitimate` | INVALID |
| przyrostowa zmiana metadanych | `All modifications relate to signature maintenance` | VALID |
| drugi podpis w nowym polu | `signing and form filling operations` | oba VALID |
| plik przepisany albo zmieniony bajt | — | INVALID |

VALID nie znaczy „plik identyczny” — gdy liczy się pełna nienaruszalność, wymagaj `covers the
entire file` dla ostatniego podpisu. Certyfikat kwalifikowany oceniaj według list zaufania UE
w `dss-webapp`; pyhanko umie je pobrać (`--eutl-territories PL`), ale trwa to długo.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Generic processing error` przy podpisie | brak `--passfile`, brak terminala | `--passfile haslo.txt` |
| INVALID przy własnym certyfikacie | brak `--trust` | `--trust cert.pem --trust-replace` |
| ostrzeżenie o magazynie systemu | `--trust` bez `--trust-replace` | dodaj `--trust-replace`, chyba że jest znacznik TSA |
| `appears to be filled already` | ponowne użycie nazwy pola | nowa nazwa |
| podpis niewidoczny | pole bez współrzędnych | `--field 1/X1,Y1,X2,Y2/NAZWA` |
| INVALID po „drobnej” zmianie | plik przepisany po podpisie | zmiany przed podpisem |

Inne polecenia: `pyhanko encrypt --password HASŁO we.pdf wy.pdf` (AES-256), `pyhanko decrypt
password …`, `pyhanko stamp we.pdf wy.pdf X Y` (pieczęć bez podpisu), `sign ltvfix` (dane OCSP i CRL
do podpisu, poziom LT). Klucze i hasła trzymaj w plikach 600 poza repozytorium.

Kiedy co innego: walidacja według list zaufania UE i raport eIDAS — `dss-webapp`; podpis XML
XAdES — `python-formaty`; podpis w skrypcie Pythona — `python-dokumenty-2`; zmiany PDF przed
podpisem — `qpdf`, `pdfcpu`.

## Pliki paczki

- `scripts/certyfikat-testowy.sh` — sięgnij przy próbach i testach podpisu; tworzy samopodpisany
  `podpis.p12`, `cert.pem` i `haslo.txt` (nigdy do dokumentów klienta).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyhanko` · danaco-id-0434 · plik `SKILL.md`
