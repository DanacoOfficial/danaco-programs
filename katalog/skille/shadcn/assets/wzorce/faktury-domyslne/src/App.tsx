// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury-domyslne/src/App.tsx
import { Banknote, Check, Clock, FileText, X } from "lucide-react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { FAKTURY, brutto, formatKwota, poTerminie } from "@/dane/faktury"

const statystyki = [
  { tytul: "Wszystkie faktury", wartosc: FAKTURY.length, ikona: FileText },
  { tytul: "Oczekujące", wartosc: FAKTURY.filter((f) => f.status === "do-akceptacji").length, ikona: Clock },
  { tytul: "Zaakceptowane", wartosc: FAKTURY.filter((f) => f.status === "zaakceptowana").length, ikona: Check },
  { tytul: "Odrzucone", wartosc: FAKTURY.filter((f) => f.status === "odrzucona").length, ikona: X },
]

export function App() {
  return (
    <div className="min-h-svh bg-muted/40 p-6">
      <div className="mx-auto max-w-6xl space-y-6">
        <div>
          <h1 className="text-3xl font-bold">Panel faktur</h1>
          <p className="text-muted-foreground">Zarządzaj fakturami w swojej firmie</p>
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {statystyki.map(({ tytul, wartosc, ikona: Ikona }) => (
            <Card key={tytul}>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle className="text-sm font-medium">{tytul}</CardTitle>
                <div className="rounded-full bg-blue-100 p-2 text-blue-600">
                  <Ikona className="size-4" />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{wartosc}</div>
                <p className="text-xs text-muted-foreground">+12% od zeszłego miesiąca</p>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Banknote className="size-5" /> Lista faktur
            </CardTitle>
            <CardDescription>Przeglądaj i zarządzaj fakturami</CardDescription>
            <div className="flex flex-wrap gap-2 pt-2">
              <Input placeholder="Szukaj..." className="max-w-xs" />
              <Button>Dodaj</Button>
              <Button variant="secondary">Eksportuj</Button>
              <Button variant="outline">Filtruj</Button>
              <Button variant="ghost">Odśwież</Button>
              <Button variant="destructive">Usuń</Button>
              <Button variant="link">Pomoc</Button>
            </div>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Numer</TableHead>
                  <TableHead>Dostawca</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Kwota</TableHead>
                  <TableHead>Akcje</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {FAKTURY.slice(0, 8).map((f) => (
                  <TableRow key={f.id}>
                    <TableCell>{f.numer}</TableCell>
                    <TableCell>{f.dostawca}</TableCell>
                    <TableCell>
                      <Badge variant={poTerminie(f) ? "destructive" : f.status === "do-akceptacji" ? "secondary" : "default"}>
                        {poTerminie(f) ? "Po terminie" : f.status === "do-akceptacji" ? "Oczekuje" : "Zaakceptowana"}
                      </Badge>
                    </TableCell>
                    <TableCell>{formatKwota(brutto(f))}</TableCell>
                    <TableCell>
                      <Button size="sm" variant="outline">
                        Edytuj
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default App

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury-domyslne/src/App.tsx`
