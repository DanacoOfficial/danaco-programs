---
name: dss-webapp
description: "Uruchamia tymczasową instancję EU DSS 6.5 (Komisja Europejska, Tomcat 11 na 127.0.0.1) i waliduje podpisy elektroniczne PAdES, XAdES, CAdES, JAdES i ASiC według list zaufania UE przez REST, z raportem Indication, poziomu kwalifikacji i formatu. Używaj zawsze, gdy trzeba sprawdzić, czy podpis kwalifikowany w PDF lub XML jest ważny, czy dokument zmieniono po podpisaniu, zweryfikować plik .xades, .asice albo .p7s, przygotować raport walidacji zgodny z eIDAS, także gdy użytkownik nie wymienia DSS. Szybki podpis i walidacja techniczna bez list UE to pyhanko."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0395
  program: dss-webapp
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "6.5"
---

# dss-webapp

To nie jest polecenie jednorazowe, tylko serwer: uruchom instancję, zwaliduj pliki przez REST,
zatrzymaj i usuń katalog (1,3 GB). Trudniejsze od uruchomienia jest przeczytanie raportu —
INDETERMINATE nie znaczy „podpis zły”.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dss-webapp KATALOG_INSTANCJI run\|start\|stop [PORT]` → nakładka w `/danaco-nexus/danaco-programs/bin` |
| program | `/danaco-nexus/danaco-programs/dokumenty/eu-dss/program/dss-demo-bundle-6.5` (Tomcat 11.0.25, JDK 21, `ROOT.war` 533 MB, 94 biblioteki `dss-*-6.5.jar`) |
| nasłuch | tylko `127.0.0.1`, port zarządzania wyłączony |
| czas | start 9–17 s; listy zaufania (63 × TOTAL_PASSED) po około 20 s; walidacja PDF 1–2 s; stop 2 s |
| dysk | instancja około 1,3 GB w podanym katalogu |
| usługi | `http://127.0.0.1:PORT/services/` — 12 usług REST i SOAP; stan list `/tl-info` |

Port trafia do `conf/server.xml` tylko przy pierwszym utworzeniu katalogu instancji. Inny port na
istniejącym katalogu nic nie zmieni — użyj nowego katalogu.

## Przepisy

### Pełny cykl: start, walidacja trzech plików, zatrzymanie

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/pliki-probne.sh"
port=$((18400 + RANDOM % 500))
bash "$SKILL_DIR/scripts/uruchom-i-czekaj.sh" "$PWD/inst" "$port" 400
for f in umowa.pdf podp.pdf zmieniony.pdf; do
  bash "$SKILL_DIR/scripts/waliduj.sh" "$f" "$port" | jq -r -f "$SKILL_DIR/scripts/podsumuj.jq"
done
bash "$SKILL_DIR/scripts/zatrzymaj-i-usun.sh" "$PWD/inst" "$port"
# oczekiwane: pliki próbne: umowa.pdf podp.pdf zmieniony.pdf
# oczekiwane: DSS gotowy na 127.0.0.1:
# oczekiwane: Dokument: umowa.pdf  podpisów: 0
# oczekiwane: Jan Testowy | INDETERMINATE/NO_CERTIFICATE_CHAIN_FOUND | poziom: N/A | format: PAdES-BASELINE-B
# oczekiwane: TOTAL_FAILED/HASH_FAILURE
# oczekiwane: DSS zatrzymany, port
```

Certyfikat samopodpisany nie ma łańcucha do list UE, więc nienaruszony podpis daje INDETERMINATE,
a zmiana jednego bajtu treści — TOTAL_FAILED/HASH_FAILURE z błędem „The reference data object is
not intact!”. Skrypty: `uruchom-i-czekaj.sh` odmawia startu na zajętym porcie i czeka na odpowiedź
strony, `zatrzymaj-i-usun.sh` zatrzymuje Tomcata (w razie potrzeby po PID), sprawdza port i usuwa
katalog do kosza.

### Wersja bibliotek DSS bez uruchamiania serwera

```bash przepis
python3 -c "
import zipfile
w = '/danaco-nexus/danaco-programs/dokumenty/eu-dss/program/dss-demo-bundle-6.5/apache-tomcat-11.0.25/webapps/ROOT.war'
n = sorted(x for x in zipfile.ZipFile(w).namelist() if x.startswith('WEB-INF/lib/dss-'))
print(len(n), n[0].split('/')[-1])"
# oczekiwane: 94 dss-alert-6.5.jar
```

### Nakładka bez argumentów i jej składnia

```bash przepis
dss-webapp 2>&1 || true
# oczekiwane: uzycie: dss-webapp <katalog_instancji> run|start|stop [port]
```

Działanie `run` trzyma Tomcata na pierwszym planie i nigdy się nie kończy — w zadaniu agenta używaj
tylko `start` i `stop`.

### Podpis odłączony: oryginał w żądaniu

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji (pełny cykl jest w pierwszym przepisie); pokazuje tylko wywołanie
bash "$SKILL_DIR/scripts/waliduj.sh" umowa.txt.p7s 18431 umowa.txt | jq -r -f "$SKILL_DIR/scripts/podsumuj.jq"
```

