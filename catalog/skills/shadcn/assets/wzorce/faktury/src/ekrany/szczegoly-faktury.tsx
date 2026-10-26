// skill: shadcn · danaco-id: danaco-id-1102 · program: shadcn · plik: assets/wzorce/faktury/src/ekrany/szczegoly-faktury.tsx
import { useState } from "react"
import { toast } from "sonner"

import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"
import { Separator } from "@/components/ui/separator"
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { Textarea } from "@/components/ui/textarea"
import { ZnacznikStatusu } from "@/komponenty/znacznik-statusu"
import { brutto, formatData, formatKwota, type Faktura } from "@/dane/faktury"

type Props = {
  faktura: Faktura | null
  zamknij: () => void
  przywrocFokus: () => void
  zdecydowano: (id: string, status: "zaakceptowana" | "odrzucona") => void
}

function Wiersz({ etykieta, wartosc, mocny }: { etykieta: string; wartosc: string; mocny?: boolean }) {
  return (
    <div className="flex items-baseline justify-between gap-6 py-2">
      <dt className="text-sm text-muted-foreground">{etykieta}</dt>
      <dd className={mocny ? "text-base font-semibold tabular-nums" : "text-sm tabular-nums"}>{wartosc}</dd>
    </div>
  )
}

export function SzczegolyFaktury({ faktura, zamknij, przywrocFokus, zdecydowano }: Props) {
  const [odrzucanie, ustawOdrzucanie] = useState(false)
  const [powod, ustawPowod] = useState("")
  const [blad, ustawBlad] = useState<string | null>(null)

  function zaakceptuj() {
    if (!faktura) return
    zdecydowano(faktura.id, "zaakceptowana")
    toast.success(`Zaakceptowano fakturę ${faktura.numer}`)
    zamknij()
  }

  function odrzuc() {
    if (powod.trim().length < 5) {
      ustawBlad("Podaj powód w kilku słowach, żeby dostawca wiedział, co poprawić.")
      return
    }
    if (!faktura) return
    zdecydowano(faktura.id, "odrzucona")
    toast(`Odrzucono fakturę ${faktura.numer}`, { description: "Powód trafił do dostawcy." })
    ustawOdrzucanie(false)
    ustawPowod("")
    ustawBlad(null)
    zamknij()
  }

  return (
    <>
      <Sheet open={faktura !== null && !odrzucanie} onOpenChange={(otwarte) => !otwarte && zamknij()}>
        <SheetContent
          className="sm:max-w-md"
          onCloseAutoFocus={(zdarzenie) => {
            if (odrzucanie) return
            zdarzenie.preventDefault()
            przywrocFokus()
          }}
        >
          {faktura && (
            <>
              <SheetHeader className="gap-2 pr-12">
                <ZnacznikStatusu faktura={faktura} className="w-fit" />
                <SheetTitle className="font-heading text-xl">{faktura.numer}</SheetTitle>
                <SheetDescription>{faktura.dostawca}</SheetDescription>
              </SheetHeader>
              <div className="flex-1 overflow-y-auto px-4">
                <p className="text-sm leading-relaxed">{faktura.opis}</p>
                <Separator className="my-4" />
                <dl className="divide-y">
                  <Wiersz etykieta="Kategoria" wartosc={faktura.kategoria} />
                  <Wiersz etykieta="Data wystawienia" wartosc={formatData(faktura.wystawiona)} />
                  <Wiersz etykieta="Termin płatności" wartosc={formatData(faktura.termin)} />
                  <Wiersz etykieta="Netto" wartosc={formatKwota(faktura.netto)} />
                  <Wiersz etykieta="VAT" wartosc={formatKwota(faktura.vat)} />
                  <Wiersz etykieta="Do zapłaty" wartosc={formatKwota(brutto(faktura))} mocny />
                </dl>
              </div>
              {faktura.status === "do-akceptacji" && (
                <SheetFooter className="flex-row justify-end gap-2 border-t pt-4">
                  <Button variant="outline" onClick={() => ustawOdrzucanie(true)}>
                    Odrzuć
                  </Button>
                  <Button onClick={zaakceptuj}>Zaakceptuj fakturę</Button>
                </SheetFooter>
              )}
            </>
          )}
        </SheetContent>
      </Sheet>

      <Dialog
        open={odrzucanie}
        onOpenChange={(otwarte) => {
          ustawOdrzucanie(otwarte)
          if (!otwarte) {
            ustawBlad(null)
            ustawPowod("")
          }
        }}
      >
        <DialogContent
          className="sm:max-w-md"
          onCloseAutoFocus={(zdarzenie) => {
            if (faktura !== null) return
            zdarzenie.preventDefault()
            przywrocFokus()
          }}
        >
          <DialogHeader>
            <DialogTitle className="font-heading text-lg">Odrzucić fakturę {faktura?.numer}?</DialogTitle>
            <DialogDescription>Dostawca dostanie wiadomość z Twoim powodem i będzie mógł wystawić korektę.</DialogDescription>
          </DialogHeader>
          <Field data-invalid={blad ? true : undefined}>
            <FieldLabel htmlFor="powod-odrzucenia">Powód odrzucenia</FieldLabel>
            <Textarea
              id="powod-odrzucenia"
              rows={3}
              value={powod}
              aria-invalid={blad ? true : undefined}
              aria-describedby={blad ? "powod-blad" : "powod-podpowiedz"}
              onChange={(e) => {
                ustawPowod(e.target.value)
                if (blad) ustawBlad(null)
              }}
            />
            {blad ? (
              <FieldError id="powod-blad">{blad}</FieldError>
            ) : (
              <FieldDescription id="powod-podpowiedz">Na przykład: błędna stawka VAT albo brak numeru zamówienia.</FieldDescription>
            )}
          </Field>
          <DialogFooter>
            <Button variant="outline" onClick={() => ustawOdrzucanie(false)}>
              Wróć do faktury
            </Button>
            <Button onClick={odrzuc}>Odrzuć fakturę</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `shadcn` · danaco-id-1102 · plik `assets/wzorce/faktury/src/ekrany/szczegoly-faktury.tsx`
