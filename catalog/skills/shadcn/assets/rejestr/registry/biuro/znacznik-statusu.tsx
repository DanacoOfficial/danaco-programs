// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/rejestr/registry/biuro/znacznik-statusu.tsx
import { cva, type VariantProps } from "class-variance-authority"

import { cn } from "@/lib/utils"

const znacznik = cva("inline-flex h-6 shrink-0 items-center gap-1.5 rounded-full px-2.5 text-xs font-medium whitespace-nowrap", {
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
})

const kropka = {
  info: "bg-info",
  success: "bg-success",
  warning: "bg-warning",
  danger: "bg-destructive",
  neutral: "bg-muted-foreground",
} as const

type Props = VariantProps<typeof znacznik> & { className?: string; children: React.ReactNode }

export function ZnacznikStatusu({ ton = "neutral", className, children }: Props) {
  return (
    <span className={cn(znacznik({ ton }), className)}>
      <span aria-hidden className={cn("size-1.5 rounded-full", kropka[ton ?? "neutral"])} />
      {children}
    </span>
  )
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/rejestr/registry/biuro/znacznik-statusu.tsx`
