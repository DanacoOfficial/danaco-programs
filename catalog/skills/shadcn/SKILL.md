---
name: shadcn
description: "Buduje ekrany aplikacji React z komponentów shadcn/ui (CLI shadcn 4.21, Tailwind 4, baza Radix lub Base UI) tak, by nie wyglądały jak domyślny szablon: koncepcja przed komponentami, dobór komponentów, motyw z tokenów (@theme inline, tryb ciemny, kontrast mierzony skryptem), układ panelu z sidebarem, tabeli danych, formularza, ustawień, okien dialogowych, stanów pustych, ładowania i błędu, dostępność Radix (fokus, klawiatura, ARIA), rejestry bloków z kontrolą jakości oraz pętla zrzut–pomiar–poprawa. Używaj zawsze, gdy zadanie dotyczy shadcn, komponentów React z Tailwind, panelu, tabeli, formularza, okna dialogowego, motywu aplikacji lub rejestru komponentów, także gdy użytkownik nie wymienia shadcn."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run; init, add i skrypty z przeglądarką wymagają sieci i Node"
metadata:
  danaco-id: danaco-id-1102
  program: shadcn
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "4.21.1"
---

# shadcn — ekrany aplikacji, które nie wyglądają jak szablon

`shadcn add button` **kopiuje kod** komponentu do `src/components/ui/button.tsx`; masz pełną kontrolę
i pełną odpowiedzialność za wygląd. Biblioteka daje poprawne klocki, a model Claude zwykle składa z nich
ekran domyślny: szare tło, Geist, wszystko w kartach, sześć wariantów przycisków, cztery kafelki statystyk
ze zmyślonym „+12%”, brak stanów pustych i błędów. Taki ekran kompiluje się, wygląda „czysto” i nie ma
charakteru, a pomiar wskazuje wady dostępności, których oko nie widzi. Ta paczka uczy, co jest specyficzne
dla komponentów: **koncepcja, dobór, tokeny, układ, stany, dostępność Radix i pętla pomiaru**.

Ogólną wiedzę o wyglądzie (skala pisma, siatka, kolor APCA, ruch) ma paczka `tailwindcss`; metodę
koncepcji — skill `myslenie-koncepcyjne`. Nie powtarzam ich tutaj.

## Jak myśleć o zadaniu

1. **Najpierw koncepcja, potem `add`.** Rdzeń produktu w jednym zdaniu → złoża → 3 kierunki różniące się
   ideą → test → karta w pięciu wierszach (`references/screen-concept.md`). Domyślny wygląd shadcn
   jest decyzją biblioteki, nie Twoją.
2. **Tokeny przed komponentami.** Wygląd to `src/index.css` (`:root`, `.dark`, `@theme inline`), nie edycje
   w `ui/*`. Kontrast tokenów mierz skryptem, zanim zbudujesz ekran
   (`references/themes-and-tokens.md`).
3. **Mało komponentów, jeden akcent.** 20 komponentów wystarcza na panel; jeden przycisk główny na ekran;
   karty tylko dla obiektów wybieranych i przesuwanych; akcent w 1–3 miejscach
   (`references/component-selection.md`).
4. **Hierarchia z kroju i odstępu, nie z ramek.** Tytuł strony, linia podsumowania, akcja główna, tabela
   na tle strony; punkty łamania od szerokości treści (`@container`), nie okna
   (`references/screen-composition.md`).
5. **Stany są połową ekranu.** Dane, pusty, brak wyników, ładowanie, błąd — każdy ze zrzutem
   (`references/empty-loading-and-error-states.md`).
6. **Radix daje klawiaturę, jeśli złożysz poprawnie.** Tytuł okna, etykiety pól, nazwy ikon, powrót fokusu
   przy oknach z kodu (`references/component-accessibility.md`).
7. **Pętla zamiast pierwszego strzału.** 2–3 warianty → kontrola kodu, tokenów i przeglądarki → obejrzenie
   zrzutów (Read na PNG) → poprawa → wybór (`references/variant-loop.md`).

## Kiedy shadcn, a kiedy inny program

