// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/rejestr/registry/biuro/pusty-stan.tsx
import type { LucideIcon } from "lucide-react"

import { Button } from "@/components/ui/button"
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"

type Props = {
  ikona: LucideIcon
  tytul: string
  opis: string
  etykietaAkcji?: string
  akcja?: () => void
}

export function PustyStan({ ikona: Ikona, tytul, opis, etykietaAkcji, akcja }: Props) {
  return (
    <Empty className="border py-16">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <Ikona />
        </EmptyMedia>
        <EmptyTitle>{tytul}</EmptyTitle>
        <EmptyDescription>{opis}</EmptyDescription>
      </EmptyHeader>
      {etykietaAkcji && akcja && (
        <EmptyContent>
          <Button onClick={akcja}>{etykietaAkcji}</Button>
        </EmptyContent>
      )}
    </Empty>
  )
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/rejestr/registry/biuro/pusty-stan.tsx`
