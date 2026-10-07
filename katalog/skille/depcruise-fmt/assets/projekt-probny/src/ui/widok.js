/* skill: depcruise-fmt | danaco-id: danaco-id-0686 | program: depcruise-fmt | plik: assets/projekt-probny/src/ui/widok.js */
import { zapiszFakture } from "../dane/repo.js";
import { numerFaktury } from "../domena/faktura.js";

export function pokazFakture(faktura) {
  zapiszFakture(faktura);
  return numerFaktury(faktura);
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill depcruise-fmt · danaco-id-0686 · plik assets/projekt-probny/src/ui/widok.js */
