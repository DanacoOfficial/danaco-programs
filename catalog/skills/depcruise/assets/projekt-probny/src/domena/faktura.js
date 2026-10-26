/* skill: depcruise | danaco-id: danaco-id-0684 | program: depcruise | plik: assets/projekt-probny/src/domena/faktura.js */
import { odczytajFakture } from "../dane/repo.js";

export function numerFaktury(faktura) {
  return odczytajFakture(faktura.id).numer;
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill depcruise · danaco-id-0684 · plik assets/projekt-probny/src/domena/faktura.js */
