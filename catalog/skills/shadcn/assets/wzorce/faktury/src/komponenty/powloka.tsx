// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/komponenty/powloka.tsx
import { Archive, Building2, CheckCheck, FileText, Inbox, Settings } from "lucide-react"

import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuBadge,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarTrigger,
} from "@/components/ui/sidebar"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Separator } from "@/components/ui/separator"

export type Ekran = "lista" | "ustawienia"

type Props = {
  ekran: Ekran
  doAkceptacji: number
  zmienEkran: (ekran: Ekran) => void
  children: React.ReactNode
}

const NAWIGACJA = [
  { ekran: "lista" as const, etykieta: "Do akceptacji", ikona: Inbox },
  { ekran: null, etykieta: "Wszystkie faktury", ikona: FileText },
  { ekran: null, etykieta: "Zapłacone", ikona: CheckCheck },
  { ekran: null, etykieta: "Archiwum", ikona: Archive },
]

export function Powloka({ ekran, doAkceptacji, zmienEkran, children }: Props) {
  return (
    <SidebarProvider>
      <Sidebar>
        <SidebarHeader className="gap-0 px-4 pt-5 pb-3">
          <p className="font-heading text-lg leading-tight font-semibold">Faktury kosztowe</p>
          <p className="text-sm text-muted-foreground">Biuro Wiśniewski i Wspólnicy</p>
        </SidebarHeader>
        <SidebarContent>
          <SidebarGroup>
            <SidebarGroupLabel>Dokumenty</SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarMenu>
                {NAWIGACJA.map(({ ekran: cel, etykieta, ikona: Ikona }) => (
                  <SidebarMenuItem key={etykieta}>
                    <SidebarMenuButton
                      isActive={cel !== null && cel === ekran}
                      onClick={() => cel && zmienEkran(cel)}
                      aria-current={cel !== null && cel === ekran ? "page" : undefined}
                    >
                      <Ikona />
                      <span>{etykieta}</span>
                    </SidebarMenuButton>
                    {cel === "lista" && (
                      <SidebarMenuBadge aria-label={`${doAkceptacji} faktur czeka`}>{doAkceptacji}</SidebarMenuBadge>
                    )}
                  </SidebarMenuItem>
                ))}
              </SidebarMenu>
            </SidebarGroupContent>
          </SidebarGroup>
          <SidebarGroup>
            <SidebarGroupLabel>Biuro</SidebarGroupLabel>
            <SidebarGroupContent>
              <SidebarMenu>
                <SidebarMenuItem>
                  <SidebarMenuButton>
                    <Building2 />
                    <span>Dostawcy</span>
                  </SidebarMenuButton>
                </SidebarMenuItem>
                <SidebarMenuItem>
                  <SidebarMenuButton
                    isActive={ekran === "ustawienia"}
                    onClick={() => zmienEkran("ustawienia")}
                    aria-current={ekran === "ustawienia" ? "page" : undefined}
                  >
                    <Settings />
                    <span>Ustawienia</span>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              </SidebarMenu>
            </SidebarGroupContent>
          </SidebarGroup>
        </SidebarContent>
        <SidebarFooter className="px-4 pb-4">
          <Separator className="mb-2" />
          <div className="flex items-center gap-3">
            <Avatar>
              <AvatarFallback>MZ</AvatarFallback>
            </Avatar>
            <div className="min-w-0 leading-tight">
              <p className="truncate text-sm font-medium">Marta Zielińska</p>
              <p className="truncate text-xs text-muted-foreground">Księgowa, akceptuje do 20 000 zł</p>
            </div>
          </div>
        </SidebarFooter>
      </Sidebar>
      <SidebarInset className="min-w-0">
        <div className="flex h-12 items-center border-b px-4 md:hidden">
          <SidebarTrigger aria-label="Otwórz menu" />
          <span className="ml-2 font-heading text-base font-semibold">Faktury kosztowe</span>
        </div>
        <div className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 md:px-8 md:py-10">{children}</div>
      </SidebarInset>
    </SidebarProvider>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/komponenty/powloka.tsx`
