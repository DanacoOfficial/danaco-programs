---
name: dss-webapp
description: "EU DSS (Digital Signature Services) 6.5 — oficjalna aplikacja demonstracyjna Komisji Europejskiej do tworzenia i walidacji podpisów elektronicznych (XAdES, PAdES, CAdES, JAdES, ASiC) z listami zaufania UE, uruchamiana jako własna, tymczasowa instancja Apache Tomcat 11 (interfejs webowy formularzowy + usługi SOAP z pełnym WSDL pod `/services/soap/...`). To NIE jest zwykłe polecenie CLI — to pełnoprawna aplikacja webowa, którą trzeba jawnie uruchomić (`start`) i zatrzymać (`stop`) w ramach jednego zadania agenta. Sięgaj po ten skill, gdy trzeba zwalidować podpis kwalifikowany albo plik `.xades`/`.pades`/`.asice` względem prawdziwych list zaufania UE, sprawdzić strukturę/ważność certyfikatu, albo zademonstrować klientowi proces walidacji zgodny z eIDAS — i gdy trzeba zrozumieć, jak bezpiecznie uruchomić, odpytać i posprzątać po takiej tymczasowej instancji webowej w piaskownicy agenta."
license: "Rdzeń biblioteki DSS (dss-*.jar) — LGPLv3 (bezpieczne do osadzenia we własnej, także zamkniętej aplikacji klienta, z zachowaniem warunków LGPL dotyczących możliwości podmiany biblioteki). Sama aplikacja demonstracyjna (ten pakiet, dss-demo-webapp) — GPLv3 (silniejszy copyleft; dotyczy dystrybucji zmodyfikowanego kodu samej aplikacji demo, nie samego jej uruchamiania/używania jako narzędzia). Zależności trzecie w pakiecie: Apache License 2.0, MIT (w tym Bouncy Castle), Mozilla Public License 1.1 — zgodnie z plikami w katalogu `license/` dystrybucji."
---

# dss-webapp — walidacja podpisów elektronicznych (eIDAS) przez EU DSS

EU DSS to referencyjny silnik Komisji Europejskiej do podpisów XAdES, PAdES, CAdES, JAdES i ASiC,
walidujący je względem unijnych list zaufania (LOTL i 31 list krajowych). Uruchomienie serwera to
minuta pracy; trudniejsze jest **przeczytanie raportu**: co znaczy INDETERMINATE, czym różni się
„podpis kwalifikowany” od „zaawansowanego”, kiedy podpis jest ważny, a kiedy tylko nienaruszony.
Ten skill uczy obu rzeczy.

Sprawdzone 02.10.2026 na danaco-nexus (port 11100): start 12 s, listy zaufania pobrane po ok. 2 s
od startu (63 × TOTAL_PASSED na `/tl-info`, LOTL z 24.09.2026), walidacja PDF przez REST 0,35 s,
`stop` 1,1 s, instancja na dysku 1,3 GB.

## 1. Pojęcia, bez których raportu nie da się ocenić

**Trzy wymiary podpisu** (raport podaje każdy osobno):

| Wymiar | Pole w SimpleReport | Wartości | Pytanie, na które odpowiada |
|---|---|---|---|
| Wynik walidacji | `Indication` / `SubIndication` | TOTAL_PASSED, INDETERMINATE, TOTAL_FAILED | czy podpis jest technicznie ważny teraz |
| Kwalifikacja prawna | `SignatureLevel` | QESig, QESeal, AdESig-QC, AdESig, N/A… | czy to podpis kwalifikowany (równoważny własnoręcznemu, art. 25 eIDAS) |
| Poziom formatu | `SignatureFormat` | PAdES-BASELINE-B / -T / -LT / -LTA | jak długo da się go zweryfikować |

**Indication:**
- `TOTAL_PASSED` — podpis matematycznie poprawny, łańcuch do zaufanego punktu, certyfikat ważny
  w chwili podpisu, polityka spełniona.
- `TOTAL_FAILED` — dowód, że podpis jest zły. Najważniejsze subindykacje: `HASH_FAILURE`
  (dokument zmieniony po podpisie), `SIG_CRYPTO_FAILURE` (podpis nie pasuje do klucza), `REVOKED`
  (certyfikat unieważniony przed podpisem).
