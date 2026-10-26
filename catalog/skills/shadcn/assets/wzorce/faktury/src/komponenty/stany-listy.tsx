// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/komponenty/stany-listy.tsx
import { CircleAlert, Inbox, SearchX } from "lucide-react"

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"
import { Skeleton } from "@/components/ui/skeleton"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"

export function SzkieletTabeli({ wiersze = 6 }: { wiersze?: number }) {
  return (
    <div role="status" aria-live="polite" aria-label="Wczytywanie listy faktur">
      <Table>
        <TableHeader>
          <TableRow className="hover:bg-transparent">
            <TableHead className="w-10" />
            <TableHead>Numer</TableHead>
            <TableHead>Dostawca</TableHead>
            <TableHead className="hidden @2xl:table-cell">Termin</TableHead>
            <TableHead>Status</TableHead>
            <TableHead className="text-right">Brutto</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {Array.from({ length: wiersze }, (_, i) => (
            <TableRow key={i} className="hover:bg-transparent">
              <TableCell className="h-14" />
              <TableCell>
                <Skeleton className="h-4 w-28" />
              </TableCell>
              <TableCell>
                <Skeleton className="h-4 w-44" />
                <Skeleton className="mt-2 h-3 w-32" />
              </TableCell>
              <TableCell className="hidden @2xl:table-cell">
                <Skeleton className="h-4 w-20" />
              </TableCell>
              <TableCell>
                <Skeleton className="h-6 w-24 rounded-full" />
              </TableCell>
              <TableCell>
                <Skeleton className="ml-auto h-4 w-20" />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
      <span className="sr-only">Wczytywanie listy faktur</span>
    </div>
  )
}

export function BrakFaktur({ naPoczatku }: { naPoczatku: boolean }) {
  return (
    <Empty className="border py-16">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <Inbox />
        </EmptyMedia>
        <EmptyTitle>Skrzynka jest pusta</EmptyTitle>
        <EmptyDescription>
          {naPoczatku
            ? "Faktury z wiadomości biura i z wgranych plików pojawią się tutaj, gdy tylko wpłyną."
            : "Wszystkie faktury zostały zaakceptowane. Nowe zobaczysz tu od razu po wpłynięciu."}
        </EmptyDescription>
      </EmptyHeader>
      {naPoczatku && (
        <EmptyContent>
          <Button>Wgraj pierwszą fakturę</Button>
        </EmptyContent>
      )}
    </Empty>
  )
}

export function BrakWynikow({ fraza, wyczysc }: { fraza: string; wyczysc: () => void }) {
  return (
    <Empty className="border py-16">
      <EmptyHeader>
        <EmptyMedia variant="icon">
          <SearchX />
        </EmptyMedia>
        <EmptyTitle>Nic nie pasuje do „{fraza}”</EmptyTitle>
        <EmptyDescription>Sprawdź pisownię albo wyszukaj po numerze faktury lub nazwie dostawcy.</EmptyDescription>
      </EmptyHeader>
      <EmptyContent>
        <Button variant="outline" onClick={wyczysc}>
          Wyczyść wyszukiwanie
        </Button>
      </EmptyContent>
    </Empty>
  )
}

export function BladWczytania({ ponow }: { ponow: () => void }) {
  return (
    <Alert variant="destructive" className="items-start">
      <CircleAlert />
      <AlertTitle>Nie udało się wczytać faktur</AlertTitle>
      <AlertDescription>
        <p>Brak połączenia z serwerem biura. Twoje decyzje z ostatniej godziny są zapisane.</p>
        <Button variant="outline" className="mt-3 text-foreground" onClick={ponow}>
          Spróbuj ponownie
        </Button>
      </AlertDescription>
    </Alert>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/komponenty/stany-listy.tsx`