| Zadanie | Program |
|---|---|
| ekran, panel, tabela, formularz, okna, motyw w projekcie React z Tailwind 4 | **shadcn** (ta paczka) |
| strona statyczna, szablon, CSS z klas bez Reacta | `tailwindcss` |
| gotowa sekcja strony (hero, cennik, FAQ) | `bloki-ui`, `danaco-web-catalog` |
| komplet zmiennych motywu z presetu albo koloru marki | `motyw-shadcn` (potem `kontrast-tokenow.py`) |
| tokeny z istniejącej strony klienta | `dembrandt`, `designlang` |
| katalog wariantów komponentów dla zespołu | `storybook` |
| klient Danaco Console (Tauri) | skill zarządzany `ui-ux-pro`; narzędzia kontroli stąd |

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 0 | `shadcn info` albo `scripts/szkielet-aplikacji.sh` | `references/cli-commands.md` |
| 1 | zlecenie na jedno zdanie, karta koncepcji | `references/screen-concept.md` |
| 2 | przegląd wzorców (`wzorce-przegladaj`), 3 cechy i 3 banały | `references/integrations.md` |
| 3 | motyw: `src/index.css`, `scripts/kontrast-tokenow.py` | `references/themes-and-tokens.md` |
| 4 | dobór i `add` komponentów | `references/component-selection.md` |
| 5 | układ: powłoka, lista, tabela, ustawienia | `references/screen-composition.md` |
| 6 | stany i okna | `references/empty-loading-and-error-states.md`, `references/windows-and-overlays.md` |
| 7 | kontrola kodu: `scripts/kontrola-kodu-ui.py` | `references/quality-criteria.md` |
| 8 | zrzuty, pomiar, oglądanie: `scripts/zrzuty-projektu.sh` | `references/variant-loop.md` |
| 9 | klawiatura: `scripts/dostepnosc-klawiatury.mjs` | `references/component-accessibility.md` |
| 10 | oddanie: karta, liczby z uruchomień, zrzuty obejrzane | `references/quality-criteria.md` |

## Szybki start

```bash
$SKILL_DIR/scripts/szkielet-aplikacji.sh $TMPDIR/k3-app                  # wzorzec faktury: init + 22 komponenty + kroje + tsc + build
python3 -I $SKILL_DIR/scripts/kontrast-tokenow.py $TMPDIR/k3-app/src/index.css
python3 -I $SKILL_DIR/scripts/kontrola-kodu-ui.py $TMPDIR/k3-app/src
$SKILL_DIR/scripts/zrzuty-projektu.sh $TMPDIR/k3-app $TMPDIR/k3-wyniki   # 10 scenariuszy × 375/768/1280 px
```

Obejrzyj `k3-wyniki/lista-1280.png`, `szczegoly-375.png`, `pusty-1280.png` (narzędzie Read). Wzór ma zero
błędów we wszystkich trzech kontrolach i służy jako poziom odniesienia oraz materiał do przeróbki:
własny motyw i własne ekrany buduj od karty koncepcji, nie od podmiany tekstów.

## Przepisy

Rejestr komponentów marki: kontrola jakości, budowa offline i wykrycie złego elementu (schemat
`shadcn registry validate` przepuszcza zły rejestr, kontrola paczki nie):

```bash przepis
cp -r "$SKILL_DIR/assets/rejestr" rejestr
python3 -I "$SKILL_DIR/scripts/kontrola-rejestru.py" rejestr
(cd rejestr && shadcn build > build.log 2>&1; ls public/r | tr '\n' ' '; echo)
mkdir -p zly/registry
printf '{"name":"zly","homepage":"https://x.example","items":[{"name":"przycisk-v2","type":"registry:component","title":"P","description":"krótki","files":[{"path":"registry/p.tsx","type":"registry:component"}]}]}\n' > zly/registry.json
printf 'import { Button } from "@/components/ui/button"\nexport const P = () => <Button className="bg-blue-500">x</Button>\n' > zly/registry/p.tsx
python3 -I "$SKILL_DIR/scripts/kontrola-rejestru.py" zly || echo "kod $?"
# oczekiwane: Elementów: 3, błędów: 0
# oczekiwane: motyw-papier-i-tusz.json pusty-stan.json registry.json znacznik-statusu.json
# oczekiwane: nazwa z przyrostkiem wersji lub kopii
# oczekiwane: kolor spoza tokenów motywu
# oczekiwane: kod 1
```

Kontrast tokenów motywu: wzór przechodzi, osłabiony akcent w trybie jasnym odpada z liczbą:

```bash przepis
cp "$SKILL_DIR/assets/wzorce/faktury/src/index.css" motyw.css
python3 -I "$SKILL_DIR/scripts/kontrast-tokenow.py" motyw.css | tail -n 1
sed -i '0,/--primary: oklch(0.4 0.15 265);/s//--primary: oklch(0.7 0.15 265);/' motyw.css
python3 -I "$SKILL_DIR/scripts/kontrast-tokenow.py" motyw.css --tryb jasny > wynik.txt || echo "kod $?"
grep -m1 'ŹLE tekst primary-foreground' wynik.txt
# oczekiwane: Razem par poniżej progu: 0
# oczekiwane: kod 1
# oczekiwane: ŹLE tekst primary-foreground na primary
```

