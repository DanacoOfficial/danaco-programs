---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/windows-and-overlays.md
temat: "Okna dialogowe, arkusze, menu, powiadomienia: kiedy które, układ treści, teksty przycisków, błędy walidacji w oknie, nakładki na telefonie"
---

# Okna i nakładki

Kiedy czytać ten plik: gdy ekran potrzebuje potwierdzenia, formularza w oknie, szczegółów rekordu,
menu działań albo komunikatu po akcji. Mechanikę fokusu i klawiatury opisuje
`component-accessibility.md`; wzór kodu: `assets/wzorce/faktury/src/ekrany/szczegoly-faktury.tsx` i
`ustawienia.tsx`.

## Wybór nakładki

| Sytuacja | Nakładka | Uzasadnienie |
|---|---|---|
| usunięcie, wysłanie, zmiana nieodwracalna | `AlertDialog` | wymusza decyzję, nie zamyka się klikiem w tło, fokus startuje na „Cancel” |
| odrzucenie z powodem, krótki formularz (1–4 pola) | `Dialog` | użytkownik zostaje w kontekście listy |
| szczegóły rekordu, edycja wielopolowa | `Sheet` z prawej | lista zostaje widoczna po lewej; na telefonie pełna szerokość |
| filtry na telefonie | `Sheet` z dołu | kciuk dosięga, treść listy się nie zasłania |
| działania wiersza | `DropdownMenu` | do 5 pozycji, destrukcyjna na końcu pod separatorem |
| potwierdzenie wykonanej akcji | `sonner` | nie blokuje; 4–6 s; z nazwą obiektu |
| błąd walidacji | komunikat przy polu (`FieldError`) | toast znika, błąd ma zostać |

## Treść okna potwierdzenia

- Tytuł jako pytanie z nazwanym obiektem: „Usunąć archiwum faktur?”, nie „Czy na pewno?”.
- Opis: skutek i granica („Skany i historia decyzji z 214 faktur zostaną usunięte bezpowrotnie. Eksport do
  księgi nie jest objęty tą operacją.”).
- Przyciski: wyjście bezpieczne po lewej („Zostaw archiwum”), akcja po prawej z liczbą i czasownikiem
  („Usuń 214 faktur”). „OK”, „Tak”, „Anuluj” nie mówią, co się stanie.
- Destrukcyjny wariant tylko na akcji; reszta ekranu pozostaje spokojna.

## Formularz w oknie (wzór: odrzucenie faktury)

1. Tytuł z numerem faktury, opis skutku dla drugiej strony.
2. `Field` z `FieldLabel htmlFor`, `Textarea id`, `FieldDescription` z przykładem powodu.
3. Walidacja przy zatwierdzeniu: błąd w `FieldError` (`role="alert"`) zastępuje opis, pole dostaje
   `aria-invalid`, `aria-describedby` wskazuje błąd. Okno nie zamyka się.
4. Po poprawce błąd znika przy pierwszym znaku.
5. Zatwierdzenie zamyka okno, odświeża dane, pokazuje toast i oddaje fokus (`przywrocFokus`).

Błąd komunikatu: „Pole wymagane”. Dobry: „Podaj powód w kilku słowach, żeby dostawca wiedział, co poprawić.”
(mówi, co zrobić i dlaczego).

## Arkusz ze szczegółami

- Szerokość `sm:max-w-md` (28 rem) dla danych z kwotami; domyślne 24 rem ściska etykiety.
- Nagłówek: status (znacznik), numer w kroju nagłówkowym, podmiot w opisie; miejsce na przycisk zamknięcia
  po prawej (`pr-12` w nagłówku, żeby tekst nie wszedł pod „X”).
- Treść w `dl` z wierszami `etykieta … wartość` (`justify-between`, `tabular-nums`); kwota do zapłaty
  większa i pogrubiona na końcu listy.
- Stopka z akcjami przyklejona do dołu (`SheetFooter border-t`), treść przewijana w `flex-1 overflow-y-auto`.
- Akcje tylko dla stanów, w których mają sens (faktura zapłacona nie ma „Zaakceptuj”).
- Gdy w arkuszu otwierasz okno (odrzucenie), arkusz zamknij na czas okna i otwórz ponownie po „Wróć”;
  dwa zagnieżdżone modalne okna z rozmytymi tłami męczą i mylą fokus.

## Menu działań

`DropdownMenuTrigger asChild` + `Button variant="ghost" size="icon"` z `aria-label`; pozycje:
czasowniki w pierwszej osobie rozkazującej („Pobierz skan”), destrukcyjna z `variant="destructive"`
za `DropdownMenuSeparator`. Menu z 8+ pozycjami to znak, że część działań należy do ekranu szczegółów.

## Toast

`<Toaster position="bottom-right" />` raz w `main.tsx`; wywołania `toast.success("Zaakceptowano fakturę FV/…")`,
`toast("Odrzucono…", { description })`. Nie używaj toastu do błędów wymagających reakcji ani do
potwierdzeń, które użytkownik powinien przeczytać dłużej niż 5 s.

## Nakładki na telefonie

Pomiar w 375 px ze scenariuszami otwierającymi nakładkę (`--akcje`) sprawdza, czy treść okna mieści
się w ekranie i czy przyciski stopki mają ≥ 40 px. `Dialog` na telefonie ma szerokość ekranu minus
odstępy; formularz dłuższy niż ekran przewijaj w treści, nie w całym oknie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/windows-and-overlays.md`
