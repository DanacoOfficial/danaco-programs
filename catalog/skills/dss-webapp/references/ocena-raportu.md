---
skill: dss-webapp
danaco-id: danaco-id-0395
program: dss-webapp
plik: references/ocena-raportu.md
temat: "Ocena raportu walidacji EU DSS: Indication, SignatureLevel, poziomy PAdES B/T/LT/LTA, zakres podpisu, decyzja dla klienta"
---

# Ocena raportu walidacji EU DSS

## Kiedy czytać ten plik

Sięgnij tu, gdy raport walidacji jest gotowy i trzeba go ocenić albo opisać klientowi: co znaczy
INDETERMINATE, czy podpis jest kwalifikowany, czy dokument zmieniono po podpisie, jak długo podpis da
się zweryfikować.

## Trzy wymiary podpisu

Raport podaje każdy wymiar osobno; ocena wymaga wszystkich trzech.

| Wymiar | Pole w SimpleReport | Wartości | Pytanie |
|---|---|---|---|
| wynik walidacji | `Indication` / `SubIndication` | TOTAL_PASSED, INDETERMINATE, TOTAL_FAILED | czy podpis jest technicznie ważny |
| kwalifikacja prawna | `SignatureLevel` | QESig, QESeal, AdESig-QC, AdESig, N/A | czy to podpis kwalifikowany (skutek podpisu własnoręcznego, art. 25 eIDAS) |
| poziom formatu | `SignatureFormat` | PAdES-BASELINE-B, -T, -LT, -LTA | jak długo da się go zweryfikować |

## Indication

- `TOTAL_PASSED` — podpis matematycznie poprawny, łańcuch do zaufanego punktu, certyfikat ważny
  w chwili podpisu, polityka spełniona.
- `TOTAL_FAILED` — dowód, że podpis jest zły: `HASH_FAILURE` (dokument zmieniony po podpisie,
  komunikat „The reference data object is not intact!”), `SIG_CRYPTO_FAILURE` (podpis nie pasuje do
  klucza), `REVOKED` (certyfikat unieważniony przed podpisem).
- `INDETERMINATE` — brak danych do rozstrzygnięcia, nie „podpis zły”:
  `NO_CERTIFICATE_CHAIN_FOUND` (wystawca spoza list zaufania: certyfikat firmowy, testowy, spoza UE),
  `TRY_LATER`, `REVOCATION_OUT_OF_BOUNDS_NO_POE` (brak aktualnego OCSP lub CRL),
  `OUT_OF_BOUNDS_NO_POE` (certyfikat wygasł, brak znacznika czasu sprzed wygaśnięcia),
  `SIGNED_DATA_NOT_FOUND` (podpis odłączony bez oryginału).

## Poziomy formatu

- **B** — podpis z certyfikatem; czas deklaruje podpisujący.
- **T** — plus znacznik czasu z TSA, dowód istnienia podpisu w danej chwili.
- **LT** — plus dane do walidacji (łańcuch, OCSP, CRL) w pliku; weryfikowalny po wygaśnięciu
  certyfikatu.
- **LTA** — plus odnawialny znacznik archiwalny.

Dokument na lata (umowa, uchwała) powinien mieć co najmniej LT; B wystarcza w bieżącym obiegu.

## Zakres podpisu

`SignatureScope` w PAdES: `Full PDF` — podpis obejmuje cały plik; `Partial PDF` — po podpisie
dopisano coś przyrostowo. Kolejne podpisy i znaczniki czasu to poprawny przypadek `Partial`; nowa
treść strony dopisana po podpisie nie jest podpisana.

## Decyzja dla klienta

| Wynik | Ocena |
|---|---|
| TOTAL_PASSED + QESig + Full PDF | podpis kwalifikowany, ważny, obejmuje cały dokument |
| TOTAL_PASSED + AdESig-QC lub AdESig | ważny, ale niekwalifikowany — skuteczny tam, gdzie forma elektroniczna nie jest wymagana z mocy prawa |
| TOTAL_PASSED + Partial PDF z treścią dopisaną później | ważny tylko dla wersji sprzed dopisku — porównaj wersje |
| INDETERMINATE / NO_CERTIFICATE_CHAIN_FOUND | wystawca spoza list UE — niekwalifikowany; ustal, czy strony umówiły się na taki podpis |
| INDETERMINATE / brak OCSP, NO_POE | powtórz później; przy wygasłym certyfikacie i formacie B nie da się wykazać czasu podpisu |
| TOTAL_FAILED / HASH_FAILURE | dokument zmieniony po podpisaniu — nie akceptować |
| TOTAL_FAILED / REVOKED | certyfikat unieważniony — nie akceptować |

W raporcie dla klienta podaj: nazwę pliku, podpisującego (`SignedBy`), czas podpisu i czy potwierdza
go znacznik (format T lub wyższy), trzy wymiary, datę walidacji i datę wydania LOTL z `/tl-info`.
Pełny `DetailedReport` zachowaj obok.

Częsty błąd: „certyfikat jest dziś ważny, więc podpis jest ważny”. Podpis ocenia się na chwilę
złożenia. Podpis zaufany (Profil Zaufany) i podpis osobisty (e-dowód) to podpisy krajowe, nie
kwalifikowane w rozumieniu eIDAS — DSS nie pokaże dla nich QESig.

## Podpis odłączony i zwykły CMS

Podpis `.p7s` z `openssl cms -sign` bez oryginału daje `SIGNED_DATA_NOT_FOUND`; z oryginałem
(trzeci argument `waliduj.sh`) — `NO_CERTIFICATE_CHAIN_FOUND` i format `CMS-NOT-ETSI`. Zwykły CMS nie
jest podpisem zaawansowanym CAdES (brak atrybutu signing-certificate).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dss-webapp` · danaco-id-0395 · plik `references/ocena-raportu.md`
