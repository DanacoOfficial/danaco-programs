---
skill: qpdf
danaco-id: danaco-id-0444
program: qpdf
plik: references/apparmor-i-pliki-robocze.md
temat: "Profil AppArmor programu qpdf: dozwolone katalogi i rozszerzenia, pliki tymczasowe, Permission denied, pikepdf jako obejście"
---

# Profil AppArmor i pliki robocze `qpdf`

## Kiedy czytać ten plik

Czytaj go, gdy `qpdf` kończy się komunikatem `Permission denied` mimo poprawnych uprawnień do pliku, gdy
`--password-file` nie czyta pliku z hasłem, gdy planujesz miejsce pracy dla plików PDF albo gdy trzeba
przetworzyć plik spoza dozwolonych katalogów.

## Profil AppArmor

Program `/usr/bin/qpdf` ma własny profil AppArmor, niezależny od uprawnień plików:
`/etc/apparmor.d/qpdf` oraz uzupełnienie serwera `/etc/apparmor.d/local/qpdf` (zawężone po weryfikacji systemu,
28.09.2026).

Dozwolone są wyłącznie pliki z rozszerzeniem `.pdf`, `.qdf` i `.json` (wielkość liter nie ma znaczenia) oraz
pliki tymczasowe `~qpdf-temp#` i `~qpdf-orig#`, i to tylko w tych miejscach:

| Miejsce | Uwagi |
|---|---|
| `$TMPDIR` kont: `/danaco-nexus/danaco-cache/konta/*/tmp/**` | plik musi należeć do konta |
| `/tmp/**`, `/var/tmp/**`, `/mnt/**`, `/media/**` | |
| niekropkowane ścieżki w `$HOME` | |
| wybrane katalogi aplikacji Nexus | `uzytkownicy/{pliki,strony,kod,chmura}`, `dane/{praca,cache,pobieranie,tmp,files,work,agent,strony}`, `repozytorium/.tmp`, `skille-robocze` |

Jawnie zabronione są konfiguracje, profile Claude i sekrety (`audit deny`).

## Sprawdzone przypadki

| Plik | Wynik |
|---|---|
| `$TMPDIR/rozb/qp/plik.pdf` | działa |
| plik w `/danaco-nexus/danaco-programs/catalog/skills/qpdf/` | `qpdf: open ...: Permission denied` |
| plik w `/danaco-nexus/danaco-cache/konta/admin/` poza `tmp` | `Permission denied`, kod 2 |
| plik bez rozszerzenia | `Permission denied` |
| plik `ukryty.PDF` | działa |
| plik z hasłem `haslo.txt` dla `--password-file` | `Permission denied` |

Wcześniejsza wersja skilla podawała, że dozwolone jest całe `/danaco/**`. Po zawężeniu profilu to
nieaktualne.

## Zasada postępowania

`Permission denied` przy poprawnych uprawnieniach oznacza AppArmor. Rozwiązanie:

1. Skopiuj plik do `$TMPDIR` pod nazwą z rozszerzeniem `.pdf`.
2. Przetwórz go tam.
3. Wynik przenieś do projektu po sprawdzeniu (`qpdf --check`).

Hasło do `--password-file` podawaj przez standardowe wejście (`--password-file=-`), bo plik `.txt` nie jest
dozwolony. Hasło nie jest wtedy widoczne w `ps` ani w historii powłoki.

## Pliki tymczasowe

- Zwykłe `qpdf we.pdf wy.pdf` nie tworzy plików tymczasowych.
- `--replace-input` zapisuje wynik w miejscu wejścia przez plik pośredni `~qpdf-temp#`, na który profil
  pozwala; po udanej operacji nie zostają pozostałości.
- `$TMPDIR` czyszczą narzędzia systemowe po 2 dniach, więc wyniki przenoś do projektu od razu.

## Obejście: pikepdf

Profil dotyczy programu `/usr/bin/qpdf`, a nie biblioteki w procesie Pythona. Plik, którego `qpdf` nie otwiera,
odczyta `pikepdf` ze środowiska `python-druk`:

```bash
python-druk -c "
import pikepdf
pdf = pikepdf.open('/sciezka/do/pliku.pdf')
print(pikepdf.__version__, pikepdf.__libqpdf_version__, len(pdf.pages))"
```

Wynik: `10.13.0.post1 12.3.2 1`. `pikepdf` używa tego samego silnika (libqpdf 12.3.2): `pdf.pages.extend`,
`pdf.save(..., linearize=True)`, `pikepdf.Encryption(...)`. Obowiązują jednak zwykłe prawa plików.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `open ...: Permission denied` | profil AppArmor (katalog albo rozszerzenie) | kopia do `$TMPDIR` z `.pdf`; `pikepdf` |
| `--password-file=haslo.txt`: Permission denied | AppArmor nie czyta `.txt` | `--password-file=-` ze standardowego wejścia |
| wyniki znikają po dwóch dniach | czyszczenie `$TMPDIR` | przenieś wynik do projektu |
| załącznik `.txt` nie jest czytany | rozszerzenie spoza listy | załączniki `.json` lub `.pdf` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qpdf` · danaco-id-0444 · plik `references/apparmor-i-pliki-robocze.md`