Bez trzeciego argumentu podpis `.p7s` lub `.xades` obok dokumentu kończy się
`INDETERMINATE/SIGNED_DATA_NOT_FOUND`.

## Praca z instancją

1. Katalog instancji w `$TMPDIR` albo w katalogu zadania, nigdy w `~`. Wolny port sprawdź
   `ss -ltn`.
2. Po starcie sprawdź listy zaufania: `curl -s http://127.0.0.1:PORT/tl-info | grep -c TOTAL_PASSED`.
   Zero przez dłużej niż minutę albo `Cannot retrieve data from url` w `KATALOG/logs/catalina.out`
   oznacza brak sieci — wtedy każdy podpis kwalifikowany wyjdzie INDETERMINATE i taki wynik nie jest
   oceną dla klienta.
3. Waliduj przez REST (`scripts/waliduj.sh`), nie przez formularz — formularz `/validation` wymaga
   tokenu `_csrf` i pola `validationLevel` (bez niego HTTP 500 „The validation level is missing”).
4. Ocena raportu: `references/ocena-raportu.md`.
5. Zawsze `scripts/zatrzymaj-i-usun.sh` — instancji nie zwracaj jako wyniku, kopiuj tylko raporty.

Inne usługi REST: `certificate-validation` (sam certyfikat), `timestamp-service` (znacznik testowy),
`signature/one-document` (podpis w dwóch krokach), `server-signing` (klucz testowy serwera). Podpisy
z instancji demonstracyjnej są testowe, nie kwalifikowane.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każdy podpis kwalifikowany INDETERMINATE | listy zaufania niepobrane | `/tl-info`, log, odczekaj |
| instancja na innym porcie niż podany | katalog utworzony wcześniej | nowy katalog |
| `SIGNED_DATA_NOT_FOUND` | podpis odłączony bez oryginału | trzeci argument `waliduj.sh` |
| HTTP 500 z formularza | brak `validationLevel` | REST |
| dysk zapełniony | instancje po 1,3 GB | `zatrzymaj-i-usun.sh` po każdej pracy |
| polecenie wisi | użyto `run` | `start` w tle, `stop` na końcu |

Kiedy co innego: podpis PDF i szybka walidacja techniczna bez list UE — `pyhanko`; podgląd
certyfikatu — `openssl x509 -noout -text`; zgodność PDF/A przed podpisem — `verapdf`. Integracja
w systemie klienta: biblioteki `dss-*.jar`, nie ta aplikacja demonstracyjna.

## Pliki paczki

- `scripts/pliki-probne.sh` — gdy trzeba sprawdzić instancję na znanych plikach (bez podpisu,
  z podpisem, z podpisem i zmienioną treścią).
- `scripts/uruchom-i-czekaj.sh` — zawsze do startu instancji (sprawdza port, czeka na stronę,
  podaje liczbę list zaufania).
- `scripts/waliduj.sh` — walidacja pliku przez REST, także podpisu odłączonego z oryginałem.
- `scripts/podsumuj.jq` — jeden wiersz na podpis z raportu JSON wraz z błędami.
- `scripts/zatrzymaj-i-usun.sh` — zawsze na końcu pracy.
- `references/ocena-raportu.md` — czytaj przed opisaniem wyniku klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dss-webapp` · danaco-id-0395 · plik `SKILL.md`
