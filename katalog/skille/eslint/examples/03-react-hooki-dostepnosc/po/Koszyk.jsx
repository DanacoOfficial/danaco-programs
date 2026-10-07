import { useEffect, useState } from "react";

export function Koszyk({ klientId }) {
  const [pozycje, setPozycje] = useState([]);
  const [blad, setBlad] = useState(null);                  // hooki zawsze, w tej samej kolejności
  useEffect(() => {
    fetch(`/api/koszyk/${klientId}`)
      .then((r) => r.json())
      .then(setPozycje)
      .catch(() => setBlad("Nie udało się pobrać koszyka"));
  }, [klientId]);                                          // pełne zależności
  const usun = (id) => setPozycje((obecne) => obecne.filter((x) => x.id !== id));
  if (!pozycje.length) return <p>{blad ?? "Pusty koszyk"}</p>;
  return (
    <div>
      <img src="/logo.png" alt="Sklep Danaco" width="120" height="40" />
      <ul>
        {pozycje.map((p) => (
          <li key={p.id}>
            {p.nazwa} <button type="button" onClick={() => usun(p.id)}>Usuń {p.nazwa}</button>
          </li>
        ))}
      </ul>
      <a href="/zamowienie">Zamów</a>
    </div>
  );
}
