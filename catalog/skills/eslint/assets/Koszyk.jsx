// skill: eslint
// danaco-id: danaco-id-0701
// program: eslint
// plik: assets/Koszyk.jsx
import { useEffect, useState } from "react";

export function Koszyk({ klientId }) {
  const [pozycje, setPozycje] = useState([]);
  useEffect(() => {
    fetch(`/api/koszyk/${klientId}`).then((r) => r.json()).then(setPozycje);
  }, []);                                                   // brak klientId w zależnościach
  if (!pozycje.length) {
    const [blad] = useState(null);                         // hook warunkowo
    return <p>{blad ?? "Pusty koszyk"}</p>;
  }
  return (
    <div>
      <img src="/logo.png" />                              {/* brak alt */}
      {pozycje.map((p) => (
        <div onClick={() => usun(p.id)}>{p.nazwa}</div>     // div klikalny bez klawiatury i roli; brak key
      ))}
      <a href="#">Zamów</a>                                 {/* link do niczego */}
    </div>
  );
  function usun(id) { setPozycje(pozycje.filter((x) => x.id !== id)); }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `eslint` · danaco-id-0701 · plik `assets/Koszyk.jsx`