- `INDETERMINATE` — brak danych do rozstrzygnięcia, **nie** „podpis zły”. Najczęstsze:
  `NO_CERTIFICATE_CHAIN_FOUND` (wystawca spoza list zaufania — np. certyfikat firmowy, testowy,
  spoza UE), `TRY_LATER`/`REVOCATION_OUT_OF_BOUNDS_NO_POE` (brak aktualnego OCSP/CRL),
  `OUT_OF_BOUNDS_NO_POE` (certyfikat wygasł, a brak znacznika czasu dowodzącego, że podpis powstał
  wcześniej), `NO_POE`.

**Poziomy formatu (baseline):**
- **B** — sam podpis z certyfikatem. Czas podpisu deklaruje podpisujący (można go podać dowolnie).
- **T** — plus znacznik czasu z TSA: dowód, że podpis istniał w danej chwili.
- **LT** — plus dane do walidacji (łańcuch, OCSP/CRL) w pliku — da się zweryfikować po wygaśnięciu
  certyfikatu i wyłączeniu OCSP.
- **LTA** — plus znacznik archiwalny, odnawialny — do archiwów długoterminowych (umowy, akty).
Dokument podpisany na lata (umowa, uchwała) powinien mieć co najmniej **LT**; B wystarcza na bieżący obieg.

**Zakres podpisu (`SignatureScope`)** w PAdES: `Full PDF` — podpis obejmuje cały plik; `Partial PDF`
— po podpisie dopisano coś do pliku (aktualizacja przyrostowa). Sprawdzone: plik podpisany i z
dopisanym jednym wierszem na końcu wciąż daje tę samą Indication, ale zakres zmienia się na
`Partial PDF` — **to, co dopisano, nie jest podpisane**. Kolejne podpisy i znaczniki są poprawnym
przypadkiem `Partial`; nowa treść strony — nie.

## 2. Cykl życia instancji

```bash
I=$TMPDIR/dss-inst                                # katalog instancji (tworzony przy pierwszym starcie)
nice -n 19 ionice -c3 dss-webapp "$I" start 11100  # w tle; port wpisywany do server.xml TYLKO przy tworzeniu katalogu
for i in $(seq 60); do curl -s -m 2 -o /dev/null -w '%{http_code}' http://127.0.0.1:11100/ | grep -q 200 && break; sleep 3; done
# … praca …
dss-webapp "$I" stop 11100                          # catalina.sh stop 20 -force
ss -ltn | /usr/bin/grep ':11100 '                   # pusto = zatrzymany
rm -r "$I"                                          # 1,3 GB — zawsze usuń (trafia do kosza)
```

- Nasłuch tylko `127.0.0.1`, port zarządzania wyłączony — nakładka ustawia to sama.
- **Port zmienia się tylko przy pierwszym utworzeniu katalogu.** Ponowny `start` z innym portem na
  istniejącym katalogu nasłuchuje na starym — przy zmianie portu usuń katalog instancji.
- `start` kończy się od razu napisem `Tomcat started.`; aplikacja odpowiada po ok. 12 s na wolnym
  serwerze, dłużej pod obciążeniem. Nie ponawiaj `start` przed sprawdzeniem `ss -ltn` — druga
  instancja na tym samym katalogu skończy się konfliktem portu.
- Gdy `stop` nie zadziała: PID z `$I/tomcat.pid`, `kill PID` (nie `pkill -f`).
- Instancji nie zwracaj jako wyniku zadania — kopiuj tylko raporty.

## 3. Walidacja przez REST (najprostsza droga)

Wszystkie usługi: `http://127.0.0.1:PORT/services/` — 12 REST (`/services/rest/…`) i ich
bliźniaki SOAP (`/services/soap/…`), każda z OpenAPI (`…/openapi.json`) lub WSDL. Walidacja
podpisu: `POST /services/rest/validation/validateSignature`, JSON z dokumentem w base64.

