// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/App.tsx
import { useState } from "react"

import { Powloka, type Ekran } from "@/komponenty/powloka"
import { FAKTURY, type Faktura } from "@/dane/faktury"
import { ListaFaktur, type StanListy } from "@/ekrany/lista-faktur"
import { Ustawienia } from "@/ekrany/ustawienia"

const parametry = new URLSearchParams(window.location.search)
const ekranStartowy: Ekran = parametry.get("ekran") === "ustawienia" ? "ustawienia" : "lista"
const stanStartowy = (["pusty", "ladowanie", "blad"] as const).find((s) => s === parametry.get("stan")) ?? "dane"

export function App() {
  const [ekran, ustawEkran] = useState<Ekran>(ekranStartowy)
  const [stan, ustawStan] = useState<StanListy>(stanStartowy)
  const [faktury, ustawFaktury] = useState<Faktura[]>(FAKTURY)

  function zdecydowano(id: string, status: "zaakceptowana" | "odrzucona") {
    ustawFaktury((lista) => lista.map((f) => (f.id === id ? { ...f, status } : f)))
  }

  return (
    <Powloka
      ekran={ekran}
      zmienEkran={ustawEkran}
      doAkceptacji={faktury.filter((f) => f.status === "do-akceptacji").length}
    >
      {ekran === "lista" ? (
        <ListaFaktur faktury={faktury} stan={stan} ustawStan={ustawStan} zdecydowano={zdecydowano} />
      ) : (
        <Ustawienia />
      )}
    </Powloka>
  )
}

export default App

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/App.tsx`
