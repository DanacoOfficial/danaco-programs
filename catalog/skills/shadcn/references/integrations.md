---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/integrations.md
temat: "Współpraca shadcn z innymi programami serwera: tailwindcss, motyw-shadcn, bloki-ui, vite, playwright, apca-kontrast, achecker, pa11y, storybook, wzorce-przegladaj, dembrandt"
---

# Integracje w potoku

Kiedy czytać ten plik: gdy zadanie wykracza poza `shadcn` (cały projekt, motyw klienta, audyt, katalog
komponentów). Nazwy programów są poleceniami z katalogu; przed pierwszym użyciem w sesji przeczytaj
`opis` (MCP `danaco-programy`).

| Program | Do czego w potoku shadcn | Moment |
|---|---|---|
| `wzorce-przegladaj` | przegląd wzorców (hook sesji wymaga 3 arkuszy i 48 wzorców przed zapisem plików wizualnych); nazwanie 3 cech i 3 banałów | przed koncepcją |
| `myslenie-koncepcyjne` (skill zarządzany) | złoża, kierunki różniące się ideą, test 9/12 | koncepcja |
| `tailwindcss` | typografia, skala, siatka, kolor APCA, ruch, responsywność — wiedza ogólna; ta paczka dokłada komponenty | układ |
| `motyw-shadcn` | gotowy komplet zmiennych z presetu albo koloru marki; po nim zawsze `kontrast-tokenow.py` | motyw |
| `bloki-ui` | gotowe sekcje stron (hero, cennik); nie ekrany aplikacji; ocena bloków wg `block-registries.md` | gdy strona marketingowa obok aplikacji |
| `danaco-web-catalog` | spójny system sekcji i motywów dla stron | strony |
| `vite` | serwer, budowa, podgląd (`vite preview`); projekt `init -t vite` | całość |
| `playwright` | pomiary i zrzuty (skrypty paczki używają go przez Node); testy e2e ekranów po wdrożeniu | kontrola |
| `apca-kontrast` | pojedyncze pary kolorów według APCA, gdy WCAG 2 nie wystarcza | motyw |
| `achecker`, `pa11y`, `lighthouse` | audyt dostępności i wydajności całej strony na `vite preview` | przed oddaniem |
| `vnu` | poprawność HTML DOM po renderze | przed oddaniem |
| `storybook` | katalog wariantów komponentów marki dla zespołu | gdy komponenty żyją w rejestrze |
| `dembrandt`, `designlang` | tokeny z istniejącej strony klienta jako punkt wyjścia motywu | motyw dla istniejącej marki |
| `@fontsource-variable/*` (npm) | kroje z `latin-ext` jako zależności projektu | kroje |
| `ocena-estetyki` | **nie jako kontrola ekranów aplikacji**: model ocenia atrakcyjność fotografii; sprawdzone na zrzutach wzoru i kontrprzykładu: 4,49 wobec 4,41 (brak rozróżnienia), więc o jakości ekranu decydują pomiar, kontrola kodu i oglądanie zrzutu | tylko do rankingu obrazów w treści (zdjęcia, ilustracje) |

## Zasady spójności z innymi paczkami

- **Nie dubluj treści `tailwindcss`.** Typografia ogólna, skala, hierarchia, ruch i pomiar kontrastu APCA
  są w tamtej paczce; tu: dobór komponentów, tokeny shadcn, okna, stany, dostępność Radix, rejestry.
- **Motyw z koncepcji, nie z presetu.** `motyw-shadcn` i `apply --only theme` dają wartości; decyzja
  o odcieniu tła, akcencie i promieniu należy do karty koncepcji.
- **Jedna aplikacja, jedna baza** (`radix` albo `base`), jeden zestaw tokenów w `src/index.css`.
- **Tauri / Danaco Console.** W kliencie Danaco Console wykonanie interfejsu prowadzi skill zarządzany
  `ui-ux-pro`, a tokeny i księgę projektową `design-systemowy`; ta paczka dostarcza narzędzia
  kontroli (zrzuty, klawiatura, kod) i wiedzę o komponentach.

## Potok od zlecenia do raportu

```bash
wzorce-przegladaj arkusz -k web --arkuszy 3                    # + Read na każdy PNG, 3 cechy i 3 banały
$SKILL_DIR/scripts/szkielet-aplikacji.sh $TMPDIR/k3-app --wzorzec faktury   # albo init + add + własny motyw
python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py $TMPDIR/k3-app/src/index.css
python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py $TMPDIR/k3-app/src
$SKILL_DIR/scripts/zrzuty-projektu.sh $TMPDIR/k3-app $TMPDIR/k3-wyniki ; $SKILL_DIR/scripts/zrzuty-projektu.sh $TMPDIR/k3-app $TMPDIR/k3-wyniki-ciemny --ciemny
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/integrations.md`
