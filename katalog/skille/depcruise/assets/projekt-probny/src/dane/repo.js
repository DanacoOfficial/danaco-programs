/* skill: depcruise | danaco-id: danaco-id-0684 | program: depcruise | plik: assets/projekt-probny/src/dane/repo.js */
import { numerFaktury } from "../domena/faktura.js";

const magazyn = new Map();

export function zapiszFakture(faktura) {
  magazyn.set(faktura.id, { numer: numerFaktury(faktura) });
}

export function odczytajFakture(identyfikator) {
  return magazyn.get(identyfikator);
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill depcruise · danaco-id-0684 · plik assets/projekt-probny/src/dane/repo.js */
