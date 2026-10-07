export default function (input) {
  if (/[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]/.test(input)) {
    return [{ message: `Ścieżka „${input}” zawiera polskie znaki – użyj ASCII (np. „zamowienia”)` }];
  }
}