Gotowe skrypty (`references/`):
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/dss-webapp/references
$R/waliduj.sh umowa.pdf 11100 > raport.json         # JSON: SimpleReport, DetailedReport, DiagnosticData
jq -r -f $R/podsumuj.jq raport.json                  # jeden wiersz na podpis + błędy
```

Wyniki sprawdzone 02.10.2026 (certyfikat samopodpisany „Jan Testowy”, podpisy `pyhanko`):

| Plik | Wynik `podsumuj.jq` |
|---|---|
| PDF bez podpisu | `podpisow: 0` |
| PAdES-B | `INDETERMINATE/NO_CERTIFICATE_CHAIN_FOUND`, poziom N/A, format PAdES-BASELINE-B, zakres Full PDF |
| PAdES-T (TSA DigiCert) | jak wyżej, format PAdES-BASELINE-T |
| PAdES-B z 1 bajtem zmienionym w treści | **`TOTAL_FAILED/HASH_FAILURE`** + „The reference data object is not intact!” |
| PAdES-B z dopisanym wierszem po podpisie | INDETERMINATE, zakres **Partial PDF** |

Podpis odłączony (`.p7s`, `.xades` obok pliku): pole `originalDocuments` w JSON musi zawierać plik
źródłowy (`[{"bytes":"<base64>","name":"umowa.txt"}]`). Sprawdzone: `.p7s` z `openssl cms -sign` bez
oryginału → `INDETERMINATE/SIGNED_DATA_NOT_FOUND` („The reference data object has not been found!”),
z oryginałem → `NO_CERTIFICATE_CHAIN_FOUND`, zakres `umowa.txt`. Format takiego podpisu to
`CMS-NOT-ETSI` — zwykły CMS z OpenSSL nie jest podpisem zaawansowanym CAdES (brak atrybutu
signing-certificate); do CAdES użyj `pyhanko … --detach` lub DSS.

Formularz webowy (`/validation`) wymaga tokenu `_csrf` z sesji i pola `validationLevel`
(`<select>`, domyślnie `ARCHIVAL_DATA`; brak pola → HTTP 500 „The validation level is missing”).
Do automatyzacji używaj REST — bez CSRF i bez parsowania HTML.

## 4. Przepis — ocena podpisanej umowy od kontrahenta

1. Start instancji (sekcja 2), sprawdź listy zaufania: `curl -s http://127.0.0.1:11100/tl-info | grep -c TOTAL_PASSED` > 0.
   Puste listy lub `Cannot retrieve data from url [https://ec.europa.eu/tools/lotl/eu-lotl.xml]` w
   `$I/logs/catalina.out` przy kolejnych próbach = brak sieci; wynik będzie INDETERMINATE dla każdego
   podpisu kwalifikowanego — nie wysyłaj go klientowi jako oceny.
2. `waliduj.sh umowa.pdf 11100 | tee raport.json | jq -r -f podsumuj.jq`.
3. Decyzja według tabeli:

| Wynik | Ocena dla klienta |
|---|---|
| TOTAL_PASSED + QESig + Full PDF | podpis kwalifikowany, ważny, obejmuje cały dokument — skutek jak podpis własnoręczny |
| TOTAL_PASSED + AdESig-QC / AdESig | podpis ważny, ale **nie kwalifikowany** — skuteczny tam, gdzie forma elektroniczna nie jest wymagana z mocy prawa |
| TOTAL_PASSED + Partial PDF (z treścią dopisaną po podpisie) | podpis ważny tylko dla wersji sprzed dopisku — porównaj wersje (np. `pyhanko sign validate --pretty-print`, `qpdf --show-npages`, wyciąg rewizji) |
| INDETERMINATE / NO_CERTIFICATE_CHAIN_FOUND | wystawca spoza list UE (podpis firmowy, testowy, zagraniczny) — nie kwalifikowany; ustal, czy strony umówiły się na taki podpis |
| INDETERMINATE / brak OCSP, NO_POE | powtórz później; jeśli certyfikat wygasł, a podpis jest B (bez znacznika czasu) — nie da się wykazać, że podpisano w czasie ważności |
| TOTAL_FAILED / HASH_FAILURE | dokument zmieniony po podpisaniu — **nie akceptować** |
| TOTAL_FAILED / REVOKED | certyfikat unieważniony — nie akceptować |

4. Do raportu dla klienta: nazwa pliku, podpisujący (`SignedBy`), czas podpisu i czy jest
   potwierdzony znacznikiem (format -T lub wyższy), wszystkie trzy wymiary z sekcji 1, data i godzina
   walidacji, wersja LOTL (Issue Date z `/tl-info`). Pełny raport ETSI zachowaj obok (`DetailedReport`).
