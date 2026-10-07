/* skill: depcruise-baseline | danaco-id: danaco-id-0685 | program: depcruise-baseline | plik: assets/projekt-probny/src/domena/faktura.js */
import { odczytajFakture } from "../dane/repo.js";

export function numerFaktury(faktura) {
  return odczytajFakture(faktura.id).numer;
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill depcruise-baseline · danaco-id-0685 · plik assets/projekt-probny/src/domena/faktura.js */