Kontrola kodu ekranów: wzór czysty, ekran „po agentowemu” z konkretnymi błędami:

```bash przepis
python3 -I "$SKILL_DIR/scripts/kontrola-kodu-ui.py" "$SKILL_DIR/assets/wzorce/faktury/src" | tail -n 1
python3 -I "$SKILL_DIR/scripts/kontrola-kodu-ui.py" "$SKILL_DIR/assets/wzorce/faktury-domyslne/src" > slaby.txt || echo "kod $?"
grep -o '\[kolor-poza-tokenami\]\|\[pole-bez-etykiety\]\|\[wymyslona-metryka\]\|\[za-wiele-wariantow-przyciskow\]' slaby.txt | sort -u | tr '\n' ' '; echo
# oczekiwane: Razem błędów: 0, ostrzeżeń: 0
# oczekiwane: kod 1
# oczekiwane: [kolor-poza-tokenami] [pole-bez-etykiety] [wymyslona-metryka] [za-wiele-wariantow-przyciskow]
```

Pełny przebieg z siecią: dwa warianty tego samego ekranu zbudowane w projektach Vite, zmierzone w
przeglądarce w trzech szerokościach, porównane tabelą; potem klawiatura okien i menu we wzorcu:

```bash przepis
# limit: 900
$SKILL_DIR/scripts/szkielet-aplikacji.sh proby/dobry > /dev/null
$SKILL_DIR/scripts/szkielet-aplikacji.sh proby/slaby --wzorzec faktury-domyslne > /dev/null
$SKILL_DIR/scripts/porownaj-warianty.sh wyniki proby/dobry proby/slaby | sed -n 2,3p | tr -s ' ' | cut -d' ' -f1-4
ls wyniki/dobry | grep -c '^lista-.*png$'
$SKILL_DIR/scripts/zrzuty-projektu.sh proby/dobry wyniki-klawiatura --tylko-klawiatura --bez-budowy | tail -n 2
# oczekiwane: dobry 0 0 0
# oczekiwane: slaby 2 6 12
# oczekiwane: 3
# oczekiwane: Razem błędów: 0
# oczekiwane: Razem błędów we wszystkich scenariuszach: 0
```

## Polecenia CLI (skrót)

| Polecenie | Działanie |
|---|---|
| `init -t vite -b radix -p nova -n NAZWA --no-monorepo -y </dev/null` | nowy projekt bez pytań |
| `add KOMPONENT… -y [--overwrite] [--dry-run --diff] </dev/null` | kod komponentów; podgląd różnic |
| `info`, `view`, `search`, `docs`, `apply`, `migrate`, `eject`, `build`, `registry validate` | `references/cli-commands.md` |

## Pułapki serwera

- `init` i `add` bez pełnych odpowiedzi kończą się kodem 0 bez plików; po `add` sprawdź pliki.
- Zmieniony plik: `add` pyta o nadpisanie (wisi); zawsze `timeout` i `</dev/null`.
- `--overwrite` kasuje lokalne zmiany w `ui/*`; marka w tokenach i opakowaniach.
- Projekty zakładaj w `$TMPDIR` (ok. 280 MB `node_modules` na projekt), po pracy usuwaj przez `rm`.
- `init`, `add`, `view`, `search`, `docs` wymagają sieci; `build` i `registry validate` działają offline.
- Skrypty z przeglądarką korzystają z Playwright serwera; hook sesji wymaga przeglądu wzorców
  (`wzorce-przegladaj`) przed zapisem plików wizualnych.

## Pliki paczki

### references/

- `references/workflow.md` — sięgnij na początku zlecenia: kolejność kroków i kontrole z progami.
- `references/screen-concept.md` — sięgnij przed pierwszym `add`: rdzeń, złoża, kierunki, karta.
- `references/component-selection.md` — sięgnij, gdy wybierasz komponent albo wariant przycisku; pułapki komponentów.
- `references/screen-composition.md` — sięgnij przy układaniu powłoki, listy, tabeli, ustawień i gęstości.
- `references/themes-and-tokens.md` — sięgnij przy `index.css`, trybie ciemnym, tokenach stanu i `motyw-shadcn`.
- `references/windows-and-overlays.md` — sięgnij przy Dialog, AlertDialog, Sheet, menu i toastach.
- `references/empty-loading-and-error-states.md` — sięgnij przy każdym ekranie z danymi z zewnątrz.
- `references/component-accessibility.md` — sięgnij przy fokusie, klawiaturze, ARIA i kontroli klawiatury.
- `references/block-registries.md` — sięgnij przy budowie rejestru marki albo ocenie cudzego bloku.
- `references/quality-criteria.md` — sięgnij przed oddaniem: progi i lista kontrolna.
- `references/common-agent-mistakes.md` — sięgnij, gdy wynik jest poprawny, ale płaski; złe i dobre przykłady.
- `references/variant-loop.md` — sięgnij przy porównaniu wariantów i czytaniu zrzutów.
- `references/example-invoice-panel.md` — sięgnij po rozpracowany przykład od zlecenia do oceny.
- `references/diagnosis.md` — sięgnij, gdy coś nie działa: objaw, przyczyna, naprawa.
- `references/cli-commands.md` — sięgnij przy automatyzacji CLI i aktualizacji komponentów.
- `references/radix-or-base.md` — sięgnij przy wyborze bazy i przenoszeniu kodu między bazami.
- `references/integrations.md` — sięgnij, gdy potok obejmuje inne programy serwera.

