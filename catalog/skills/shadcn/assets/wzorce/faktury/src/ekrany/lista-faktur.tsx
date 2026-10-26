// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/ekrany/lista-faktur.tsx
import { useMemo, useRef, useState } from "react"
import { CheckCheck, ChevronLeft, ChevronRight, MoreHorizontal, Plus, Search } from "lucide-react"
import { toast } from "sonner"

import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/components/ui/input-group"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { BladWczytania, BrakFaktur, BrakWynikow, SzkieletTabeli } from "@/komponenty/stany-listy"
import { ZnacznikStatusu } from "@/komponenty/znacznik-statusu"
import { brutto, formatData, formatKwota, poTerminie, type Faktura } from "@/dane/faktury"
import { SzczegolyFaktury } from "@/ekrany/szczegoly-faktury"

export type StanListy = "dane" | "pusty" | "ladowanie" | "blad"

type Widok = "do-akceptacji" | "po-terminie" | "wszystkie"

const NA_STRONE = 8

// Nieaktywna karta w domyślnym stylu ma text-foreground/60: 4,2:1 na papierze, poniżej progu 4,5:1.
const TAB = "text-muted-foreground"

// Pole kliknięcia pola wyboru: 42 × 42 px zamiast domyślnych 38 × 30 px.
const POLE_DOTYKU = "after:-inset-y-3.5 after:-inset-x-3.5"

type Props = {
  faktury: Faktura[]
  stan: StanListy
  ustawStan: (stan: StanListy) => void
  zdecydowano: (id: string, status: "zaakceptowana" | "odrzucona") => void
}

function NumerFaktury({ faktura, otworz }: { faktura: Faktura; otworz: () => void }) {
  return (
    <button
      type="button"
      data-numer-faktury={faktura.id}
      className="-my-2 inline-flex min-h-10 items-center rounded-sm text-sm font-medium tabular-nums underline-offset-4 outline-none hover:underline focus-visible:ring-3 focus-visible:ring-ring/50"
      onClick={(e) => {
        e.stopPropagation()
        otworz()
      }}
    >
      {faktura.numer}
    </button>
  )
}

