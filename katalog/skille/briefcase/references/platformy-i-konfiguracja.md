---
skill: briefcase
danaco-id: danaco-id-0644
program: briefcase
plik: references/platformy-i-konfiguracja.md
temat: "Układ pyproject.toml, polecenia dev, run, update, convert, budowa pod inną dystrybucję, Android, Windows i macOS"
---

# Platformy i konfiguracja Briefcase

## Kiedy czytać ten plik

Sięgnij tu, gdy trzeba zmienić konfigurację aplikacji w `pyproject.toml` (zależności per platforma,
pakiety systemowe), uruchomić aplikację bez pakowania (`dev`, `run`), odświeżyć zbudowaną aplikację
(`update`, `build -u`, `-r`), dołączyć Briefcase do istniejącego projektu (`convert`) albo ocenić,
czy da się zbudować format dla innej platformy niż Linux.

## Układ `pyproject.toml`

Wygenerowany przez `briefcase new` (0.4.5, szablon `briefcase-template` gałąź `v0.4.5`) plik ma
trzy poziomy. Ustawienie z poziomu niższego nadpisuje wyższy, a listy `requires` się sumują.

| Sekcja | Zawartość |
|---|---|
| `[tool.briefcase]` | projekt: `project_name`, `bundle`, `version`, `url`, `license`, `license-files`, `author`, `author_email` |
| `[tool.briefcase.app.<app>]` | aplikacja: `formal_name`, `description`, `long_description`, `sources`, `test_sources`, `requires`, `test_requires`, `console_app` |
| `[tool.briefcase.app.<app>.linux]` | zależności Pythona tylko dla Linuksa (np. `toga-gtk~=0.5.0`) |
| `[tool.briefcase.app.<app>.linux.system.debian]` | `system_requires` (pakiety do budowy, np. `libcairo2-dev`), `system_runtime_requires` (trafiają do `Depends` paczki) |
| `….linux.system.rhel`, `.suse`, `.arch` | to samo dla innych rodzin dystrybucji |
| `….macOS`, `.windows`, `.android`, `.iOS`, `.web` | zależności i opcje tych platform (np. `universal_build = true` dla macOS) |

Opcja `-C KLUCZ=WARTOŚĆ` (wartość w składni TOML) nadpisuje ustawienie jednorazowo, ale nie zmieniaj
nią `version` przy istniejącym katalogu `build/`: katalog budowy ma wersję w nazwie, więc
`build … -C version='"0.2.0"'` kończy się błędem `strip … licznik-0.2.0/usr/bin/licznik` (sprawdzone
10.10.2026). Nową wersję wpisz do `pyproject.toml`, usuń `build/` i uruchom `package` ponownie —
powstaje `dist/licznik_0.2.0-1~ubuntu-resolute_amd64.deb`.

## Polecenia poza `new`, `build` i `package`

| Polecenie | Działanie | Sprawdzone 10.10.2026 |
|---|---|---|
| `briefcase dev --no-input -- arg` | uruchamia kod z `src/` w środowisku deweloperskim, bez budowy | aplikacja konsolowa: działa, przekazuje argumenty |
| `briefcase dev --no-run` | tylko instaluje zależności środowiska dev | |
| `briefcase run linux system --no-input -- a b` | buduje brakujące elementy i uruchamia zbudowaną aplikację | aplikacja konsolowa: działa, ok. 2 s |
| `briefcase update linux system -r` | odświeża kod i zależności zbudowanej aplikacji | |
| `briefcase build … -u` / `-r` / `--update-resources` | odświeżenie kodu / zależności / ikon przed budową | |
| `briefcase convert -Q …` | dopisuje sekcje `[tool.briefcase]` do istniejącego projektu | |
| `briefcase package … --adhoc-sign` | pakowanie bez podpisu (macOS, Windows) | |
| `briefcase publish` | publikacja w kanale dystrybucji | brak skonfigurowanych kanałów |

Aplikacja Toga na serwerze bez ekranu zbuduje się, ale `run` i `dev` nie otworzą okna — interfejs
sprawdza odbiorca na swojej maszynie.

## Budowa pod inną dystrybucję

`--target <obraz>` buduje i pakuje w kontenerze Docker tej dystrybucji, np.
`briefcase package linux system --target debian:bookworm`; dla rpm obraz Fedory (`--target fedora:<wersja>`).
Pierwsze wywołanie pobiera obraz bazowy i buduje obraz narzędziowy (minuty, sieć); na serwerze tego
nie uruchamiano w ramach weryfikacji paczki. Bez `--target`
paczka zależy od `libpython3.14` i `libc6 (>= 2.43)` Ubuntu „resolute”, na którym działa serwer.

## Inne platformy

| Platforma | Stan na serwerze |
|---|---|
| `android gradle` | Briefcase wymaga Command-Line Tools 19.0, pobiera własną kopię SDK do pamięci Briefcase i zatrzymuje się na akceptacji warunków SDK (`You did not accept the Android SDK licenses`); `--no-input` tego kroku nie przechodzi |
| `windows` (MSI, `app`) | tylko na Windows (WiX); z Linuksa nie |
| `macOS`, `iOS` | tylko na macOS z Xcode |
| `web` | statyczna strona z PyScript (format `static`); wynik otwiera się w przeglądarce, na serwerze nie sprawdzano |

Instalator Windows dla programu w Pythonie zbudowanego z Linuksa daje raczej `pyinstaller`
uruchomiony w `wine` albo maszyna wirtualna Windows (`danaco-srodowisko windows`).

## Briefcase a `flatpak-builder`

Dla projektu w Pythonie zacznij od Briefcase — `briefcase package linux flatpak` sam generuje
manifest. Ręczny manifest i `flatpak-builder` wybierz, gdy aplikacja nie jest w Pythonie albo potrzeba
pełnej kontroli nad `finish-args` i modułami. Oba formaty wymagają runtime z Flathub (ok. 1 GB),
którego serwer nie ma — pobranie tylko za zgodą właściciela.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `briefcase` · danaco-id-0644 · plik `references/platformy-i-konfiguracja.md`
