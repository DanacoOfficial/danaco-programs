---
name: idna
description: "Zamienia nazwy domen ze znakami narodowymi na postać ASCII punycode (xn--) i z powrotem według IDNA 2008 z mapowaniem UTS 46 (idna 3.19, Unicode 17): argumenty albo lista ze stdin, kod wyjścia 1 dla nazwy niedozwolonej. Używaj zawsze, gdy domena z polskimi literami ma trafić do rekordu DNS, konfiguracji Caddy, certyfikatu albo listy domen, gdy trzeba odczytać domenę xn-- w czytelnej postaci albo sprawdzić, czy nazwa domeny jest poprawna, także gdy użytkownik nie wymienia punycode. Odpowiedź DNS sprawdza dig, rekordy u dostawcy zmienia dnscontrol."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0284
  program: idna
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.19"
---

# idna

Konwersja nazw domen Unicode ↔ ASCII (A-label `xn--`) według IDNA 2008. Ten sam pakiet działa jako
biblioteka w Pythonie środowiska `wiedza`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `idna` → `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/idna` |
| wersja | `idna --version` → `idna 3.19 (Unicode 17.0.0)` |
| biblioteka | `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python -c 'import idna'` |
| tryby | `-e` koduj, `-d` dekoduj, bez flagi kierunek z pierwszej nazwy; `--strict` bez mapowania UTS 46 |
| kody wyjścia | 0 sukces; 1 nazwa niedozwolona (komunikat `idna: encode failed for …`) |

Polecenie trafiło do katalogu jako skrypt pakietu zależności środowiska `wiedza`; przy przebudowie
tego środowiska sprawdź, czy nadal istnieje.

Kiedy co innego: odpowiedź serwera DNS — `dig`; zmiana rekordów u dostawcy — `dnscontrol`;
w kodzie Pythona — biblioteka `idna` bezpośrednio, nie wywołanie polecenia.

## Przepisy

### Kodowanie i dekodowanie

```bash przepis
idna -e zażółć.pl Łódź.PL straße.de
echo xn--mnchen-3ya.de | idna -d
# oczekiwane: xn--za-6ja4f8n1l.pl
# oczekiwane: xn--d-uga0v4h.pl
# oczekiwane: xn--strae-oqa.de
# oczekiwane: münchen.de
```

Mapowanie UTS 46 (domyślne) zamienia wielkie litery na małe, dlatego `Łódź.PL` przechodzi. Do
konfiguracji Caddy, DNS i certyfikatów zapisuj postać `xn--`, użytkownikowi pokazuj Unicode.

### Walidacja nazw

```bash przepis
for d in a_b.pl ab--c.pl poprawna.pl; do idna -e "$d" 2>&1 || echo "kod=$?"; done
idna --strict -e Łódź.PL 2>&1 || echo "kod=$?"
# oczekiwane: Codepoint U+005F at position 2 of 'a_b' not allowed
# oczekiwane: disallowed hyphens in 3rd and 4th position
# oczekiwane: poprawna.pl
# oczekiwane: Codepoint U+0141 at position 1 of 'Łódź' not allowed
```

Podkreślnik, myślniki na pozycjach 3–4 i symbole są w IDNA 2008 niedozwolone. Adres e-mail koduj
tylko w części po `@` — cały adres daje błąd `U+0040`.

### Lista ze stdin: tryb zawsze jawnie

```bash przepis
printf 'xn--d-uga0v4h.pl\nzażółć.pl\n' | idna
printf 'xn--d-uga0v4h.pl\nzażółć.pl\n' | idna -e
# oczekiwane: zażółć.pl
# oczekiwane: xn--za-6ja4f8n1l.pl
```

Bez `-e`/`-d` kierunek wybiera pierwsza nazwa: lista zaczynająca się od `xn--` jest dekodowana
w całości, więc nazwy Unicode przechodzą bez zmian. Przy mieszanej liście podaj tryb.

### Biblioteka zamiast kodeka `idna` Pythona

```bash przepis
W=/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python
$W -c 'import idna; print(idna.encode("straße.de").decode(), "straße.de".encode("idna").decode())'
$W -c 'import idna; print(idna.encode("Łódź.PL", uts46=True).decode())'
# oczekiwane: xn--strae-oqa.de strasse.de
# oczekiwane: xn--d-uga0v4h.pl
```

Wbudowany kodek `.encode("idna")` realizuje stary IDNA 2003 i z `straße.de` robi `strasse.de` —
inną domenę. W kodzie używaj `idna.encode(…, uts46=True)` dla danych od użytkownika.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `idna` · danaco-id-0284 · plik `SKILL.md`