5. `stop`, `rm -r` instancji.

**Częsty błąd oceny:** „certyfikat jest ważny, więc podpis jest ważny”. Podpis ocenia się na chwilę
złożenia (z dowodem czasu), certyfikat — na chwilę podpisu, nie dzisiejszą. I odwrotnie:
podpis zaufany (Profil Zaufany) i podpis osobisty (e-dowód) to podpisy krajowe, nie kwalifikowane
w rozumieniu eIDAS — DSS nie pokaże dla nich QESig; ich ważność sprawdza usługa weryfikacji na gov.pl
(nie sprawdzone na serwerze — brak próbki).

## 5. Pozostałe usługi

| Usługa REST | Do czego |
|---|---|
| `certificate-validation` | ocena samego certyfikatu (łańcuch, kwalifikacja, OCSP/CRL); wejście: certyfikat w base64 |
| `timestamp-service` | znacznik czasu dokumentu (demo — TSA testowe, nie kwalifikowane) |
| `signature/one-document` | budowa podpisu w dwóch krokach (`getDataToSign` → podpis skrótu zewnętrznie → `signDocument`) |
| `server-signing` | podpisywanie kluczem po stronie serwera (`/keys` — jeden testowy alias `certificate`) |

Podpisy z instancji demo są testowe (nie kwalifikowane) — do podpisywania dokumentów klienta służy
jego własny środek (karta, chmura QTSP). Lokalny podpis PDF do testów: `pyhanko sign addsig --use-pades
[--timestamp-url http://timestamp.digicert.com] pkcs12 plik.pdf wynik.pdf klucz.p12` (sprawdzone).

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każdy podpis kwalifikowany INDETERMINATE | listy zaufania niepobrane (brak sieci, za wcześnie) | `/tl-info`, log `catalina.out`; odczekaj, sprawdź ponownie |
| HTTP 500 „validation level is missing” | formularz bez pola `<select>` | REST zamiast formularza |
| `SIGNED_DATA_NOT_FOUND` | podpis odłączony bez oryginału | `originalDocuments` w żądaniu |
| instancja odpowiada na innym porcie niż podany | katalog utworzony wcześniej z innym portem | nowy katalog instancji |
| `/lote-info` „Nothing to display” | to lista podmiotów zaufanych (LoTE), nie listy zaufania | stan TL sprawdzaj na `/tl-info` |
| dysk zapełniony | instancje 1,3 GB nieusunięte | `rm -r` po każdym `stop` |

## 7. Łączenie z innymi programami

- `pyhanko` — podpisy testowe i szybka walidacja lokalna bez list UE (`pyhanko sign validate`).
- `verapdf` — zgodność PDF/A dokumentu przed podpisem (podpis PAdES na PDF/A do archiwum).
- `qpdf --check`, `pdfinfo` — integralność pliku przed walidacją.
- `openssl x509 -in cert.pem -noout -text` — podgląd certyfikatu (bez oceny kwalifikacji).
- Raport dla klienta: `jq` → Markdown → `pandoc`/`weasyprint`.
- Integracja trwała w systemie klienta: biblioteki `dss-*.jar` (LGPL) zamiast tej aplikacji demo (GPL).

Rekonesans nieznanej aplikacji Java bez uruchamiania: `unzip ROOT.war 'WEB-INF/classes/…/*.class'`
i `javap -v … | grep -A3 RequestMapping` ujawnia ścieżki kontrolerów Spring (tak ustalono np.
`/server-sign`, `/pivot-changes/{lotlId}`).

## 8. Licencja

Rdzeń DSS (`dss-*.jar`) — LGPLv3: wolno osadzić w zamkniętej aplikacji klienta przy zachowaniu
możliwości podmiany biblioteki. Aplikacja demonstracyjna — GPLv3 (dotyczy dystrybucji jej
zmodyfikowanego kodu, nie raportów wytworzonych za jej pomocą). Zależności: Apache-2.0, MIT
(Bouncy Castle), MPL-1.1 — `license/` w `/danaco-nexus/danaco-programs/dokumenty/eu-dss/program/dss-demo-bundle-6.5`.