### scripts/

- `scripts/szkielet-aplikacji.sh` — zakłada projekt Vite z wzorcem i sprawdza typy oraz budowę.
- `scripts/zrzuty-projektu.sh` — buduje projekt i mierzy wszystkie scenariusze w trzech szerokościach.
- `scripts/zrzuty-i-pomiar.mjs` — zrzuty i pomiary jednego adresu z akcjami otwierającymi nakładki.
- `scripts/porownaj-warianty.sh` — tabela błędów kilku wariantów tego samego ekranu.
- `scripts/dostepnosc-klawiatury.mjs` — kontrola klawiatury okien, menu i list (Enter, strzałki, Escape, fokus).
- `scripts/kontrast-tokenow.py` — kontrast par tokenów motywu w trybie jasnym i ciemnym z zapisu `oklch`.
- `scripts/kontrola-kodu-ui.py` — kontrola statyczna ekranów: kolory spoza tokenów, etykiety, tytuły okien, karty, warianty.
- `scripts/kontrola-rejestru.py` — kontrola jakości rejestru komponentów przed `shadcn build`.

### assets/

- `assets/wzorce/faktury/wzorzec.json` — opis wzoru: tytuł, lista komponentów, zależności, scenariusze zrzutów, scenariusze klawiatury.
- `assets/wzorce/faktury/src/index.css` — motyw „papier i tusz”: tokeny jasne i ciemne, tokeny stanu, kroje, dotyk, reduced-motion; punkt wyjścia własnego motywu.
- `assets/wzorce/faktury/src/main.tsx` — wejście aplikacji: `ThemeProvider`, `TooltipProvider`, `Toaster`.
- `assets/wzorce/faktury/src/App.tsx` — stan ekranów i przełączanie stanów po adresie (`?stan=`, `?ekran=`).
- `assets/wzorce/faktury/src/dane/faktury.ts` — dane z dziedziny i formatowanie kwot i dat po polsku.
- `assets/wzorce/faktury/src/komponenty/powloka.tsx` — powłoka z sidebarem, arkuszem na telefonie i licznikiem.
- `assets/wzorce/faktury/src/komponenty/znacznik-statusu.tsx` — znacznik statusu: kropka i tekst z tokenów.
- `assets/wzorce/faktury/src/komponenty/stany-listy.tsx` — szkielet, pusty stan, brak wyników, błąd wczytania.
- `assets/wzorce/faktury/src/ekrany/lista-faktur.tsx` — lista: nagłówek, karty widoku, wyszukiwanie, tabela, zaznaczanie, container queries.
- `assets/wzorce/faktury/src/ekrany/szczegoly-faktury.tsx` — arkusz szczegółów i okno odrzucenia z walidacją i powrotem fokusu.
- `assets/wzorce/faktury/src/ekrany/ustawienia.tsx` — ustawienia: sekcje, pola, przełączniki, potwierdzenie usunięcia.
- `assets/wzorce/faktury-domyslne/wzorzec.json` — opis kontrprzykładu do porównań.
- `assets/wzorce/faktury-domyslne/src/App.tsx` — ten sam ekran w stylu domyślnym: karty, statystyki, sześć wariantów przycisków.
- `assets/wzorce/faktury-domyslne/src/dane/faktury.ts` — dane kontrprzykładu (te same co we wzorze).
- `assets/registry/registry.json` — wzór rejestru marki: motyw i dwa komponenty z zależnościami.
- `assets/registry/registry/biuro/znacznik-statusu.tsx` — komponent rejestru: znacznik statusu z pięcioma tonami.
- `assets/registry/registry/biuro/pusty-stan.tsx` — komponent rejestru: pusty stan zbudowany z `empty` i `button`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `SKILL.md`
