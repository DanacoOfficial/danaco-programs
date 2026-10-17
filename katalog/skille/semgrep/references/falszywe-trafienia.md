---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/falszywe-trafienia.md
temat: "Pomiar trafień prawdziwych i fałszywych na próbce, strojenie zestawu, poprawki przyczyn"
---

# Ograniczanie fałszywych trafień: mierz, potem wyłączaj

Kiedy czytać ten plik: gdy wynik skanu jest długi i podejrzany o szum, gdy kontrola blokuje na czymś, co nie jest
błędem, i zanim wyłączysz jakąkolwiek regułę.

## Dlaczego pomiar

Zespół, który widzi 30 trafień z czego 6 prawdziwych, zaczyna wyciszać wszystko. Wyłączenie reguły „bo hałasuje”
bez pomiaru kosztuje czułość, której nie widać, aż wycieknie podatność. Pomiar daje dwie liczby na regułę:
ile prawdziwych miejsc łapie i ile fałszywych dokłada.

Definicje (liczymy **miejsca**, nie trafienia — kilka reguł w jednej linii to jeden wiersz):

- TP — miejsce z adnotacją `[V:kategoria]`, na którym coś się zgłosiło;
- FP — zgłoszenie w linii bez `[V:..]` (bezpieczny sobowtór `[S:..]` albo kod neutralny);
- FN — linia `[V:..]` bez zgłoszenia;
- precyzja = TP / (TP + FP), czułość = TP / liczba linii `[V:..]`.

## Próbka: assets/probka/

Trzy małe aplikacje z celowymi podatnościami, każda ze „sobowtórami” — kodem wyglądającym podobnie, ale
bezpiecznym, żeby fałszywe trafienia miały gdzie się pojawić:

| Plik | Podatności `[V:]` | Sobowtóry `[S:]` |
|---|---|---|
| `python/sklep.py` (Flask) | 12: sekret, SQL, 2× polecenie, SSRF, 2× deserializacja, SSTI, przekierowanie, eval, MD5, `verify=False` | SQL z parametrem, `subprocess` z listą, stały URL, `safe_load`, szablon z pliku, stałe przekierowanie, SHA-256 |
| `typescript/serwer.ts` (Express) | 8: sekret, SQL, polecenie, SSRF, XSS, przekierowanie, ścieżka, eval | zapytanie z `$1`, `execFile`, stały `fetch`, stała odpowiedź, `jwt.sign` ze zmienną |
| `go/main.go` (net/http) | 8: sekret, SQL, polecenie, SSRF, XSS (`template.HTML`), ścieżka, MD5, `InsecureSkipVerify` | `$1`, `exec.Command` bez powłoki, stały `http.Get`, stały `os.Open` |

Adnotacja stoi w linii, w której **zaczyna się dopasowanie** (to samo co przy `nosemgrep`). Dla reguły
open-redirect Pythona to odczyt parametru, nie `redirect()`; adnotacja przy `redirect()` dawała fałszywy FP i FN naraz.

```bash
scripts/kontrola-sast.sh assets/probka --wyniki w --blokuj WARNING     # skan z doborem zestawów
python3 scripts/pomiar-trafien.py assets/probka w/semgrep.json       # tabela TP/FP/FN
python3 scripts/pomiar-trafien.py assets/probka w/semgrep.json --bez-reguly direct-response-write,use-tls
```

Drugi wiersz bierze ten sam wynik skanu i liczy go bez wskazanych reguł — nie skanujesz ponownie.

## Pomiar (semgrep 1.177.0, 10.10.2026)

| Wariant | Python TP/FP/FN | TypeScript | Go | Razem | Precyzja | Czułość |
|---|---|---|---|---|---|---|
| A. Tylko rejestr (zestawy z `dobor-zestawow.md`) | 11/1/1 | 5/3/3 | 6/2/2 | 22/6/6 | 0,79 | 0,79 |
| B. A + reguły własne Danaco | 12/1/0 | 8/3/0 | 8/2/0 | 28/6/0 | 0,82 | 1,00 |
| C. B bez reguł szumu | 12/0/0 | 8/0/0 | 8/0/0 | 28/0/0 | 1,00 | 1,00 |

Co z tego wynika:

1. **Reguły własne podniosły czułość z 0,79 do 1,00** — rejestr nie łapał sekretu zapisanego jako zwykły napis
   (3 języki), SSRF i przekierowania w Express, ścieżki z żądania w Go. To sześć realnych luk w zielonym wyniku.
