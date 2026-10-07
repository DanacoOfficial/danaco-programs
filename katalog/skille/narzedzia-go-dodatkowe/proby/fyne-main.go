package main

import (
	"fyne.io/fyne/v2"
	"fyne.io/fyne/v2/app"
	"fyne.io/fyne/v2/container"
	"fyne.io/fyne/v2/widget"
)

func main() {
	a := app.New()
	w := a.NewWindow("Kasa Demo")

	etykieta := widget.NewLabel("Witaj w Nexusie")
	przycisk := widget.NewButton("Kliknij", func() {
		etykieta.SetText("Kliknieto!")
	})

	w.SetContent(container.NewVBox(etykieta, przycisk))
	w.Resize(fyne.NewSize(300, 200))
	w.ShowAndRun()
}
