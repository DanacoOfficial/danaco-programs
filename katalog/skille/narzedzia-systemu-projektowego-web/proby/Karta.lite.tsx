import { useStore } from '@builder.io/mitosis';
export default function Karta(props: { tytul: string; opis: string }) {
  const state = useStore({ otwarta: false, przelacz() { state.otwarta = !state.otwarta; } });
  return (
    <div class="karta">
      <h3>{props.tytul}</h3>
      <button onClick={() => state.przelacz()}>{state.otwarta ? 'Zwiń' : 'Rozwiń'}</button>
      {state.otwarta && <p>{props.opis}</p>}
    </div>
  );
}