2. **Szum pochodzi z kilku reguł audytowych**, nie z całego rejestru. Dały go: `direct-response-write` (Express:
   każde `res.send` ze zmienną, 3 FP), `no-fprintf-to-responsewriter` (Go), `use-tls` (Go: `ListenAndServe`
   bez TLS, w próbce to serwer za proxy), `use-raise-for-status` (Python: brak `raise_for_status()` to jakość, nie
   bezpieczeństwo). Po wyłączeniu tych czterech precyzja wzrosła z 0,82 do 1,00, czułość bez zmian.
3. **Wyłączenie po nazwie bez pomiaru byłoby błędem:** pierwsza lista wykluczeń zawierała `missing-ssl-minversion`
   i zgubiła prawdziwe `InsecureSkipVerify` w Go (czułość Go 0,88). Pomiar wskazał to od razu.
4. **To strojenie na próbce, nie na świecie.** Precyzja 1,00 dotyczy 3 plików. Na kodzie klienta zacznij od
   wariantu B, wyłącz reguły z listy wyżej (to zmierzony szum), resztę oceniaj po triage i dopisuj sobowtóry do
   próbki, gdy znajdziesz nowy fałszywy alarm.

Zestaw wykluczeń zmierzony dla Express, Flask i `net/http`:

```bash
scripts/kontrola-sast.sh KAT --wyklucz-reguly direct-response-write,no-fprintf-to-responsewriter,use-tls,use-raise-for-status,code-after-unconditional-return,danaco-requests-bez-timeout
```

`danaco-requests-bez-timeout` to jakość niezawodności (WARNING) z autopoprawką; wyłącz w kontroli bezpieczeństwa,
uruchamiaj osobno z `--autofix`.

## Co robić z trafieniem, krok po kroku

| Pytanie | Jeśli tak | Jeśli nie |
|---|---|---|
| Czy dane pochodzą spoza zaufania (żądanie, plik, kolejka, zmienna środowiska klienta)? | czytaj dalej | stała lub konfiguracja własna: zwykle FP, wyciszenie z uzasadnieniem |
| Czy po drodze jest walidacja, która reguła rozumie (`int()`, `filepath.Base`, lista dozwolonych)? | FP, dopisz sanitizer do reguły własnej | poprawka |
| Czy reguła jest „audit” (szeroka)? | oceń kontekst, WARNING | taint i `vuln` zwykle prawdziwe |
| Czy ten sam wzorzec FP wraca w wielu miejscach? | popraw regułę własną albo wyłącz po pomiarze | nie dotykaj reguły |

Wyciszenie jednego miejsca: `# nosemgrep: sufiks-reguly -- powód` w linii `start.line`. Powód jest obowiązkowy;
bez niego za pół roku nikt nie wie, czy to była decyzja, czy pośpiech.

## Poprawki przyczyn (nie objawów)

| Problem (CWE) | Zła poprawka | Dobra poprawka |
|---|---|---|
| SQL z f-stringa (89) | `.replace("'", "")` | parametry: Python `execute("… = ?", (x,))`, Node `query("… = $1", [x])`, Go `Query("… = $1", x)` |
| Polecenie z danymi (78) | `shell=False` przy sklejanym napisie | lista argumentów + lista dozwolonych wartości; Node `execFile`, Go `exec.Command("ping", host)` |
| SSRF (918) | filtr słowa `localhost` w adresie | `new URL(a).hostname` w stałym zbiorze; Go `url.Parse(a).Hostname()`; zablokuj adresy prywatne po rozwiązaniu DNS |
| Ścieżka (22) | usunięcie `../` zamianą napisu | Go `filepath.Base`, Node `path.basename`, potem sprawdzenie prefiksu po `filepath.Abs` |
| Deserializacja (502) | `try/except` wokół `pickle.loads` | JSON, `yaml.safe_load` |
| XSS (79) | `.replace("<", "")` | szablon z autoescape, `textContent`, Go `html/template` bez `template.HTML` |
| Przekierowanie (601) | sprawdzenie `startswith("http")` | tylko ścieżka zaczynająca się od jednego `/` albo klucz z mapy celów |
| Sekret (798) | przeniesienie do innego pliku w repozytorium | zmienna środowiska/menedżer sekretów + unieważnienie klucza |
| MD5 do haseł (327) | SHA-256 bez soli | `argon2`/`bcrypt`; SHA-256 dobry do sum kontrolnych i ETag |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/falszywe-trafienia.md`
