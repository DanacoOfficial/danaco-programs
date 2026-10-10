---
skill: pa11y
danaco-id: danaco-id-1042
program: pa11y
plik: references/przeglad-reczny.md
temat: "Przegląd ręczny dostępności: test klawiatury, czytnik ekranu, powiększenie, formularze, zapis wyniku"
---

# Przegląd ręczny i półautomatyczny – czego automaty nie widzą

Kiedy czytać ten plik: gdy automat (pa11y, axe) przeszedł albo masz jego wynik i trzeba ocenić
zgodność z WCAG uczciwie — test klawiatury skryptem paczki, lista kontroli ręcznej na szablon
strony i sposób zapisania wyniku w raporcie.

Automaty (pa11y htmlcs + axe) sprawdzają kod i kolory. Nie ocenią sensu, obsługi klawiaturą
i zachowania w interakcji. Ten przegląd jest warunkiem uczciwego raportu zgodności.

## 1. Co wykryje skrypt `$SKILL_DIR/scripts/test-klawiatury.mjs` (sprawdzone 10.10.2026)

| Problem | Kryterium |
|---|---|
| element klikalny bez dostępu z klawiatury (`div onclick`, `role=button` bez `tabindex`, `cursor:pointer`) | 2.1.1 |
| fokus niewidoczny (styl z fokusem = bez fokusu; `outline:none` bez zastępstwa) | 2.4.7 |
| element z fokusem bez nazwy | 4.1.2 |
| kolejność fokusu „wstecz” względem układu | 2.4.3 |
| pułapka fokusu | 2.1.2 |
| okno modalne: fokus ucieka pod spód, brak `role=dialog`, `aria-modal`, nazwy | 2.4.3, 4.1.2 |

Uwaga: nazwa liczona w skrypcie celowo pomija `placeholder` (zgodnie z htmlcs); axe uznaje
`placeholder` za nazwę i takiego pola nie zgłasza – dlatego pole tylko z placeholderem wykrywa htmlcs
i skrypt, a axe nie.

## 2. Lista przeglądu ręcznego (15–30 min na szablon strony)

**Klawiatura** (bez myszy): Tab/Shift+Tab po całej stronie; Enter/Spacja na przyciskach; strzałki
w menu, kartach, listach wyboru; Escape zamyka okna i menu; po zamknięciu okna fokus wraca do
wyzwalacza; link „Przejdź do treści” jako pierwszy element; fokus nie chowa się pod przyklejonym
nagłówkiem (2.4.11).

**Czytnik ekranu** (NVDA na Windows – maszyna `maszyna-windows`, VoiceOver na macOS/iOS, TalkBack):
nagłówki tworzą sensowny spis (h1 → h2 → h3); landmarki (`header`, `nav`, `main`, `footer`); teksty
linków zrozumiałe bez kontekstu („Regulamin sklepu (PDF, 120 KB)”, nie „kliknij tutaj”); `alt` opisuje
funkcję/treść obrazu, dekoracje mają `alt=""`; komunikaty błędów formularza są ogłaszane
(`aria-describedby`, `aria-live`/`role=alert`); stan przycisków przełączających (`aria-expanded`,
`aria-pressed`).

**Powiększenie i układ**: 200 % powiększenia tekstu bez utraty treści (1.4.4); szerokość 320 px bez
przewijania w poziomie (1.4.10, reflow) – widok 320 px w programie `playwright`;
odstępy tekstu (1.4.12) – wstrzyknij `* { line-height:1.5 !important; letter-spacing:.12em !important;
word-spacing:.16em !important }` i sprawdź, czy nic się nie ucina.

**Kolor i ruch**: informacja nie tylko kolorem (1.4.1 – „pola na czerwono są wymagane” → gwiazdka
i tekst); kontrast elementów niebędących tekstem ≥ 3:1 (ramki pól, ikony, fokus – 1.4.11);
`prefers-reduced-motion` respektowane; nic nie miga > 3 razy/s.

**Treści**: język strony i fragmentów obcojęzycznych (`lang`); napisy do wideo, transkrypcje audio;
PDF-y dostępne (`verapdf` dla PDF/UA) albo alternatywa HTML; limity czasu z możliwością przedłużenia.

**Formularze**: widoczne etykiety (nie tylko placeholder), `autocomplete` (1.3.5), błędy opisane
tekstem z podpowiedzią poprawy, potwierdzenie przed operacją nieodwracalną (3.3.4), brak ponownego
wpisywania danych (3.3.7), logowanie z wklejaniem i menedżerem haseł (3.3.8).

## 3. Jak zapisać wynik

Dla każdego szablonu: wynik automatu (liczba po deduplikacji), wynik testu klawiatury, lista
ustaleń ręcznych z kryterium WCAG, priorytetem i propozycją poprawki, zrzuty problemów. Zgodność
deklaruj jako „pełna / częściowa / brak” zgodnie ze stanem po przeglądzie ręcznym, nie po samym automacie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pa11y` · danaco-id-1042 · plik `references/przeglad-reczny.md`
