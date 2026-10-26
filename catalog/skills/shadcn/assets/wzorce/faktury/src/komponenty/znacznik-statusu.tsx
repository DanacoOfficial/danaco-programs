// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/komponenty/znacznik-statusu.tsx
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"
import type { Faktura } from "@/dane/faktury"
import { poTerminie } from "@/dane/faktury"

const znacznik = cva(
  "inline-flex h-6 shrink-0 items-center gap-1.5 rounded-full px-2.5 text-xs font-medium whitespace-nowrap",
  {
    variants: {
      ton: {
        info: "bg-info-soft text-info-soft-foreground",
        success: "bg-success-soft text-success-soft-foreground",
        warning: "bg-warning-soft text-warning-soft-foreground",
        danger: "bg-destructive-soft text-destructive-soft-foreground",
        neutral: "bg-muted text-muted-foreground",
      },
    },
    defaultVariants: { ton: "neutral" },
  }
)

const kropka: Record<NonNullable<VariantProps<typeof znacznik>["ton"]>, string> = {
  info: "bg-info",
  success: "bg-success",
  warning: "bg-warning",
  danger: "bg-destructive",
  neutral: "bg-muted-foreground",
}

export function ZnacznikStatusu({ faktura, className }: { faktura: Faktura; className?: string }) {
  const [ton, tekst] = poTerminie(faktura)
    ? (["danger", "Po terminie"] as const)
    : faktura.status === "do-akceptacji"
      ? (["warning", "Do akceptacji"] as const)
      : faktura.status === "zaakceptowana"
        ? (["info", "Zaakceptowana"] as const)
        : faktura.status === "zaplacona"
          ? (["success", "Zapłacona"] as const)
          : (["neutral", "Odrzucona"] as const)

  return (
    <span className={cn(znacznik({ ton }), className)}>
      <span aria-hidden className={cn("size-1.5 rounded-full", kropka[ton])} />
      {tekst}
    </span>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/komponenty/znacznik-statusu.tsx`
