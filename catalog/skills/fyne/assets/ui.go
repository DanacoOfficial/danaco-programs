// skill: fyne · danaco-id-0706 · program: fyne · plik: assets/ui.go
// Minimalna aplikacja Fyne: etykieta z licznikiem i przycisk; logika w zbuduj() do testów bez ekranu.
package main

import (
	"fyne.io/fyne/v2"
	"fyne.io/fyne/v2/app"
	"fyne.io/fyne/v2/widget"
)

func zbuduj() (*widget.Label, *widget.Button) {
	l := widget.NewLabel("0")
	b := widget.NewButton("+1", func() { l.SetText("1") })
	return l, b
}

func main() {
	a := app.New()
	w := a.NewWindow("Okno")
	l, b := zbuduj()
	w.SetContent(widget.NewForm(widget.NewFormItem("Licznik", l), widget.NewFormItem("", b)))
	w.Resize(fyne.NewSize(200, 100))
	w.ShowAndRun()
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
