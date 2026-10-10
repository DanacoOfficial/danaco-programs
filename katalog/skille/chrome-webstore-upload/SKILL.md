---
name: chrome-webstore-upload
description: "Wysyła paczkę rozszerzenia Chrome (ZIP, CRX albo katalog z manifest.json) do Chrome Web Store przez oficjalne API Google i publikuje nową wersję, także stopniowo dla części użytkowników albo dla zaufanych testerów (chrome-webstore-upload-cli 4.0). Używaj zawsze, gdy zadanie brzmi: opublikuj albo zaktualizuj rozszerzenie Chrome, wyślij nową wersję do Chrome Web Store z potoku CI, wydanie stopniowe rozszerzenia, także gdy użytkownik nie wymienia tego narzędzia. Wymaga danych OAuth wydawcy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1067
  program: chrome-webstore-upload
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "4.0.1"
---

# chrome-webstore-upload — publikacja rozszerzenia w Chrome Web Store

Nakładka uruchamia `chrome-webstore-upload-cli` 4.0.1 (Node, pakiet globalny w
`kod/node/lib/node_modules`). Program ma dwa podpolecenia; bez podpolecenia robi oba po kolei:

| Polecenie | Działanie |
|---|---|
| `upload --source PLIK\|KATALOG` | wysyła paczkę jako nową wersję szkicu |
| `publish` | publikuje ostatnio wysłaną wersję (także wysłaną ręcznie w panelu) |
| (bez polecenia) | `upload`, a potem `publish` |

Katalog podany w `--source` jest pakowany do ZIP w locie; musi zawierać `manifest.json`.

## Kiedy chrome-webstore-upload, a kiedy inny program

- **chrome-webstore-upload** — wysyłka i publikacja w Chrome Web Store, ręcznie albo z CI.
- **web-ext** — lint, uruchomienie i budowa paczki rozszerzenia (`web-ext build`) oraz podpis
  i publikacja w Firefox Add-ons (`web-ext sign`); zbuduj paczkę nim przed wysyłką.

## Zasady pracy

1. **Dane OAuth tylko w zmiennych środowiskowych:** `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN`,
   `PUBLISHER_ID` oraz `EXTENSION_ID` (albo `--extension-id`). Nie podawaj ich w wierszu polecenia
   — trafiłyby do historii powłoki i listy procesów. Klucze generuje właściciel konta wydawcy
   (przewodnik `fregante/chrome-webstore-upload-keys`); agent sprawdza tylko ich obecność.
2. **Najpierw `upload`, potem `publish`.** Rozdzielenie pozwala obejrzeć szkic w panelu
   dewelopera przed udostępnieniem; polecenie bez podpolecenia publikuje od razu dla wszystkich.
3. **Podnieś `version` w `manifest.json` przed każdą wysyłką.** Sklep odrzuca paczkę z wersją
   już wysłaną.
4. **Wydanie stopniowe:** `publish --deploy-percentage 10`, potem kolejne wartości; wersja dla
   testerów: `publish --trusted-testers`.
5. **Sprawdzaj wejście samodzielnie.** Brak `manifest.json` albo identyfikatora kończy się
   nieprzechwyconym wyjątkiem Node ze stosem wywołań zamiast krótkiego komunikatu.

## Przepisy

Pomoc i wersja — podpolecenia i wymagane zmienne:

```bash przepis
# opcja-spoza-pomocy: --version — standardowa opcja meow (sprawdzone: wypisuje 4.0.1)
# opcja-spoza-pomocy: --help — standardowa opcja meow (sprawdzone: wypisuje pomoc)
chrome-webstore-upload --version
chrome-webstore-upload --help | grep -o 'upload, publish\|CLIENT_ID\|REFRESH_TOKEN' | sort -u
# oczekiwane: 4.0.1
# oczekiwane: upload, publish
# oczekiwane: CLIENT_ID
# oczekiwane: REFRESH_TOKEN
```

Katalog bez `manifest.json` — błąd przed jakimkolwiek połączeniem z siecią:

```bash przepis
mkdir pusty
chrome-webstore-upload upload --source pusty > blad.txt 2>&1 || true
grep -m1 -o 'The directory does not contain manifest.json' blad.txt
# oczekiwane: The directory does not contain manifest.json
```

Paczka poprawna, ale bez identyfikatora rozszerzenia — błąd przed wysyłką:

```bash przepis
mkdir rozszerzenie
printf '{"manifest_version": 3, "name": "Test", "version": "1.0.1"}\n' > rozszerzenie/manifest.json
env -u EXTENSION_ID chrome-webstore-upload upload --source rozszerzenie > blad.txt 2>&1 || true
grep -m1 -o 'Option "extensionId" is required' blad.txt
# oczekiwane: Option "extensionId" is required
```

Wysyłka i publikacja stopniowa w CI (dane z sekretów potoku):

```bash przepis-bez-uruchomienia
# powód: wymaga danych OAuth konta wydawcy Chrome Web Store i połączenia z API Google
web-ext build --source-dir src --artifacts-dir dist --overwrite-dest
chrome-webstore-upload upload --source dist/rozszerzenie-1.0.1.zip --extension-id "$EXTENSION_ID"
chrome-webstore-upload publish --extension-id "$EXTENSION_ID" --deploy-percentage 10
```

## Opcje

| Opcja | Działanie |
|---|---|
| `--source` | ZIP, CRX albo katalog do spakowania (domyślnie `webExt.sourceDir` z `package.json` albo bieżący katalog) |
| `--extension-id` | identyfikator rozszerzenia (albo `EXTENSION_ID`) |
| `--publisher-id` | identyfikator wydawcy (albo `PUBLISHER_ID`) |
| `--trusted-testers` | publikacja tylko dla zaufanych testerów (`publish`) |
| `--deploy-percentage N` | odsetek użytkowników przy publikacji (`publish`, domyślnie 100) |
| `--max-await-in-progress S` | czas oczekiwania na przetworzenie wysyłki (domyślnie 300 s) |

## Pułapki

- Błędne dane OAuth dają komunikat `The OAuth client was not found.` z odnośnikami do panelu —
  to błąd poświadczeń, nie sieci ani paczki.
- Opcji `--auto-publish` znanej z wcześniejszych wersji nie ma; publikację wywołuje `publish`
  albo polecenie bez podpolecenia.
- Komunikaty programu zawierają znaki graficzne; w automatyzacji oceniaj kod wyjścia i frazy
  błędów, nie wygląd wyjścia.
- Publikacja przechodzi przegląd Google — wersja nie jest od razu widoczna dla użytkowników,
  nawet przy kodzie 0.

## Weryfikacja wyniku

Kod 0 obu kroków, nowa wersja widoczna w panelu dewelopera ze stanem przeglądu, a przed wysyłką
`web-ext lint` bez błędów i podniesione `version`.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym `SKILL.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome-webstore-upload` · danaco-id-1067 · plik `SKILL.md`
