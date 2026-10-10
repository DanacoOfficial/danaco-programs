// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/ekrany/ustawienia.tsx
import { useState } from "react"
import { toast } from "sonner"

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Button } from "@/components/ui/button"
import { Field, FieldContent, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"
import { InputGroup, InputGroupAddon, InputGroupInput, InputGroupText } from "@/components/ui/input-group"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Switch } from "@/components/ui/switch"

function Sekcja({ tytul, opis, children }: { tytul: string; opis: string; children: React.ReactNode }) {
  return (
    <section className="grid gap-x-12 gap-y-4 border-t py-8 @3xl:grid-cols-[minmax(0,16rem)_minmax(0,1fr)]">
      <div>
        <h2 className="text-lg leading-snug font-semibold">{tytul}</h2>
        <p className="mt-1 text-sm text-muted-foreground">{opis}</p>
      </div>
      <div className="flex max-w-xl flex-col gap-5">{children}</div>
    </section>
  )
}

export function Ustawienia() {
  const [nip, ustawNip] = useState("526-10-00-111")
  const [bladNip, ustawBladNip] = useState<string | null>(null)

  function zapisz() {
    if (!/^\d{3}-\d{2}-\d{2}-\d{3}$|^\d{10}$/.test(nip.trim())) {
      ustawBladNip("NIP ma 10 cyfr, na przykład 526-10-00-111.")
      return
    }
    ustawBladNip(null)
    toast.success("Zapisano dane biura")
  }

  return (
    <div className="@container">
      <header className="pb-8">
        <h1 className="text-3xl leading-tight font-semibold">Ustawienia</h1>
        <p className="mt-1 text-muted-foreground">Dane biura, zasady akceptacji i powiadomienia.</p>
      </header>

      <Sekcja tytul="Dane biura" opis="Pojawiają się na wiadomościach do dostawców.">
        <Field>
          <FieldLabel htmlFor="nazwa-biura">Nazwa biura</FieldLabel>
          <Input id="nazwa-biura" defaultValue="Biuro Wiśniewski i Wspólnicy" autoComplete="organization" />
        </Field>
        <Field data-invalid={bladNip ? true : undefined}>
          <FieldLabel htmlFor="nip-biura">NIP</FieldLabel>
          <Input
            id="nip-biura"
            inputMode="numeric"
            value={nip}
            aria-invalid={bladNip ? true : undefined}
            aria-describedby={bladNip ? "nip-blad" : undefined}
            onChange={(e) => {
              ustawNip(e.target.value)
              ustawBladNip(null)
            }}
          />
          {bladNip && <FieldError id="nip-blad">{bladNip}</FieldError>}
        </Field>
        <div>
          <Button onClick={zapisz}>Zapisz dane</Button>
        </div>
      </Sekcja>

      <Sekcja tytul="Zasady akceptacji" opis="Faktury powyżej limitu trafiają do drugiej osoby.">
        <Field>
          <FieldLabel htmlFor="limit">Limit jednej osoby</FieldLabel>
          <InputGroup>
            <InputGroupInput id="limit" inputMode="decimal" defaultValue="20 000" className="tabular-nums" />
            <InputGroupAddon align="inline-end">
              <InputGroupText>zł brutto</InputGroupText>
            </InputGroupAddon>
          </InputGroup>
          <FieldDescription>Powyżej tej kwoty wymagana jest druga akceptacja.</FieldDescription>
        </Field>
        <Field>
          <FieldLabel htmlFor="przypomnienie">Przypomnienie o terminie</FieldLabel>
          <Select defaultValue="3">
            <SelectTrigger id="przypomnienie" className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="1">1 dzień przed terminem</SelectItem>
              <SelectItem value="3">3 dni przed terminem</SelectItem>
              <SelectItem value="7">7 dni przed terminem</SelectItem>
            </SelectContent>
          </Select>
        </Field>
      </Sekcja>

      <Sekcja tytul="Powiadomienia" opis="Wiadomości wysyłamy na adres z konta.">
        <Field orientation="horizontal">
          <FieldContent>
            <FieldLabel htmlFor="powiadom-nowe">Nowa faktura do akceptacji</FieldLabel>
            <FieldDescription>Jedna wiadomość dziennie, o 8:00.</FieldDescription>
          </FieldContent>
          <Switch id="powiadom-nowe" defaultChecked />
        </Field>
        <Field orientation="horizontal">
          <FieldContent>
            <FieldLabel htmlFor="powiadom-termin">Zbliżający się termin płatności</FieldLabel>
            <FieldDescription>Tylko faktury, które czekają na decyzję.</FieldDescription>
          </FieldContent>
          <Switch id="powiadom-termin" defaultChecked />
        </Field>
      </Sekcja>

      <Sekcja tytul="Usuwanie danych" opis="Tej operacji nie można cofnąć.">
        <p className="text-sm">Usunięcie archiwum kasuje skany i historię decyzji wszystkich faktur starszych niż rok.</p>
        <div>
          <AlertDialog>
            <AlertDialogTrigger asChild>
              <Button variant="destructive">Usuń archiwum</Button>
            </AlertDialogTrigger>
            <AlertDialogContent>
              <AlertDialogHeader>
                <AlertDialogTitle>Usunąć archiwum faktur?</AlertDialogTitle>
                <AlertDialogDescription>
                  Skany i historia decyzji z 214 faktur zostaną usunięte bezpowrotnie. Eksport do księgi nie jest objęty tą operacją.
                </AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel>Zostaw archiwum</AlertDialogCancel>
                <AlertDialogAction variant="destructive" onClick={() => toast("Archiwum usunięte")}>
                  Usuń 214 faktur
                </AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </div>
      </Sekcja>
    </div>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/ekrany/ustawienia.tsx`