export function ListaFaktur({ faktury, stan, ustawStan, zdecydowano }: Props) {
  const [widok, ustawWidok] = useState<Widok>("do-akceptacji")
  const [fraza, ustawFraze] = useState("")
  const [strona, ustawStrone] = useState(0)
  const [zaznaczone, ustawZaznaczone] = useState<Set<string>>(new Set())
  const [otwarta, ustawOtwarta] = useState<string | null>(null)
  const ostatniaOtwarta = useRef<string | null>(null)

  const doAkceptacji = faktury.filter((f) => f.status === "do-akceptacji")
  const poTerminieLiczba = doAkceptacji.filter(poTerminie).length

  const wiersze = useMemo(() => {
    const baza = widok === "wszystkie" ? faktury : widok === "po-terminie" ? doAkceptacji.filter(poTerminie) : doAkceptacji
    const q = fraza.trim().toLowerCase()
    return q ? baza.filter((f) => `${f.numer} ${f.dostawca} ${f.opis}`.toLowerCase().includes(q)) : baza
  }, [faktury, doAkceptacji, widok, fraza])

  const stron = Math.max(1, Math.ceil(wiersze.length / NA_STRONE))
  const biezaca = Math.min(strona, stron - 1)
  const widoczne = wiersze.slice(biezaca * NA_STRONE, (biezaca + 1) * NA_STRONE)
  const sumaDoAkceptacji = doAkceptacji.reduce((s, f) => s + brutto(f), 0)

  const zaznaczoneWidoczne = widoczne.filter((f) => zaznaczone.has(f.id))
  const wszystkieZaznaczone = widoczne.length > 0 && zaznaczoneWidoczne.length === widoczne.length

  function przelaczWszystkie(wartosc: boolean) {
    const kopia = new Set(zaznaczone)
    widoczne.forEach((f) => (wartosc ? kopia.add(f.id) : kopia.delete(f.id)))
    ustawZaznaczone(kopia)
  }

  function przelacz(id: string, wartosc: boolean) {
    const kopia = new Set(zaznaczone)
    if (wartosc) kopia.add(id)
    else kopia.delete(id)
    ustawZaznaczone(kopia)
  }

  function zaakceptujZaznaczone() {
    const doZatwierdzenia = widoczne.filter((f) => zaznaczone.has(f.id) && f.status === "do-akceptacji")
    doZatwierdzenia.forEach((f) => zdecydowano(f.id, "zaakceptowana"))
    ustawZaznaczone(new Set())
    toast.success(`Zaakceptowano faktur: ${doZatwierdzenia.length}`)
  }

  const otwartaFaktura = faktury.find((f) => f.id === otwarta) ?? null

  function otworz(id: string) {
    ostatniaOtwarta.current = id
    ustawOtwarta(id)
  }

  // Arkusz otwierany z kodu nie ma wyzwalacza (SheetTrigger), więc Radix nie ma dokąd oddać fokusu.
  function przywrocFokus() {
    const kandydaci = document.querySelectorAll<HTMLElement>(`[data-numer-faktury="${ostatniaOtwarta.current}"]`)
    Array.from(kandydaci)
      .find((el) => el.offsetParent !== null)
      ?.focus()
  }

  return (
    <div className="flex flex-col gap-8">
      <header className="flex flex-wrap items-end justify-between gap-x-6 gap-y-4">
        <div>
          <h1 className="text-3xl leading-tight font-semibold">Do akceptacji</h1>
          <p className="mt-1 text-muted-foreground">
            {stan === "pusty" ? (
              "Brak faktur do akceptacji"
            ) : (
              <>
                <span className="tabular-nums">{doAkceptacji.length}</span> faktur na łączną kwotę{" "}
                <span className="font-medium text-foreground tabular-nums">{formatKwota(sumaDoAkceptacji)}</span>
              </>
            )}
          </p>
        </div>
        <Button size="lg">
          <Plus data-icon="inline-start" />
          Dodaj fakturę
        </Button>
      </header>

      <div className="@container flex flex-col gap-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Tabs
            value={widok}
            onValueChange={(v) => {
              ustawWidok(v as Widok)
              ustawStrone(0)
            }}
          >
            <TabsList>
              <TabsTrigger value="do-akceptacji" className={TAB}>
                Do akceptacji
              </TabsTrigger>
              <TabsTrigger value="po-terminie" className={TAB}>
                Po terminie
                <span className="ml-1 tabular-nums">({poTerminieLiczba})</span>
              </TabsTrigger>
              <TabsTrigger value="wszystkie" className={TAB}>
                Wszystkie
              </TabsTrigger>
            </TabsList>
          </Tabs>
          <InputGroup className="w-full @lg:w-72">
            <InputGroupAddon>
              <Search />
            </InputGroupAddon>
            <InputGroupInput
              type="search"
              placeholder="Numer, dostawca lub opis"
              aria-label="Szukaj faktur"
              value={fraza}
              onChange={(e) => {
                ustawFraze(e.target.value)
                ustawStrone(0)
              }}
            />
          </InputGroup>
        </div>

        {zaznaczoneWidoczne.length > 0 && (
          <div className="flex items-center justify-between gap-3 rounded-md bg-primary px-4 py-2 text-primary-foreground">
            <p className="text-sm font-medium" aria-live="polite">
              Zaznaczono: {zaznaczoneWidoczne.length}
            </p>
            <Button size="sm" variant="secondary" onClick={zaakceptujZaznaczone}>
              <CheckCheck data-icon="inline-start" />
              Zaakceptuj zaznaczone
            </Button>
          </div>
        )}

        {stan === "ladowanie" && <SzkieletTabeli />}
        {stan === "blad" && <BladWczytania ponow={() => ustawStan("dane")} />}
        {stan === "pusty" && <BrakFaktur naPoczatku />}
        {stan === "dane" && wiersze.length === 0 && fraza.trim() !== "" && (
          <BrakWynikow fraza={fraza.trim()} wyczysc={() => ustawFraze("")} />
        )}
        {stan === "dane" && wiersze.length === 0 && fraza.trim() === "" && <BrakFaktur naPoczatku={false} />}
        {stan === "dane" && wiersze.length > 0 && (
          <>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="hover:bg-transparent">
                    <TableHead className="w-10 pl-2">
                      <Checkbox
                        className={POLE_DOTYKU}
                        aria-label="Zaznacz wszystkie na tej stronie"
                        checked={wszystkieZaznaczone ? true : zaznaczoneWidoczne.length > 0 ? "indeterminate" : false}
                        onCheckedChange={(v) => przelaczWszystkie(v === true)}
                      />
                    </TableHead>
                    <TableHead className="hidden @2xl:table-cell">Numer</TableHead>
                    <TableHead>Dostawca</TableHead>
                    <TableHead className="hidden @2xl:table-cell">Termin</TableHead>
                    <TableHead className="hidden @2xl:table-cell">Status</TableHead>
                    <TableHead className="text-right">Brutto</TableHead>
                    <TableHead className="w-10">
                      <span className="sr-only">Działania</span>
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {widoczne.map((f) => (
                    <TableRow
                      key={f.id}
                      data-state={zaznaczone.has(f.id) ? "selected" : undefined}
                      className="cursor-pointer"
                      onClick={() => otworz(f.id)}
                    >
                      <TableCell className="h-14 pl-2" onClick={(e) => e.stopPropagation()}>
                        <Checkbox
                          className={POLE_DOTYKU}
                          aria-label={`Zaznacz fakturę ${f.numer}`}
                          checked={zaznaczone.has(f.id)}
                          onCheckedChange={(v) => przelacz(f.id, v === true)}
                        />
                      </TableCell>
                      <TableCell className="hidden font-medium whitespace-nowrap tabular-nums @2xl:table-cell">
                        <NumerFaktury faktura={f} otworz={() => otworz(f.id)} />
                      </TableCell>
                      <TableCell className="w-full max-w-0 @2xl:w-auto @2xl:max-w-72">
                        <div className="@2xl:hidden">
                          <NumerFaktury faktura={f} otworz={() => otworz(f.id)} />
                        </div>
                        <p className="truncate">{f.dostawca}</p>
                        <p className="hidden truncate text-sm text-muted-foreground @2xl:block">{f.opis}</p>
                        <ZnacznikStatusu faktura={f} className="mt-1 @2xl:hidden" />
                      </TableCell>
                      <TableCell className="hidden whitespace-nowrap tabular-nums @2xl:table-cell">{formatData(f.termin)}</TableCell>
                      <TableCell className="hidden @2xl:table-cell">
                        <ZnacznikStatusu faktura={f} />
                      </TableCell>
                      <TableCell className="text-right font-medium whitespace-nowrap tabular-nums">{formatKwota(brutto(f))}</TableCell>
                      <TableCell onClick={(e) => e.stopPropagation()}>
                        <DropdownMenu>
                          <DropdownMenuTrigger asChild>
                            <Button variant="ghost" size="icon" aria-label={`Więcej działań dla ${f.numer}`}>
                              <MoreHorizontal />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end" className="min-w-48">
                            <DropdownMenuItem onSelect={() => otworz(f.id)}>Zobacz szczegóły</DropdownMenuItem>
                            <DropdownMenuItem>Pobierz skan</DropdownMenuItem>
                            <DropdownMenuSeparator />
                            <DropdownMenuItem variant="destructive">Przenieś do archiwum</DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
            <div className="flex items-center justify-between gap-3 text-sm text-muted-foreground">
              <p className="tabular-nums">
                {biezaca * NA_STRONE + 1}–{biezaca * NA_STRONE + widoczne.length} z {wiersze.length}
              </p>
              <div className="flex items-center gap-1">
                <Button variant="outline" size="icon" aria-label="Poprzednia strona" disabled={biezaca === 0} onClick={() => ustawStrone(biezaca - 1)}>
                  <ChevronLeft />
                </Button>
                <Button variant="outline" size="icon" aria-label="Następna strona" disabled={biezaca >= stron - 1} onClick={() => ustawStrone(biezaca + 1)}>
                  <ChevronRight />
                </Button>
              </div>
            </div>
          </>
        )}
      </div>

      <SzczegolyFaktury faktura={otwartaFaktura} zamknij={() => ustawOtwarta(null)} przywrocFokus={przywrocFokus} zdecydowano={zdecydowano} />
    </div>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/ekrany/lista-faktur.tsx`
